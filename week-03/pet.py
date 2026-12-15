"""말랑이 데스크톱 펫 (오리지널 캐릭터).

단계 1: 투명한 창, 항상 위, 오른쪽 아래 구석, 드래그 이동, 우클릭 끝내기
단계 2: 3D 느낌으로 숨 쉬듯 출렁이고 눈을 깜빡이는 말랑이
단계 3: 타자 횟수 세기(어떤 키인지는 저장도 전송도 안 함) + 기뻐하는 동작
단계 4: 5초 동안 안 치면 불꽃 말랑이로 변신해 불을 내뿜음, 치면 돌아옴
단계 5: 오른쪽 위 오리지널 배지
"""
import math
import random
import sys
import time

from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import (
    QAction, QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen,
    QPolygonF, QRadialGradient,
)
from PySide6.QtWidgets import QApplication, QMenu, QWidget

W, H = 400, 340
CX = 250          # 몸 가운데 x (왼쪽에 불꽃 자리를 남겨 둠)
GROUND = 312      # 바닥 y
IDLE_SECONDS = 5.0  # 이만큼 안 치면 변신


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
        self.flames = []     # [x, y, vx, vy, 나이, 수명]
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)

    # ---------- 움직임 갱신 ----------
    def tick(self):
        self.t = self.clock() - self.t0
        typing = self.clock() - self.counter.last < 0.7
        target = 1.0 if typing else 0.0
        self.happy += (target - self.happy) * 0.15

        # 변신 진행도: 쉬면 0.8초에 걸쳐 변신, 치면 0.4초에 돌아옴
        idle = self.clock() - self.counter.last >= IDLE_SECONDS
        step = 1 / 50
        self.form = min(1.0, self.form + step) if idle else max(0.0, self.form - step * 2)

        # 불꽃 알갱이: 입에서 왼쪽 위로 뿜는다
        if self.form > 0.95:
            for _ in range(4):
                self.flames.append([CX - 56, GROUND - 188,
                                    random.uniform(-6.5, -3.0), random.uniform(-2.6, -0.2),
                                    0, random.uniform(34, 52)])
        for fl in self.flames:
            fl[0] += fl[2]
            fl[1] += fl[3]
            fl[3] -= 0.05
            fl[4] += 1
        self.flames = [fl for fl in self.flames if fl[4] < fl[5]]
        self.update()

    # ---------- 마우스 ----------
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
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
            self.pop(p, 1 - f * 0.6)
            self.draw_slime(p)
        else:
            self.pop(p, 0.7 + (f - 0.5) * 0.6)
            self.draw_dragon(p)
        p.restore()
        if f > 0.5:
            for fl in self.flames:
                self.draw_flame(p, fl)
        if 0 < f < 1:  # 변신할 때 번쩍
            a = int(200 * math.sin(math.pi * f))
            g = QRadialGradient(CX, GROUND - 90, 140)
            g.setColorAt(0, QColor(255, 255, 255, a))
            g.setColorAt(1, QColor(255, 220, 160, 0))
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(g))
            p.drawEllipse(QPointF(CX, GROUND - 90), 140, 140)
        self.draw_badge(p)

    def pop(self, p, scale):
        """바닥 가운데를 기준으로 크기를 바꾼다(변신할 때 쏙 들어갔다 나옴)."""
        p.translate(CX, GROUND)
        p.scale(scale, scale)
        p.translate(-CX, -GROUND)

    # ---------- 불꽃 말랑이 ----------
    def draw_flame(self, p, fl):
        x, y, _, _, age, life = fl
        k = age / life
        r = 16 * (1 - k) + 4
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, int(230 - 170 * k), int(90 - 80 * k), int(230 * (1 - k))))
        p.drawEllipse(QPointF(x, y), r, r)
        p.setBrush(QColor(255, 250, 200, int(160 * (1 - k))))
        p.drawEllipse(QPointF(x, y), r * 0.45, r * 0.45)

    def flame_wing(self, p, side, t):
        bx, by = CX + side * 40, GROUND - 150
        for scale, c1, c2 in ((1.0, QColor(255, 90, 20, 225), QColor(255, 200, 60, 235)),
                              (0.6, QColor(255, 170, 40, 235), QColor(255, 250, 190, 245))):
            poly = QPolygonF()
            poly.append(QPointF(bx, by))
            for i in range(5):
                a0 = math.radians(-100 + 18 * i) if side > 0 else math.radians(-80 - 18 * i)
                a1 = a0 + (math.radians(9) if side > 0 else -math.radians(9))
                L = (82 + 18 * math.sin(t * 9 + i * 1.7 + side)) * scale
                poly.append(QPointF(bx + math.cos(a0) * L * 0.5, by + math.sin(a0) * L * 0.5))
                poly.append(QPointF(bx + math.cos(a1) * L, by + math.sin(a1) * L))
            poly.append(QPointF(bx + side * 8, by + 6))
            g = QLinearGradient(bx, by, bx + side * 20, by - 90 * scale)
            g.setColorAt(0, c2)
            g.setColorAt(1, c1)
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(g))
            p.drawPolygon(poly)

    def draw_dragon(self, p):
        t = self.t
        sway = math.sin(t * 3) * 3
        cx, cy = CX, GROUND - 98

        self.flame_wing(p, -1, t)   # 불꽃 날개(몸 뒤)
        self.flame_wing(p, 1, t)

        p.setPen(Qt.NoPen)
        p.setBrush(QColor(40, 10, 60, 80))
        p.drawEllipse(QPointF(cx, GROUND + 2), 82, 11)

        # 꼬리 + 꼬리 끝 불꽃
        tail = QPainterPath()
        tail.moveTo(cx + 50, GROUND - 30)
        tail.cubicTo(cx + 105, GROUND - 20, cx + 120, GROUND - 70 + sway * 2, cx + 112, GROUND - 105)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(70, 44, 110), 20, Qt.SolidLine, Qt.RoundCap))
        p.drawPath(tail)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 140, 30, 235))
        p.drawPolygon(QPolygonF([QPointF(cx + 100, GROUND - 105),
                                 QPointF(cx + 112, GROUND - 150 - 8 * math.sin(t * 10)),
                                 QPointF(cx + 126, GROUND - 105)]))
        p.setBrush(QColor(255, 235, 140, 240))
        p.drawEllipse(QPointF(cx + 113, GROUND - 112), 6, 9)

        # 몸통(어두운 보라 + 입체감) + 빛나는 배
        g = QRadialGradient(cx - 30, cy - 50, 150)
        g.setColorAt(0, QColor(120, 92, 170))
        g.setColorAt(0.55, QColor(72, 48, 112))
        g.setColorAt(1, QColor(34, 20, 64))
        p.setBrush(QBrush(g))
        p.drawEllipse(QPointF(cx, cy), 68, 86)
        bg = QRadialGradient(cx, cy + 8, 52)
        bg.setColorAt(0, QColor(255, 244, 200, 255))
        bg.setColorAt(1, QColor(255, 170, 60, 200))
        p.setBrush(QBrush(bg))
        p.drawEllipse(QPointF(cx, cy + 12), 42, 58)

        # 발과 팔
        p.setBrush(QColor(52, 32, 88))
        p.drawEllipse(QPointF(cx - 36, GROUND - 6), 24, 11)
        p.drawEllipse(QPointF(cx + 36, GROUND - 6), 24, 11)
        p.setBrush(QColor(60, 38, 100))
        p.drawEllipse(QPointF(cx - 66, cy + 8), 14, 24)
        p.drawEllipse(QPointF(cx + 66, cy + 8), 14, 24)

        # 머리(왼쪽을 향함) + 뿔
        hx, hy = cx - 8 + sway, cy - 98
        p.setBrush(QColor(232, 214, 255))
        p.drawPolygon(QPolygonF([QPointF(hx - 22, hy - 28), QPointF(hx - 34, hy - 62), QPointF(hx - 8, hy - 34)]))
        p.drawPolygon(QPolygonF([QPointF(hx + 22, hy - 28), QPointF(hx + 34, hy - 62), QPointF(hx + 8, hy - 34)]))
        hg = QRadialGradient(hx - 14, hy - 18, 64)
        hg.setColorAt(0, QColor(130, 102, 182))
        hg.setColorAt(1, QColor(48, 30, 84))
        p.setBrush(QBrush(hg))
        p.drawEllipse(QPointF(hx, hy), 40, 36)
        p.drawEllipse(QPointF(hx - 34, hy + 10), 22, 16)  # 주둥이
        p.setBrush(QColor(255, 214, 60))
        p.drawEllipse(QPointF(hx - 18, hy - 6), 7, 6)
        p.drawEllipse(QPointF(hx + 10, hy - 6), 7, 6)
        p.setBrush(QColor(30, 10, 40))
        p.drawEllipse(QPointF(hx - 20, hy - 6), 2.5, 5)
        p.drawEllipse(QPointF(hx + 8, hy - 6), 2.5, 5)
        p.setPen(QPen(QColor(25, 10, 40), 3, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(hx - 28, hy - 16), QPointF(hx - 8, hy - 10))
        p.drawLine(QPointF(hx + 22, hy - 16), QPointF(hx + 2, hy - 10))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 120, 30))
        p.drawEllipse(QPointF(hx - 48, hy + 12), 9, 7)  # 불이 나오는 입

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
        p.drawText(int(bx - r), int(by + 6), int(2 * r), 16, Qt.AlignCenter, "말랑이")
        # 타자 횟수(몇 번 눌렀는지만 보여 줌)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(60, 36, 110, 200))
        p.drawRoundedRect(int(bx - 36), int(by + r + 6), 72, 18, 9, 9)
        p.setPen(QColor(255, 255, 255))
        font.setPixelSize(11)
        p.setFont(font)
        p.drawText(int(bx - 36), int(by + r + 6), 72, 18, Qt.AlignCenter, f"타자 {self.counter.count}")

    def draw_slime(self, p):
        t, hp = self.t, self.happy
        breath = math.sin(t * 2.2) * 0.035
        bounce = abs(math.sin(t * 9)) * 46 * hp
        # 착지할 때 납작, 올라갈 때 길쭉
        squash = (1 - bounce / 46) * 0.10 * hp if hp > 0.05 else 0
        rx = 92 * (1 - breath + squash)
        ry = 78 * (1 + breath - squash)
        cx = CX
        cy = GROUND - ry * 0.85 - bounce

        # 바닥 그림자
        sh = 1 - bounce / 120
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(40, 20, 80, 70))
        p.drawEllipse(QPointF(cx, GROUND + 2), rx * 0.95 * sh, 11 * sh)

        # 몸: 숨 쉬듯 출렁이는 덩어리
        pts = QPolygonF()
        n = 72
        for i in range(n):
            a = 2 * math.pi * i / n
            wob = 1 + 0.025 * math.sin(3 * a + t * 2.4) \
                + 0.02 * math.sin(5 * a - t * 3.1) \
                + hp * 0.03 * math.sin(4 * a + t * 14)
            sy = math.sin(a)
            yr = ry * (0.80 if sy > 0 else 1.0)  # 아래는 납작, 위는 둥글게
            pts.append(QPointF(cx + rx * wob * math.cos(a),
                               cy + yr * wob * sy))
        body = QRadialGradient(cx - rx * 0.35, cy - ry * 0.55, rx * 1.7)
        body.setColorAt(0.0, QColor(232, 214, 255))
        body.setColorAt(0.45, QColor(176, 146, 236))
        body.setColorAt(1.0, QColor(112, 84, 184))
        p.setBrush(QBrush(body))
        p.drawPolygon(pts)

        # 바닥 쪽 반사광
        rim = QLinearGradient(0, cy + ry * 0.3, 0, cy + ry * 0.85)
        rim.setColorAt(0, QColor(255, 255, 255, 0))
        rim.setColorAt(1, QColor(200, 170, 255, 90))
        p.setBrush(QBrush(rim))
        p.drawPolygon(pts)

        # 윗면 하이라이트(빛 반사)
        p.setBrush(QColor(255, 255, 255, 150))
        p.drawEllipse(QPointF(cx - rx * 0.42, cy - ry * 0.55), rx * 0.2, ry * 0.12)
        p.setBrush(QColor(255, 255, 255, 110))
        p.drawEllipse(QPointF(cx - rx * 0.18, cy - ry * 0.72), rx * 0.06, ry * 0.05)

        # 흔드는 팔(몸 앞, 옆구리에 붙임)
        wave = math.sin(t * 13) * 28 * hp
        arm_ang = -20 - 55 * hp + wave
        p.save()
        p.translate(cx + rx * 0.86, cy + ry * 0.05)
        p.rotate(arm_ang)
        g = QLinearGradient(0, 0, 0, -60)
        g.setColorAt(0, QColor(140, 108, 210))
        g.setColorAt(1, QColor(176, 146, 236))
        p.setBrush(QBrush(g))
        p.drawEllipse(QPointF(0, -26), 17, 34)
        p.restore()

        self.draw_face(p, cx, cy - ry * 0.05, rx, hp)

        # 기쁠 때 반짝이
        if hp > 0.3:
            for k in range(5):
                ang = t * 3 + k * 1.26
                sx = cx + math.cos(ang) * (rx + 28)
                sy = cy - ry * 0.5 + math.sin(ang * 1.3) * (ry * 0.9)
                self.sparkle(p, sx, sy, 6 + 3 * math.sin(t * 10 + k), hp)

    def draw_face(self, p, cx, cy, rx, hp):
        t = self.t
        ex = rx * 0.30
        # 볼
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 140, 190, 90 + int(60 * hp)))
        p.drawEllipse(QPointF(cx - ex * 1.65, cy + 16), 11, 7)
        p.drawEllipse(QPointF(cx + ex * 1.65, cy + 16), 11, 7)

        if hp > 0.5:  # 기쁜 눈: ^ ^
            pen = QPen(QColor(35, 20, 60), 4, Qt.SolidLine, Qt.RoundCap)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            for sx in (-1, 1):
                path = QPainterPath()
                x = cx + sx * ex
                path.moveTo(x - 9, cy + 4)
                path.quadTo(x, cy - 12, x + 9, cy + 4)
                p.drawPath(path)
            # 활짝 웃는 입
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(120, 40, 70))
            mouth = QPainterPath()
            mouth.moveTo(cx - 17, cy + 16)
            mouth.quadTo(cx, cy + 50, cx + 17, cy + 16)
            mouth.closeSubpath()
            p.drawPath(mouth)
            p.setBrush(QColor(255, 130, 150))
            p.drawEllipse(QPointF(cx, cy + 29), 8, 5)
        else:
            # 깜빡임(약 4초마다 0.15초)
            blink = 1.0
            ph = t % 4.0
            if ph < 0.15:
                blink = 0.1
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(35, 20, 60))
            for sx in (-1, 1):
                p.drawEllipse(QPointF(cx + sx * ex, cy), 6.5, 6.5 * blink)
            p.setBrush(QColor(255, 255, 255, 230))
            if blink > 0.5:
                for sx in (-1, 1):
                    p.drawEllipse(QPointF(cx + sx * ex - 2, cy - 2.5), 2, 2)
            pen = QPen(QColor(35, 20, 60), 3, Qt.SolidLine, Qt.RoundCap)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            m = QPainterPath()
            m.moveTo(cx - 10, cy + 16)
            m.quadTo(cx, cy + 26, cx + 10, cy + 16)
            p.drawPath(m)

    def sparkle(self, p, x, y, r, alpha):
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 236, 130, int(230 * min(1, alpha))))
        star = QPolygonF()
        for i in range(8):
            a = math.pi * i / 4
            rr = r if i % 2 == 0 else r * 0.3
            star.append(QPointF(x + rr * math.sin(a), y - rr * math.cos(a)))
        p.drawPolygon(star)


def main():
    app = QApplication(sys.argv)
    counter = KeyCounter()
    counter.start()
    pet = Pet(counter)
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
