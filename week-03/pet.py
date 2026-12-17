"""치즈냥 데스크톱 펫 (오리지널 캐릭터).

- 치즈냥: 머리만 빼꼼 내민 주황 줄무늬 고양이. 키를 누를 때마다 두 발이 번갈아 키보드를 톡 친다.
- 불꽃 말랑이: 5초 동안 타자를 안 치면 변하는 날씬한 불꽃 용. 불을 내뿜는다.
- 키는 몇 번 눌렀는지만 센다. 어떤 키인지는 받지도, 저장도, 전송도 하지 않는다.
"""
import math
import os
import random
import sys
import time

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (
    QAction, QImage, QPixmap, QBrush, QColor, QLinearGradient, QPainter, QPainterPath,
    QPainterPathStroker, QPen, QPolygonF, QRadialGradient,
)
from PySide6.QtWidgets import QApplication, QMenu, QWidget

import cat
import sound

W, H = 400, 340
CX = 234            # 몸 가운데 x (왼쪽에 불꽃 자리를 남겨 둠)
GROUND = 312        # 바닥 y
IDLE_SECONDS = 5.0  # 이만큼 안 치면 변신
MOUTH = (CX - 86, GROUND - 202)  # 불꽃 말랑이의 입 (불이 나오는 곳)


def resource(name):
    """같이 묶인 파일(그림 등)의 위치. PyInstaller 로 묶여도 찾는다."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def load_frames():
    """cat-sprite.png 를 Pillow 로 2x2 네 칸으로 잘라 QPixmap 네 장으로 만든다.
    순서: 0 = 두 발 번쩍, 1 = 왼발 누름, 2 = 오른발 누름, 3 = 졸기. 파일이 없으면 None."""
    try:
        from PIL import Image
        img = Image.open(resource("cat-sprite.png")).convert("RGBA")
        w, h = img.size
        frames = []
        for box in ((0, 0), (1, 0), (0, 1), (1, 1)):
            cell = img.crop((box[0] * w // 2, box[1] * h // 2,
                             (box[0] + 1) * w // 2, (box[1] + 1) * h // 2))
            qi = QImage(cell.tobytes(), cell.width, cell.height, cell.width * 4,
                        QImage.Format_RGBA8888).copy()
            frames.append(QPixmap.fromImage(qi))
        return frames
    except Exception as err:
        print("고양이 그림을 불러오지 못해 기본 그림을 써요:", err)
        return None


def stroke_shape(path, width):
    """선을 둥근 끝의 굵은 모양(도형)으로 바꾼다."""
    s = QPainterPathStroker()
    s.setWidth(width)
    s.setCapStyle(Qt.RoundCap)
    s.setJoinStyle(Qt.RoundJoin)
    return s.createStroke(path)


def line_path(*pts):
    path = QPainterPath(QPointF(*pts[0]))
    for pt in pts[1:]:
        path.lineTo(QPointF(*pt))
    return path


def ellipse_path(x, y, rx, ry, angle=0.0):
    path = QPainterPath()
    path.addEllipse(QPointF(0, 0), rx, ry)
    from PySide6.QtGui import QTransform
    return QTransform().translate(x, y).rotate(angle).map(path)


class KeyCounter:
    """키를 몇 번 눌렀는지만 센다. 어떤 키인지는 받지도, 저장하지도 않는다."""

    def __init__(self):
        self.count = 0
        self.last = time.monotonic()
        self._listener = None

    def hit(self, *_ignored):  # 키 정보는 버린다
        self.count += 1
        self.last = time.monotonic()

    def start(self):
        try:
            from pynput import keyboard
            self._listener = keyboard.Listener(on_press=self.hit)
            self._listener.daemon = True
            self._listener.start()
        except Exception as err:  # 키 듣기가 안 돼도 펫은 뜬다
            print("키 듣기를 시작하지 못했어요:", err)


class Pet(QWidget):
    def __init__(self, counter=None, clock=time.monotonic):
        super().__init__()
        self.clock = clock
        self.counter = counter or KeyCounter()
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(W, H)
        area = QApplication.primaryScreen().availableGeometry()
        self.move(area.right() - W - 10, area.bottom() - H - 10)
        self._drag = None

        self.t0 = clock()
        self.t = 0.0
        self.happy = 0.0
        self.form = 0.0      # 0 = 말랑이, 1 = 불꽃 말랑이
        self.flames = []     # [x, y, vx, vy, 나이, 수명, 종류]
        # 젤리 물리
        self.jy = 0.0        # 바닥에서 뜬 높이
        self.jv = 0.0        # 위로 가는 속도
        self.sq = 0.0        # 눌림(+) / 늘어남(-)
        self.sqv = 0.0
        self.seen = self.counter.count
        self.squeak = 0.0    # 닭을 눌렀을 때 찍! 하는 정도
        self.frames = load_frames()
        self.sfx_path = None
        try:  # 소리를 못 내는 컴퓨터여도 펫은 뜬다 (윈도 기본 winsound 사용)
            self.sfx_path = sound.sound_path()
        except Exception as err:
            print("소리를 준비하지 못했어요:", err)
        self.paw = [0.0, 0.0]   # 왼발, 오른발이 내려친 정도 (1 = 쿵)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)

    # ---------- 움직임 갱신 ----------
    def tick(self):
        self.t = self.clock() - self.t0
        typing = self.clock() - self.counter.last < 0.7
        self.happy += ((1.0 if typing else 0.0) - self.happy) * 0.15

        # 키를 누를 때마다 통통
        n = self.counter.count
        if n != self.seen:
            self.paw[n % 2] = 1.0             # 왼발, 오른발 번갈아 톡
            self.seen = n
            if self.jy <= 0.5:
                self.sqv += 0.018             # 웅크렸다가
                self.jv = 5.5                 # 살짝 통
            else:
                self.jv = min(7.5, self.jv + 1.5)
        if self.jy > 0 or self.jv > 0:
            self.jv -= 0.75
            self.jy += self.jv
            if self.jy <= 0:
                self.sqv += min(0.05, -self.jv * 0.005)  # 착지: 납작
                self.jy = 0.0
                self.jv = 0.0
        self.paw = [v * 0.84 for v in self.paw]
        self.squeak *= 0.90
        self.sqv += -0.22 * self.sq - 0.07 * self.sqv   # 젤리 스프링(더 오래 출렁)
        self.sq += self.sqv
        self.sq = max(-0.14, min(0.14, self.sq))

        # 변신 진행도: 쉬면 0.8초에 걸쳐 변신, 치면 0.4초에 돌아옴
        idle = self.clock() - self.counter.last >= IDLE_SECONDS
        step = 1 / 50
        self.form = min(1.0, self.form + step) if idle else max(0.0, self.form - step * 2)

        # 불: 입에서 왼쪽으로 뿜는다
        if self.form > 0.95:
            for _ in range(3):
                self.flames.append([MOUTH[0], MOUTH[1] + random.uniform(-3, 3),
                                    random.uniform(-4.4, -2.4), random.uniform(-0.9, 0.5),
                                    0, random.uniform(30, 44), 0])
            if random.random() < 0.6:
                self.flames.append([MOUTH[0], MOUTH[1], random.uniform(-3.5, -1.2),
                                    random.uniform(-3.2, -1.0), 0, random.uniform(28, 50), 1])
        if self.form > 0.95 and random.random() < 0.5:
            self.flames.append([CX + random.uniform(-30, 130), GROUND - random.uniform(40, 200),
                                random.uniform(-0.3, 0.3), random.uniform(-1.1, -0.4),
                                0, random.uniform(40, 80), 2])
        for fl in self.flames:
            fl[0] += fl[2]
            fl[1] += fl[3]
            fl[3] -= 0.045 if fl[6] == 0 else 0.0
            fl[4] += 1
        self.flames = [fl for fl in self.flames if fl[4] < fl[5]]
        self.update()

    # ---------- 마우스 ----------
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            if self.form < 0.5 and cat.chicken_rect(CX, GROUND).contains(e.position()):
                self.squeak = 1.0
                sound.play(self.sfx_path)
                return
            self._drag = e.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, e):
        if self._drag is not None and e.buttons() & Qt.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, e):
        self._drag = None

    def contextMenuEvent(self, e):
        menu = QMenu(self)
        quit_action = QAction("끝내기", menu)
        quit_action.triggered.connect(QApplication.quit)
        menu.addAction(quit_action)
        menu.exec(e.globalPos())

    # ---------- 그리기 ----------
    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        f = self.form
        p.save()
        if f < 0.5:
            self.pop(p, 1 - f * 0.6)  # 고양이가 쏙 작아짐
            self.draw_sprite_cat(p)
        else:
            self.pop(p, 0.7 + (f - 0.5) * 0.6)
            self.draw_dragon(p)
        p.restore()
        if f > 0.5:
            self.draw_fire(p)
        if 0 < f < 1:  # 변신할 때 번쩍
            a = int(230 * math.sin(math.pi * f))
            g = QRadialGradient(CX, GROUND - 90, 150)
            g.setColorAt(0, QColor(255, 255, 255, a))
            g.setColorAt(0.5, QColor(255, 210, 255, a // 2))
            g.setColorAt(1, QColor(255, 220, 160, 0))
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(g))
            p.drawEllipse(QPointF(CX, GROUND - 90), 150, 150)
        self.draw_badge(p)

    def draw_sprite_cat(self, p):
        """그림 시트의 고양이. 타자 칠 때 왼발/오른발 칸이 번갈아 나오고, 쉬면 존다."""
        if not self.frames:
            cat.draw_cat(p, CX, GROUND, self.t, self.paw, self.happy, self.squeak)
            return
        press = max(self.paw)
        if press > 0.25:
            idx = 1 if self.paw[0] >= self.paw[1] else 2   # 화면 기준 왼발 / 오른발 누름
        elif self.happy > 0.3:
            idx = 0                                          # 키 사이: 두 발 번쩍
        else:
            idx = 3                                          # 쉬는 중: 졸기
        cat.draw_chicken(p, CX, GROUND, self.squeak, press)   # 고양이 아래에 고무 닭
        size = 256
        dip = press * 3 + (math.sin(self.t * 1.6) * 1.5 if idx == 3 else 0)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.drawPixmap(QRectF(CX - size / 2, GROUND - 30 - size + dip, size, size),
                     self.frames[idx], QRectF(self.frames[idx].rect()))
        cat.draw_bubble(p, CX, GROUND, self.squeak)

    def pop(self, p, scale):
        """바닥 가운데를 기준으로 크기를 바꾼다(변신할 때 쏙 들어갔다 나옴)."""
        p.translate(CX, GROUND)
        p.scale(scale, scale)
        p.translate(-CX, -GROUND)

    # ================= 말랑이 =================
    def draw_slime(self, p):
        t, hp = self.t, self.happy
        s = self.sq - (self.jv * 0.012 if self.jy > 0 else 0)  # 오를 땐 길쭉
        breath = math.sin(t * 2.2) * 0.03
        rx = 84 * (1 + s * 0.9 - breath * 0.6)
        ry = 76 * (1 - s + breath)
        cx = CX
        base = GROUND - self.jy
        cy = base - ry * 0.62

        # 바닥 그림자 + 바닥에 번지는 보랏빛
        fade = max(0.35, 1 - self.jy / 130)
        p.setPen(Qt.NoPen)
        sg = QRadialGradient(cx, GROUND + 3, rx)
        sg.setColorAt(0, QColor(40, 20, 90, int(110 * fade)))
        sg.setColorAt(1, QColor(40, 20, 90, 0))
        p.setBrush(QBrush(sg))
        p.drawEllipse(QPointF(cx, GROUND + 3), rx * 1.05 * fade, 13 * fade)

        # 머리 위 잎사귀 한 가닥(까딱까딱)
        p.save()
        p.translate(cx + rx * 0.06, cy - ry + 6)
        p.rotate(math.sin(t * 2.6) * 7 + s * -60)
        leaf = QPainterPath(QPointF(0, 0))
        leaf.quadTo(QPointF(-17, -20), QPointF(3, -46))
        leaf.quadTo(QPointF(19, -22), QPointF(0, 0))
        lg = QLinearGradient(0, 0, 0, -46)
        lg.setColorAt(0, QColor(150, 118, 224))
        lg.setColorAt(1, QColor(214, 196, 255))
        p.setBrush(QBrush(lg))
        p.setPen(QPen(QColor(110, 80, 190, 150), 1.5))
        p.drawPath(leaf)
        p.restore()

        # 몸: 출렁이는 덩어리(밑이 넓고 바닥에 닿음)
        amp = 0.022 + min(0.05, abs(self.sqv) * 0.5) + hp * 0.008
        pts = QPolygonF()
        n = 96
        for i in range(n):
            a = 2 * math.pi * i / n
            sa = math.sin(a)
            wob = 1 + amp * math.sin(3 * a + t * 5) + amp * 0.7 * math.sin(5 * a - t * 6.3)
            x = cx + rx * math.cos(a) * (1 + 0.10 * max(0, sa)) * wob
            y = cy + (ry * sa if sa < 0 else ry * 0.62 * sa) * wob
            pts.append(QPointF(x, y))
        body = QPainterPath()
        body.addPolygon(pts)
        body.closeSubpath()

        g = QRadialGradient(cx - rx * 0.25, cy - ry * 0.35, rx * 1.6)
        g.setColorAt(0.0, QColor(252, 247, 255))
        g.setColorAt(0.40, QColor(224, 208, 250))
        g.setColorAt(0.80, QColor(184, 156, 238))
        g.setColorAt(1.0, QColor(142, 112, 212))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(g))
        p.drawPath(body)

        p.save()
        p.setClipPath(body)
        # 안쪽 가장자리를 진하게(투명한 젤리 느낌)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(110, 78, 196, 90), 10))
        p.drawPath(body)
        # 바닥에서 비쳐 들어오는 빛
        lg2 = QRadialGradient(cx, cy + ry * 0.55, rx * 0.95)
        lg2.setColorAt(0, QColor(255, 236, 255, 130))
        lg2.setColorAt(1, QColor(255, 236, 255, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(lg2))
        p.drawEllipse(QPointF(cx, cy + ry * 0.55), rx, ry * 0.6)
        p.restore()

        # 빛 반사: 왼쪽 위 곡선 + 점, 오른쪽 아래 은은한 반사
        hl = QPainterPath()
        rect = QRectF(cx - rx * 0.80, cy - ry * 0.88, rx * 1.2, ry * 1.2)
        hl.arcMoveTo(rect, 112)
        hl.arcTo(rect, 112, 52)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(255, 255, 255, 205), 9, Qt.SolidLine, Qt.RoundCap))
        p.drawPath(hl)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 220))
        p.drawEllipse(QPointF(cx - rx * 0.52, cy - ry * 0.40), 4.5, 4.5)
        # 매끈한 유약 느낌: 창문 모양 큰 반사 + 부드러운 번짐
        p.save()
        p.setClipPath(body)
        gl = QRadialGradient(cx - rx * 0.30, cy - ry * 0.55, rx * 0.8)
        gl.setColorAt(0, QColor(255, 255, 255, 120))
        gl.setColorAt(1, QColor(255, 255, 255, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(gl))
        p.drawEllipse(QPointF(cx - rx * 0.30, cy - ry * 0.55), rx * 0.8, ry * 0.5)
        p.restore()
        win = QPainterPath()
        win.addRoundedRect(QRectF(cx + rx * 0.20, cy - ry * 0.78, rx * 0.34, ry * 0.16), 6, 6)
        p.setBrush(QColor(255, 255, 255, 150))
        p.drawPath(win)
        rl = QPainterPath()
        rect2 = QRectF(cx - rx * 0.78, cy - ry * 0.55, rx * 1.56, ry * 1.25)
        rl.arcMoveTo(rect2, -62)
        rl.arcTo(rect2, -62, 38)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(255, 235, 255, 90), 5, Qt.SolidLine, Qt.RoundCap))
        p.drawPath(rl)

        self.draw_face(p, cx, cy + ry * 0.10, rx, hp)
        self.draw_paws(p, cx, rx)

        if hp > 0.3:  # 기쁠 때 반짝이
            for k in range(5):
                ang = t * 3 + k * 1.26
                sx = cx + math.cos(ang) * (rx + 30)
                sy = cy - ry * 0.4 + math.sin(ang * 1.3) * (ry * 0.9)
                self.sparkle(p, sx, sy, 6 + 3 * math.sin(t * 10 + k), hp)

    def draw_paws(self, p, cx, rx):
        """작은 키보드와, 키를 누를 때마다 번갈아 톡 치는 두 발."""
        kw = rx * 1.55
        ky = GROUND - 9
        # 키보드(바닥에 놓여 있음)
        p.setPen(QPen(QColor(120, 96, 176), 1.5))
        kb = QLinearGradient(0, ky, 0, ky + 14)
        kb.setColorAt(0, QColor(250, 244, 255))
        kb.setColorAt(1, QColor(204, 188, 240))
        p.setBrush(QBrush(kb))
        p.drawRoundedRect(QRectF(cx - kw / 2, ky, kw, 14), 5, 5)
        p.setPen(QPen(QColor(150, 124, 206, 160), 1))
        for i in range(1, 9):
            x = cx - kw / 2 + kw * i / 9
            p.drawLine(QPointF(x, ky + 2), QPointF(x, ky + 12))
        # 발 (눌렀을 때 아래로, 쉬면 위로)
        for side, v in ((-1, self.paw[0]), (1, self.paw[1])):
            px = cx + side * rx * 0.80
            py = GROUND - 22 + 12 * v - self.jy * 0.3
            pg = QRadialGradient(px - 4, py - 5, 18)
            pg.setColorAt(0, QColor(255, 250, 255))
            pg.setColorAt(1, QColor(196, 170, 244))
            p.setPen(QPen(QColor(120, 90, 196, 170), 1.6))
            p.setBrush(QBrush(pg))
            p.drawEllipse(QPointF(px, py), 15, 12 - 2.5 * v)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 150, 190, 200))
            p.drawEllipse(QPointF(px, py + 2), 5, 3.5)           # 발바닥 젤리
            for dx in (-7.5, 0, 7.5):
                p.drawEllipse(QPointF(px + dx, py - 4.5), 2.2, 2.4)
            if v > 0.6:                                           # 칠 때 반짝
                self.sparkle(p, px + side * 20, py - 12, 5, v)

    def draw_face(self, p, cx, cy, rx, hp):
        t = self.t
        ex = rx * 0.32
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 130, 190, 100 + int(70 * hp)))
        p.drawEllipse(QPointF(cx - ex * 1.55, cy + 18), 12, 7.5)
        p.drawEllipse(QPointF(cx + ex * 1.55, cy + 18), 12, 7.5)

        if hp > 0.5:  # 기쁜 눈 ^ ^ + 활짝 웃는 입
            p.setPen(QPen(QColor(40, 22, 70), 5, Qt.SolidLine, Qt.RoundCap))
            p.setBrush(Qt.NoBrush)
            for sx in (-1, 1):
                path = QPainterPath()
                x = cx + sx * ex
                path.moveTo(x - 10, cy + 6)
                path.quadTo(x, cy - 12, x + 10, cy + 6)
                p.drawPath(path)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(110, 30, 70))
            mouth = QPainterPath()
            mouth.moveTo(cx - 19, cy + 17)
            mouth.quadTo(cx, cy + 54, cx + 19, cy + 17)
            mouth.closeSubpath()
            p.drawPath(mouth)
            p.setBrush(QColor(255, 130, 150))
            p.drawEllipse(QPointF(cx, cy + 33), 9, 6)
        else:
            blink = 0.1 if (t % 4.0) < 0.15 else 1.0
            for sx in (-1, 1):
                x = cx + sx * ex
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(40, 22, 70))
                p.drawEllipse(QPointF(x, cy), 9, 11.5 * blink)
                if blink > 0.5:
                    p.setBrush(QColor(255, 255, 255, 245))
                    p.drawEllipse(QPointF(x - 3, cy - 4), 3.6, 4.2)
                    p.drawEllipse(QPointF(x + 3, cy + 4), 1.8, 1.8)
            p.setPen(QPen(QColor(40, 22, 70), 3.2, Qt.SolidLine, Qt.RoundCap))
            p.setBrush(Qt.NoBrush)
            m = QPainterPath()
            m.moveTo(cx - 10, cy + 20)
            m.quadTo(cx - 5, cy + 28, cx, cy + 21)
            m.quadTo(cx + 5, cy + 28, cx + 10, cy + 20)
            p.drawPath(m)

    def sparkle(self, p, x, y, r, alpha):
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 236, 130, int(235 * min(1, alpha))))
        star = QPolygonF()
        for i in range(8):
            a = math.pi * i / 4
            rr = r if i % 2 == 0 else r * 0.28
            star.append(QPointF(x + rr * math.sin(a), y - rr * math.cos(a)))
        p.drawPolygon(star)

    # ================= 불꽃 말랑이 (날씬한 불꽃 용) =================
    def wing(self, p, t):
        flap = math.sin(t * 2.6) * 9
        S = QPointF(CX + 14, GROUND - 146)               # 어깨
        Wr = QPointF(CX + 66, GROUND - 222 + flap * 0.5)  # 손목
        tips = [QPointF(CX + 112, GROUND - 252 + flap * 1.2),
                QPointF(CX + 138, GROUND - 204 + flap),
                QPointF(CX + 126, GROUND - 150 + flap * 0.7),
                QPointF(CX + 84, GROUND - 122 + flap * 0.3)]
        mem = QPainterPath(S)
        mem.lineTo(Wr)
        prev = Wr
        for tip in tips:
            mid = QPointF((prev.x() + tip.x()) / 2, (prev.y() + tip.y()) / 2)
            mem.quadTo(QPointF(mid.x() - 8, mid.y() + 10), tip)
            prev = tip
        mem.quadTo(QPointF(CX + 50, GROUND - 130), S)
        mg = QLinearGradient(S, QPointF(CX + 138, GROUND - 200))
        mg.setColorAt(0.0, QColor(70, 34, 112, 245))
        mg.setColorAt(0.55, QColor(150, 56, 100, 240))
        mg.setColorAt(1.0, QColor(255, 130, 40, 245))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(mg))
        p.drawPath(mem)
        # 가장자리가 불타는 느낌
        glow = 0.6 + 0.4 * math.sin(t * 9)
        p.setBrush(Qt.NoBrush)
        edge = QPainterPath(Wr)
        prev = Wr
        for tip in tips:
            mid = QPointF((prev.x() + tip.x()) / 2, (prev.y() + tip.y()) / 2)
            edge.quadTo(QPointF(mid.x() - 8, mid.y() + 10), tip)
            prev = tip
        p.setPen(QPen(QColor(255, 150, 50, int(90 * glow)), 9, Qt.SolidLine, Qt.RoundCap))
        p.drawPath(edge)
        p.setPen(QPen(QColor(255, 226, 130, int(230 * glow)), 3, Qt.SolidLine, Qt.RoundCap))
        p.drawPath(edge)
        # 날개 막의 결(힘줄)
        p.setPen(QPen(QColor(255, 170, 120, 70), 1.4))
        for tip in tips:
            for u in (0.35, 0.62):
                a = QPointF(S.x() + (tip.x() - S.x()) * u, S.y() + (tip.y() - S.y()) * u)
                b = QPointF(Wr.x() + (tip.x() - Wr.x()) * (u + 0.2), Wr.y() + (tip.y() - Wr.y()) * (u + 0.2))
                p.drawLine(a, b)
        # 날개 뼈
        p.setPen(QPen(QColor(38, 18, 66), 4.5, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(S, Wr)
        for tip in tips:
            p.drawLine(Wr, tip)

    def scale_pixmap(self):
        if getattr(self, "_scales", None) is None:
            from PySide6.QtGui import QPixmap
            pm = QPixmap(W, H)
            pm.fill(Qt.transparent)
            q = QPainter(pm)
            q.setRenderHint(QPainter.Antialiasing)
            q.setBrush(Qt.NoBrush)
            q.setPen(QPen(QColor(255, 210, 255, 30), 1.2))
            for row in range(0, 30):
                for col in range(0, 22):
                    x = 120 + col * 12 + (row % 2) * 6
                    y = 70 + row * 10
                    q.drawArc(QRectF(x, y, 12, 12), 200 * 16, 140 * 16)
            q.setPen(QPen(QColor(10, 0, 30, 45), 1.0))
            for row in range(0, 30):
                for col in range(0, 28):
                    x = 120 + col * 12 + (row % 2) * 6
                    y = 70 + row * 10 + 5
                    q.drawArc(QRectF(x, y, 12, 12), 200 * 16, 140 * 16)
            q.end()
            self._scales = pm
        return self._scales

    def draw_dragon(self, p):
        t = self.t
        sway = math.sin(t * 2.4) * 2.5
        breathe = math.sin(t * 3.0) * 1.5
        cx = CX

        # 입에서 나오는 열기(몸 뒤에 번지는 주황빛)
        hg = QRadialGradient(MOUTH[0] + 20, MOUTH[1], 110)
        hg.setColorAt(0, QColor(255, 150, 50, 120))
        hg.setColorAt(1, QColor(255, 120, 30, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(hg))
        p.drawEllipse(QPointF(MOUTH[0] + 20, MOUTH[1]), 110, 110)

        self.wing(p, t)
        p.setPen(Qt.NoPen)

        # 바닥 그림자
        sg = QRadialGradient(cx + 10, GROUND + 3, 90)
        sg.setColorAt(0, QColor(30, 10, 50, 120))
        sg.setColorAt(1, QColor(30, 10, 50, 0))
        p.setBrush(QBrush(sg))
        p.drawEllipse(QPointF(cx + 10, GROUND + 3), 95, 13)

        # ----- 몸의 모양(여러 도형을 합쳐 하나의 실루엣으로) -----
        tail = QPainterPath(QPointF(cx + 24, GROUND - 56))
        tail.cubicTo(QPointF(cx + 80, GROUND - 30), QPointF(cx + 118, GROUND - 56),
                     QPointF(cx + 142, GROUND - 100 + sway * 2))
        tail_shape = QPainterPath()
        tail_shape.setFillRule(Qt.WindingFill)
        for i in range(14):
            u = i / 13
            pt = tail.pointAtPercent(u)
            tail_shape.addPath(ellipse_path(pt.x(), pt.y(), 15 - 11 * u, 15 - 11 * u))
        tip = tail.pointAtPercent(1.0)

        neck = QPainterPath(QPointF(cx - 6, GROUND - 124))
        neck.cubicTo(QPointF(cx - 34, GROUND - 140), QPointF(cx - 44, GROUND - 160 + sway),
                     QPointF(cx - 40 + sway, GROUND - 192))

        parts = [
            stroke_shape(line_path((cx + 16, GROUND - 62), (cx - 4, GROUND - 124 + breathe)), 70),  # 몸통
            stroke_shape(neck, 30),                                                               # 목
            ellipse_path(cx - 44 + sway, GROUND - 204, 31, 22, -14),                              # 머리
            stroke_shape(line_path((cx - 56 + sway, GROUND - 202), (cx - 80 + sway, GROUND - 197)), 22),  # 주둥이
            tail_shape,
            ellipse_path(cx + 22, GROUND - 52, 30, 36),                                           # 넓적다리
            stroke_shape(line_path((cx + 22, GROUND - 40), (cx + 16, GROUND - 14)), 17),           # 정강이
            ellipse_path(cx + 2, GROUND - 6, 25, 8),                                               # 발
            stroke_shape(line_path((cx - 14, GROUND - 130), (cx - 40, GROUND - 106)), 11),         # 팔
        ]
        # 뒷다리(반대쪽, 살짝 뒤)
        back_leg = QPainterPath()
        back_leg.setFillRule(Qt.WindingFill)
        for pth in (ellipse_path(cx - 4, GROUND - 50, 24, 30),
                    stroke_shape(line_path((cx - 6, GROUND - 40), (cx - 16, GROUND - 14)), 15),
                    ellipse_path(cx - 28, GROUND - 6, 23, 7.5)):
            back_leg.addPath(pth)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(40, 24, 74))
        p.drawPath(back_leg.simplified())

        sil = QPainterPath()
        sil.setFillRule(Qt.WindingFill)
        for pth in parts:
            sil.addPath(pth)
        sil = sil.simplified()
        bg = QLinearGradient(cx - 70, 0, cx + 90, 0)
        bg.setColorAt(0.0, QColor(150, 96, 170))   # 불빛을 받는 왼쪽
        bg.setColorAt(0.30, QColor(86, 54, 138))
        bg.setColorAt(1.0, QColor(36, 20, 70))
        p.setBrush(QBrush(bg))
        p.drawPath(sil)

        p.save()
        p.setClipPath(sil)
        # 위쪽에서 떨어지는 어두운 음영 + 가장자리 진하게
        vg = QLinearGradient(0, GROUND - 230, 0, GROUND)
        vg.setColorAt(0, QColor(255, 190, 120, 40))
        vg.setColorAt(1, QColor(10, 0, 30, 90))
        p.setBrush(QBrush(vg))
        p.drawPath(sil)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(20, 6, 44, 150), 10))
        p.drawPath(sil)
        p.drawPixmap(0, 0, self.scale_pixmap())  # 비늘 무늬
        # 배판(따뜻하게 빛나는 줄무늬)
        belly = QPainterPath(QPointF(cx - 34, GROUND - 150))
        belly.cubicTo(QPointF(cx - 46, GROUND - 120), QPointF(cx - 36, GROUND - 84),
                      QPointF(cx - 14, GROUND - 52))
        p.setPen(QPen(QColor(255, 198, 110), 16, Qt.SolidLine, Qt.RoundCap))
        p.drawPath(belly)
        p.setPen(QPen(QColor(200, 100, 50, 190), 2))
        for k in range(7):
            q = belly.pointAtPercent(0.08 + k * 0.13)
            p.drawLine(QPointF(q.x() - 9, q.y()), QPointF(q.x() + 9, q.y() + 1))
        # 꼬리 아랫면 빛
        p.setPen(QPen(QColor(255, 170, 90, 90), 4))
        p.drawPath(tail)
        p.restore()

        # 등 가시
        spine = QPainterPath(QPointF(cx + 40, GROUND - 78))
        spine.cubicTo(QPointF(cx + 38, GROUND - 120), QPointF(cx + 30, GROUND - 144),
                      QPointF(cx - 8, GROUND - 178))
        for k in range(7):
            u = 0.05 + k * 0.15
            q = spine.pointAtPercent(u)
            sz = 14 - k * 1.2
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 170, 70) if k % 2 else QColor(255, 210, 120))
            p.drawPolygon(QPolygonF([QPointF(q.x() - 5, q.y() + 2),
                                     QPointF(q.x() + sz * 0.9, q.y() - sz * 0.8),
                                     QPointF(q.x() + 5, q.y() - 3)]))

        # 꼬리 끝에서 타오르는 불
        for r_, col in ((24, QColor(255, 110, 30, 90)), (15, QColor(255, 170, 50, 200)),
                        (8, QColor(255, 244, 190, 255))):
            fl = 1 + 0.15 * math.sin(t * 11 + r_)
            ft = QPainterPath(QPointF(tip.x() - r_ * 0.5, tip.y()))
            ft.quadTo(QPointF(tip.x() - r_ * 0.7, tip.y() - r_), QPointF(tip.x() + sway, tip.y() - r_ * 2.3 * fl))
            ft.quadTo(QPointF(tip.x() + r_ * 0.7, tip.y() - r_), QPointF(tip.x() + r_ * 0.5, tip.y()))
            ft.closeSubpath()
            p.setBrush(col)
            p.drawPath(ft)

        # 뿔(뒤로 휘어짐)
        hx, hy = cx - 44 + sway, GROUND - 204
        horn_col = QColor(244, 230, 255)
        for off in (0, 14):
            h = QPainterPath(QPointF(hx + 2 + off, hy - 16))
            h.cubicTo(QPointF(hx + 16 + off, hy - 38), QPointF(hx + 36 + off, hy - 44),
                      QPointF(hx + 52 + off, hy - 34))
            h.cubicTo(QPointF(hx + 36 + off, hy - 34), QPointF(hx + 24 + off, hy - 28),
                      QPointF(hx + 14 + off, hy - 14))
            p.setBrush(horn_col if off == 0 else QColor(200, 184, 224))
            p.drawPath(h)

        # 손톱, 발톱
        p.setBrush(QColor(255, 240, 220))
        for dx in (-26, -20, -14):
            p.drawEllipse(QPointF(cx + dx - 18, GROUND - 3), 2.6, 3.4)
        for dx in (-22, -16, -10):
            p.drawEllipse(QPointF(cx + dx - 6, GROUND - 2), 2.8, 3.6)

        # 얼굴: 빛나는 눈, 이글거리는 입
        eye = QPointF(hx - 10, hy - 6)
        eg = QRadialGradient(eye, 18)
        eg.setColorAt(0, QColor(255, 230, 120, 190))
        eg.setColorAt(1, QColor(255, 200, 60, 0))
        p.setBrush(QBrush(eg))
        p.drawEllipse(eye, 18, 18)
        p.setBrush(QColor(255, 236, 130))
        eyepath = QPainterPath(QPointF(eye.x() - 10, eye.y() + 1))
        eyepath.quadTo(QPointF(eye.x() + 1, eye.y() - 9), QPointF(eye.x() + 10, eye.y() - 1))
        eyepath.quadTo(QPointF(eye.x(), eye.y() + 5), QPointF(eye.x() - 10, eye.y() + 1))
        p.drawPath(eyepath)
        p.setBrush(QColor(60, 10, 20))
        p.drawEllipse(QPointF(eye.x() - 2, eye.y() - 1), 2, 4)
        p.setPen(QPen(QColor(24, 8, 40), 3.2, Qt.SolidLine, Qt.RoundCap))  # 노려보는 눈썹
        p.drawLine(QPointF(eye.x() - 14, eye.y() - 8), QPointF(eye.x() + 12, eye.y() - 1))
        # 벌린 입 안쪽의 불빛
        p.setPen(Qt.NoPen)
        mg = QRadialGradient(MOUTH[0] + 6, MOUTH[1] + 2, 16)
        mg.setColorAt(0, QColor(255, 250, 200))
        mg.setColorAt(0.5, QColor(255, 150, 40))
        mg.setColorAt(1, QColor(170, 40, 20))
        p.setBrush(QBrush(mg))
        p.drawEllipse(QPointF(MOUTH[0] + 8 + sway, MOUTH[1] + 3), 13, 8)
        p.setBrush(QColor(255, 250, 235))   # 송곳니
        p.drawPolygon(QPolygonF([QPointF(MOUTH[0] + 14 + sway, MOUTH[1] - 3),
                                 QPointF(MOUTH[0] + 20 + sway, MOUTH[1] - 3),
                                 QPointF(MOUTH[0] + 17 + sway, MOUTH[1] + 4)]))

    def draw_fire(self, p):
        """불꽃 알갱이: 더해지는 빛(Plus)으로 겹칠수록 환하게."""
        p.save()
        p.setCompositionMode(QPainter.CompositionMode_Plus)
        p.setPen(Qt.NoPen)
        for x, y, _, _, age, life, kind in self.flames:
            k = age / life
            if kind == 2:  # 떠다니는 불씨
                a = int(150 * (1 - k))
                rr = 3.0 * (1 - k) + 1
                eg = QRadialGradient(x, y, rr * 3)
                eg.setColorAt(0, QColor(255, 200, 100, a))
                eg.setColorAt(1, QColor(255, 120, 40, 0))
                p.setBrush(QBrush(eg))
                p.drawEllipse(QPointF(x, y), rr * 3, rr * 3)
                continue
            if kind == 1:  # 불똥
                a = int(255 * (1 - k))
                p.setBrush(QColor(255, 210, 110, a))
                p.drawEllipse(QPointF(x, y), 2.2 * (1 - k) + 0.8, 2.2 * (1 - k) + 0.8)
                continue
            r = 7 + 26 * k
            g = QRadialGradient(x, y, r)
            core = QColor(255, int(250 - 150 * k), int(190 - 180 * k), int(210 * (1 - k)))
            g.setColorAt(0, core)
            g.setColorAt(0.5, QColor(255, int(150 - 90 * k), 30, int(120 * (1 - k))))
            g.setColorAt(1, QColor(200, 40, 10, 0))
            p.setBrush(QBrush(g))
            p.drawEllipse(QPointF(x, y), r, r)
        p.restore()

    # ---------- 배지 (오른쪽 맨 위, 오리지널) ----------
    def draw_badge(self, p):
        bx, by, r = W - 38, 38, 30
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(40, 20, 80, 60))
        p.drawEllipse(QPointF(bx + 1, by + 3), r, r)
        g = QRadialGradient(bx - 10, by - 12, r * 1.6)
        g.setColorAt(0, QColor(236, 222, 255))
        g.setColorAt(1, QColor(150, 118, 215))
        p.setBrush(QBrush(g))
        p.setPen(QPen(QColor(90, 62, 160), 3))
        p.drawEllipse(QPointF(bx, by), r, r)
        p.setPen(QColor(60, 36, 110))
        font = p.font()
        font.setFamily("Malgun Gothic")
        font.setBold(True)
        font.setPixelSize(22)
        p.setFont(font)
        p.drawText(int(bx - r), int(by - r + 6), int(2 * r), 30, Qt.AlignCenter, "30")
        font.setPixelSize(10)
        p.setFont(font)
        p.drawText(int(bx - r), int(by + 6), int(2 * r), 16, Qt.AlignCenter, "치즈냥")
        # 타자 횟수(몇 번 눌렀는지만 보여 줌)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(60, 36, 110, 200))
        p.drawRoundedRect(int(bx - 36), int(by + r + 6), 72, 18, 9, 9)
        p.setPen(QColor(255, 255, 255))
        font.setPixelSize(11)
        p.setFont(font)
        p.drawText(int(bx - 36), int(by + r + 6), 72, 18, Qt.AlignCenter, f"타자 {self.counter.count}")


def main():
    app = QApplication(sys.argv)
    counter = KeyCounter()
    counter.start()
    pet = Pet(counter)
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
