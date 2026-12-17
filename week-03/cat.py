"""치즈냥 (2D, 살짝 병맛): 진짜 고양이 비율에 눈이 짝짝이.
키보드 자리에는 노란 고무 닭이 누워 있고, 두 발이 번갈아 닭을 톡톡 친다."""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor, QFont, QPainterPath, QPainterPathStroker, QPen, QPolygonF,
)

OUT = QColor(78, 44, 30)
FUR = QColor(241, 160, 78)
FUR_DARK = QColor(201, 106, 44)
CREAM = QColor(255, 241, 218)
PINK = QColor(245, 148, 160)
YELLOW = QColor(255, 212, 28)
YELLOW_LIGHT = QColor(255, 236, 110)
RED = QColor(226, 52, 44)
ORANGE = QColor(238, 120, 40)
LW = 4  # 윤곽선 굵기


def chicken_rect(cx, ground):
    """닭을 누를 수 있는 자리(클릭 판정용)."""
    return QRectF(cx - 150, ground - 64, 296, 68)


def draw_chicken(p, cx, ground, squeak, press):
    """누워 있는 고무 닭 (2D). squeak: 눌렀을 때 찍! 하는 정도, press: 고양이 발이 누른 정도."""
    sq = max(squeak, press * 0.45)
    by = ground - 18
    rx = 100 * (1 + 0.07 * sq)
    ry = 25 * (1 - 0.32 * sq)
    bx = cx + 2
    pen = QPen(OUT, LW, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)

    # 다리 + 빨간 발 (오른쪽으로 쭉)
    for dy in (-7, 8):
        p.setPen(QPen(OUT, 11, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(bx + rx - 8, by + dy), QPointF(bx + rx + 14, by + dy + dy * 0.3))
        p.setPen(QPen(YELLOW, 5, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(bx + rx - 8, by + dy), QPointF(bx + rx + 14, by + dy + dy * 0.3))
        p.setPen(pen)
        p.setBrush(ORANGE)
        p.drawEllipse(QPointF(bx + rx + 20, by + dy * 1.3), 11, 8)

    # 몸통
    p.setPen(pen)
    p.setBrush(YELLOW)
    p.drawEllipse(QPointF(bx, by), rx, ry)
    p.setPen(Qt.NoPen)
    p.setBrush(YELLOW_LIGHT)                      # 윗면 하이라이트(2D 띠)
    p.drawEllipse(QPointF(bx - 10, by - ry * 0.45), rx * 0.78, ry * 0.28)
    p.setPen(QPen(QColor(220, 160, 10), 3, Qt.SolidLine, Qt.RoundCap))   # 날개 주름
    for k in (0, 1):
        w = QPainterPath(QPointF(bx - 20 + k * 36, by - 2))
        w.quadTo(QPointF(bx - 2 + k * 36, by + ry * 0.6), QPointF(bx + 22 + k * 36, by - 2))
        p.drawPath(w)

    # 머리(왼쪽): 목 + 머리 + 볏 + 부리
    hx, hy = cx - 112 - 4 * sq, ground - 34 - 2 * sq
    p.setPen(pen)
    p.setBrush(YELLOW)
    neck = QPainterPath(QPointF(bx - rx + 14, by - 8))
    neck.quadTo(QPointF(cx - 100, ground - 36), QPointF(hx + 4, hy + 8))
    st = QPainterPathStroker()
    st.setWidth(20)
    st.setCapStyle(Qt.RoundCap)
    p.setBrush(YELLOW)
    p.drawPath(st.createStroke(neck))
    p.setPen(Qt.NoPen)
    p.drawPath(st.createStroke(neck))
    p.setPen(pen)
    p.drawEllipse(QPointF(hx, hy), 23, 21)
    # 볏
    p.setBrush(RED)
    for dx, r in ((-9, 7), (1, 9), (11, 7)):
        p.drawEllipse(QPointF(hx + dx, hy - 21 - r * 0.3), r, r)
    # 부리 (O 모양으로 벌림)
    p.setBrush(ORANGE)
    p.drawEllipse(QPointF(hx - 24, hy + 6), 10 + 3 * sq, 9 + 3 * sq)
    p.setBrush(QColor(110, 30, 20))
    p.drawEllipse(QPointF(hx - 25, hy + 6), 4.5 + 2 * sq, 4.5 + 2 * sq)
    # 놀란 눈 (찍! 하면 튀어나옴)
    p.setBrush(QColor(255, 255, 255))
    er = 8 + 3 * sq
    p.drawEllipse(QPointF(hx - 6, hy - 5), er, er)
    p.drawEllipse(QPointF(hx + 10, hy - 5), er, er)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(20, 10, 10))
    p.drawEllipse(QPointF(hx - 8, hy - 5), 3, 3)
    p.drawEllipse(QPointF(hx + 8, hy - 5), 3, 3)
    # 빨간 나비넥타이
    p.setPen(pen)
    p.setBrush(RED)
    bxp, byp = cx - 90, ground - 30
    p.drawPolygon(QPolygonF([QPointF(bxp, byp), QPointF(bxp - 10, byp - 9),
                             QPointF(bxp - 10, byp + 9)]))
    p.drawPolygon(QPolygonF([QPointF(bxp, byp), QPointF(bxp + 10, byp - 9),
                             QPointF(bxp + 10, byp + 9)]))
    p.drawEllipse(QPointF(bxp, byp), 4, 4)


def _fill(p, color):
    p.setPen(QPen(OUT, LW, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(color)


def draw_cat(p, cx, ground, t, paw=(0.0, 0.0), happy=0.0, squeak=0.0):
    dip = max(paw) * 4
    hy = ground - 104 + dip + math.sin(t * 2.2) * 1.2   # 눈높이 기준 머리 위치
    press = max(paw)

    # 바닥 그림자 (2D 납작)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(60, 30, 10, 60))
    p.drawEllipse(QPointF(cx + 6, ground + 5), 170, 10)

    # 꼬리 (머리 뒤, 살랑)
    sway = math.sin(t * 2.0) * 14
    tail = QPainterPath(QPointF(cx + 80, ground - 30))
    tail.cubicTo(QPointF(cx + 150, ground - 24), QPointF(cx + 150, ground - 96),
                 QPointF(cx + 124 + sway, ground - 146))
    st = QPainterPathStroker()
    st.setCapStyle(Qt.RoundCap)
    st.setWidth(26)
    p.setPen(Qt.NoPen)
    p.setBrush(OUT)
    p.drawPath(st.createStroke(tail))
    st.setWidth(18)
    p.setBrush(FUR)
    p.drawPath(st.createStroke(tail))
    p.setPen(QPen(FUR_DARK, 5, Qt.SolidLine, Qt.RoundCap))
    for u in (0.4, 0.58, 0.76):
        q = tail.pointAtPercent(u)
        p.drawLine(QPointF(q.x() - 7, q.y() + 2), QPointF(q.x() + 7, q.y() - 2))

    # 귀: 왼쪽은 쫑긋, 오른쪽은 병맛으로 꺾임
    _fill(p, FUR)
    p.drawPolygon(QPolygonF([QPointF(cx - 84, hy - 44), QPointF(cx - 98, hy - 128),
                             QPointF(cx - 34, hy - 70)]))
    p.drawPolygon(QPolygonF([QPointF(cx + 84, hy - 44), QPointF(cx + 112, hy - 100),
                             QPointF(cx + 34, hy - 70)]))
    p.setPen(Qt.NoPen)
    p.setBrush(PINK)
    p.drawPolygon(QPolygonF([QPointF(cx - 78, hy - 56), QPointF(cx - 88, hy - 108),
                             QPointF(cx - 48, hy - 72)]))
    p.drawPolygon(QPolygonF([QPointF(cx + 78, hy - 56), QPointF(cx + 96, hy - 90),
                             QPointF(cx + 48, hy - 72)]))

    # 머리: 볼이 넓고 턱이 좁은 진짜 고양이 얼굴
    head = QPainterPath(QPointF(cx - 76, hy - 62))
    head.cubicTo(QPointF(cx - 112, hy - 34), QPointF(cx - 134, hy + 8), QPointF(cx - 108, hy + 42))
    head.cubicTo(QPointF(cx - 82, hy + 72), QPointF(cx - 44, hy + 80), QPointF(cx, hy + 80))
    head.cubicTo(QPointF(cx + 44, hy + 80), QPointF(cx + 82, hy + 72), QPointF(cx + 108, hy + 42))
    head.cubicTo(QPointF(cx + 134, hy + 8), QPointF(cx + 112, hy - 34), QPointF(cx + 76, hy - 62))
    head.cubicTo(QPointF(cx + 30, hy - 76), QPointF(cx - 30, hy - 76), QPointF(cx - 76, hy - 62))
    _fill(p, FUR)
    p.drawPath(head)

    # 줄무늬 (이마 M자, 볼 줄)
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(FUR_DARK, 6, Qt.SolidLine, Qt.RoundCap))
    for dx, lean in ((-18, 4), (0, 0), (18, -4)):
        p.drawLine(QPointF(cx + dx, hy - 72), QPointF(cx + dx + lean, hy - 46))
    for side in (-1, 1):
        for dy in (-2, 16):
            p.drawLine(QPointF(cx + side * 110, hy + dy), QPointF(cx + side * 88, hy + dy + 3))

    # 주둥이 (크림색)
    p.setPen(Qt.NoPen)
    p.setBrush(CREAM)
    p.drawEllipse(QPointF(cx - 17, hy + 42), 27, 21)
    p.drawEllipse(QPointF(cx + 17, hy + 42), 27, 21)

    # ---- 눈: 병맛 ----
    ex_l, ex_r, ey = cx - 42, cx + 42, hy - 2
    blink = (t % 4.0) < 0.15
    if happy > 0.5:
        # 신나서 사시가 됨 (눈동자가 코 쪽으로 몰림 + 덜덜)
        jit = math.sin(t * 38) * 1.6
        for ex, d in ((ex_l, 1), (ex_r, -1)):
            p.setPen(QPen(OUT, 3.2))
            p.setBrush(QColor(255, 255, 255))
            p.drawEllipse(QPointF(ex, ey), 19, 19)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(20, 10, 10))
            p.drawEllipse(QPointF(ex + d * 7 + jit, ey + 1), 4.2, 4.2)
    elif blink:
        p.setPen(QPen(OUT, 4, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(ex_l - 14, ey), QPointF(ex_l + 14, ey))
        p.drawLine(QPointF(ex_r - 11, ey), QPointF(ex_r + 11, ey))
    else:
        # 왼눈: 크고 멍하게 위를 봄 / 오른눈: 작고 반쯤 감고 다른 곳을 봄
        p.setPen(QPen(OUT, 3.2))
        p.setBrush(QColor(255, 255, 255))
        p.drawEllipse(QPointF(ex_l, ey), 20, 20)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(20, 10, 10))
        p.drawEllipse(QPointF(ex_l + 6, ey - 7), 4.5, 7)          # 세로로 가는 동공
        p.setPen(QPen(OUT, 3.2))
        p.setBrush(QColor(255, 255, 255))
        p.drawEllipse(QPointF(ex_r, ey + 3), 14, 14)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(20, 10, 10))
        p.drawEllipse(QPointF(ex_r - 5, ey + 7), 3.4, 5.4)
        p.setBrush(FUR)                                             # 반쯤 감긴 눈꺼풀
        lid = QPainterPath()
        lid.addRect(QRectF(ex_r - 16, ey - 13, 32, 16))
        eye_clip = QPainterPath()
        eye_clip.addEllipse(QPointF(ex_r, ey + 3), 14, 14)
        p.drawPath(lid.intersected(eye_clip))
        p.setPen(QPen(OUT, 3.2, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(ex_r - 14, ey + 3), QPointF(ex_r + 14, ey + 3))
    # 짝짝이 눈썹
    p.setPen(QPen(OUT, 3.4, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(ex_l - 14, ey - 30), QPointF(ex_l + 12, ey - 34 - 6 * happy))
    p.drawLine(QPointF(ex_r - 12, ey - 20), QPointF(ex_r + 14, ey - 15 + 4 * happy))

    # 코와 입
    p.setPen(QPen(OUT, 2.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(PINK)
    p.drawPolygon(QPolygonF([QPointF(cx - 9, hy + 24), QPointF(cx + 9, hy + 24), QPointF(cx, hy + 36)]))
    p.setBrush(Qt.NoBrush)
    p.drawLine(QPointF(cx, hy + 36), QPointF(cx, hy + 43))
    if happy > 0.5:   # 입 쩍 벌리고 혀 내밀고 신남
        p.setBrush(QColor(120, 36, 52))
        m = QPainterPath(QPointF(cx - 18, hy + 44))
        m.quadTo(QPointF(cx, hy + 80), QPointF(cx + 18, hy + 44))
        m.closeSubpath()
        p.drawPath(m)
        p.setPen(Qt.NoPen)
        p.setBrush(PINK)
        p.drawEllipse(QPointF(cx, hy + 63), 9, 7)
    else:
        m = QPainterPath(QPointF(cx - 18, hy + 48))
        m.quadTo(QPointF(cx - 9, hy + 56), QPointF(cx, hy + 43))
        m.quadTo(QPointF(cx + 9, hy + 56), QPointF(cx + 18, hy + 48))
        p.drawPath(m)
        # 혀를 쏙 내밀고 있음 (블렙)
        p.setBrush(PINK)
        tongue = QPainterPath(QPointF(cx + 5, hy + 52))
        tongue.quadTo(QPointF(cx + 5, hy + 68), QPointF(cx + 14, hy + 66))
        tongue.quadTo(QPointF(cx + 21, hy + 62), QPointF(cx + 15, hy + 51))
        p.drawPath(tongue)

    # 수염 (길게)
    p.setPen(QPen(QColor(255, 250, 240), 2.4, Qt.SolidLine, Qt.RoundCap))
    for side in (-1, 1):
        for k, dy in enumerate((-4, 8, 20)):
            wob = math.sin(t * 2 + k) * 1.5
            p.drawLine(QPointF(cx + side * 40, hy + 38 + dy * 0.4),
                       QPointF(cx + side * 150, hy + 22 + dy * 1.7 + wob))

    # 고무 닭
    draw_chicken(p, cx, ground, squeak, press)

    # 두 발 (납작한 2D): 쉬면 얼굴 옆, 칠 때 닭 위로 톡
    top = ground - 38
    for side, v in ((-1, paw[0]), (1, paw[1])):
        px = cx + side * (126 - 30 * v)
        py = hy + 12 + (top - (hy + 12)) * v
        _fill(p, CREAM)
        p.drawEllipse(QPointF(px, py), 31, 25 - 4 * v)
        p.setPen(QPen(OUT, 2.6, Qt.SolidLine, Qt.RoundCap))
        for dx in (-9, 0, 9):
            p.drawLine(QPointF(px + dx, py - 25 + 4 * v), QPointF(px + dx, py - 15 + 3 * v))
        p.setPen(Qt.NoPen)
        p.setBrush(PINK)
        p.drawEllipse(QPointF(px, py + 6), 11, 8)
    draw_bubble(p, cx, ground, squeak)


def draw_bubble(p, cx, ground, squeak):
    """닭을 눌렀을 때 나오는 꼬끼오 말풍선."""
    if squeak > 0.15:
        a = min(1.0, squeak * 1.5)
        bx, by = cx - 150, ground - 112
        p.setPen(QPen(QColor(78, 44, 30, int(255 * a)), 3))
        p.setBrush(QColor(255, 255, 255, int(255 * a)))
        p.drawRoundedRect(QRectF(bx - 6, by - 6, 112, 36), 14, 14)
        p.drawPolygon(QPolygonF([QPointF(bx + 20, by + 29), QPointF(bx + 40, by + 29),
                                 QPointF(bx + 34, by + 46)]))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, int(255 * a)))
        p.drawRect(QRectF(bx + 22, by + 27, 16, 4))
        f = QFont("Malgun Gothic")
        f.setPixelSize(22)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor(226, 52, 44, int(255 * a)))
        p.drawText(QRectF(bx - 6, by - 6, 112, 36), Qt.AlignCenter, "꼬끼오!")
