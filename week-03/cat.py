"""치즈냥: 머리만 빼꼼 내밀고 두 발로 키보드를 번갈아 치는 주황 줄무늬 고양이 (오리지널)."""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush, QColor, QLinearGradient, QPainterPath, QPainterPathStroker, QPen,
    QPolygonF, QRadialGradient,
)

OUT = QColor(112, 64, 38)        # 윤곽선 (진한 갈색)
FUR_LIGHT = QColor(255, 226, 172)
FUR = QColor(255, 178, 92)
FUR_DARK = QColor(226, 128, 52)
CREAM = QColor(255, 246, 228)
PINK = QColor(255, 150, 170)


def _stripe(p, x, y, dx, dy, w=5):
    path = QPainterPath(QPointF(x, y))
    path.quadTo(QPointF(x + dx * 0.4, y + dy * 0.7), QPointF(x + dx, y + dy))
    p.setPen(QPen(FUR_DARK, w, Qt.SolidLine, Qt.RoundCap))
    p.setBrush(Qt.NoBrush)
    p.drawPath(path)


def draw_cat(p, cx, ground, t, paw=(0.0, 0.0), happy=0.0):
    """paw: 왼발/오른발이 내려친 정도(0~1). happy: 기쁨(0~1)."""
    dip = max(paw) * 5
    breath = math.sin(t * 2.2) * 1.5
    hy = ground - 80 + dip - breath
    hx_r, hy_r = 112, 76

    # 바닥 그림자
    p.setPen(Qt.NoPen)
    sg = QRadialGradient(cx, ground + 4, 150)
    sg.setColorAt(0, QColor(60, 30, 10, 90))
    sg.setColorAt(1, QColor(60, 30, 10, 0))
    p.setBrush(QBrush(sg))
    p.drawEllipse(QPointF(cx, ground + 4), 150, 14)

    # 꼬리 (머리 뒤에서 살랑살랑)
    sway = math.sin(t * 2.0) * 16
    tail = QPainterPath(QPointF(cx + 96, ground - 30))
    tail.cubicTo(QPointF(cx + 140, ground - 20), QPointF(cx + 148, ground - 90),
                 QPointF(cx + 128 + sway, ground - 140))
    st = QPainterPathStroker()
    st.setCapStyle(Qt.RoundCap)
    st.setWidth(28)
    p.setPen(Qt.NoPen)
    p.setBrush(OUT)
    p.drawPath(st.createStroke(tail))
    st.setWidth(21)
    p.setBrush(FUR)
    p.drawPath(st.createStroke(tail))
    for u in (0.35, 0.55, 0.75):  # 꼬리 줄무늬
        q = tail.pointAtPercent(u)
        p.setPen(QPen(FUR_DARK, 5, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(q.x() - 8, q.y() + 2), QPointF(q.x() + 8, q.y() - 2))
    q = tail.pointAtPercent(1.0)
    p.setPen(Qt.NoPen)
    p.setBrush(CREAM)
    p.drawEllipse(q, 10, 10)

    # 귀 (뾰족, 살짝 까딱)
    twitch = math.sin(t * 1.3) * 3 if (t % 5.0) < 0.6 else 0
    for side in (-1, 1):
        base = cx + side * 66
        tip = QPointF(cx + side * (92 + twitch), hy - 118)
        ear = QPainterPath(QPointF(base - side * 34, hy - 52))
        ear.quadTo(QPointF(cx + side * 98, hy - 92), tip)
        ear.quadTo(QPointF(cx + side * 108, hy - 72), QPointF(cx + side * 104, hy - 34))
        ear.closeSubpath()
        eg = QLinearGradient(tip, QPointF(base, hy - 50))
        eg.setColorAt(0, FUR_DARK)
        eg.setColorAt(1, FUR)
        p.setPen(QPen(OUT, 3.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(QBrush(eg))
        p.drawPath(ear)
        p.setPen(Qt.NoPen)
        p.setBrush(PINK)
        inner = QPolygonF([QPointF(cx + side * 80, hy - 60), QPointF(cx + side * 92, hy - 100),
                           QPointF(cx + side * 98, hy - 58)])
        p.drawPolygon(inner)

    # 머리 + 볼 털
    head = QPainterPath()
    head.addRoundedRect(QRectF(cx - hx_r, hy - hy_r, hx_r * 2, hy_r * 2 + 40), 72, 66)
    for side in (-1, 1):
        tuft = QPolygonF([QPointF(cx + side * 104, hy + 6), QPointF(cx + side * 132, hy + 26),
                          QPointF(cx + side * 104, hy + 40)])
        head.addPolygon(tuft)
    g = QRadialGradient(cx - 40, hy - 50, 190)
    g.setColorAt(0, FUR_LIGHT)
    g.setColorAt(0.5, FUR)
    g.setColorAt(1, FUR_DARK)
    p.setPen(QPen(OUT, 3.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(QBrush(g))
    p.drawPath(head)
    # 반사광
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 255, 255, 150))
    p.drawEllipse(QPointF(cx - 62, hy - 54), 24, 10)

    # 줄무늬 (이마, 볼)
    _stripe(p, cx - 16, hy - 74, 4, 20)
    _stripe(p, cx, hy - 76, 0, 22)
    _stripe(p, cx + 16, hy - 74, -4, 20)
    for side in (-1, 1):
        _stripe(p, cx + side * 100, hy - 6, -side * 18, 5, 4)
        _stripe(p, cx + side * 102, hy + 12, -side * 18, 2, 4)

    # 얼굴
    fy = hy + 6
    # 주둥이(크림색)
    mg = QRadialGradient(cx, fy + 24, 50)
    mg.setColorAt(0, QColor(255, 252, 244))
    mg.setColorAt(1, CREAM)
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(mg))
    p.drawEllipse(QPointF(cx - 18, fy + 24), 28, 22)
    p.drawEllipse(QPointF(cx + 18, fy + 24), 28, 22)
    # 볼터치
    p.setBrush(QColor(255, 120, 150, 120 + int(70 * happy)))
    p.drawEllipse(QPointF(cx - 72, fy + 18), 15, 9)
    p.drawEllipse(QPointF(cx + 72, fy + 18), 15, 9)
    # 눈
    if happy > 0.5:
        p.setPen(QPen(QColor(60, 34, 24), 5, Qt.SolidLine, Qt.RoundCap))
        p.setBrush(Qt.NoBrush)
        for side in (-1, 1):
            x = cx + side * 44
            path = QPainterPath(QPointF(x - 12, fy + 4))
            path.quadTo(QPointF(x, fy - 15), QPointF(x + 12, fy + 4))
            p.drawPath(path)
    else:
        blink = 0.1 if (t % 4.0) < 0.15 else 1.0
        for side in (-1, 1):
            x = cx + side * 44
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(60, 34, 24))
            p.drawEllipse(QPointF(x, fy), 9.5, 12 * blink)
            if blink > 0.5:
                p.setBrush(QColor(120, 200, 120, 190))   # 초록빛 눈동자 아랫부분
                p.drawEllipse(QPointF(x, fy + 4), 6, 4)
                p.setBrush(QColor(255, 255, 255))
                p.drawEllipse(QPointF(x - 3.5, fy - 5), 3.8, 4.2)
                p.drawEllipse(QPointF(x + 3, fy + 3), 1.8, 1.8)
    # 코 + 입
    p.setPen(Qt.NoPen)
    p.setBrush(PINK)
    nose = QPainterPath(QPointF(cx - 7, fy + 10))
    nose.quadTo(QPointF(cx, fy + 8), QPointF(cx + 7, fy + 10))
    nose.quadTo(QPointF(cx + 3, fy + 19), QPointF(cx, fy + 20))
    nose.quadTo(QPointF(cx - 3, fy + 19), QPointF(cx - 7, fy + 10))
    p.drawPath(nose)
    p.setPen(QPen(QColor(60, 34, 24), 3, Qt.SolidLine, Qt.RoundCap))
    p.setBrush(Qt.NoBrush)
    if happy > 0.5:   # 활짝 웃는 입
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(130, 40, 60))
        m = QPainterPath(QPointF(cx - 15, fy + 24))
        m.quadTo(QPointF(cx, fy + 54), QPointF(cx + 15, fy + 24))
        m.closeSubpath()
        p.drawPath(m)
        p.setBrush(QColor(255, 130, 150))
        p.drawEllipse(QPointF(cx, fy + 38), 8, 5)
    else:
        p.drawLine(QPointF(cx, fy + 20), QPointF(cx, fy + 25))
        m = QPainterPath(QPointF(cx - 13, fy + 26))
        m.quadTo(QPointF(cx - 6, fy + 34), QPointF(cx, fy + 25))
        m.quadTo(QPointF(cx + 6, fy + 34), QPointF(cx + 13, fy + 26))
        p.drawPath(m)
    # 수염
    p.setPen(QPen(QColor(110, 70, 50, 150), 1.8, Qt.SolidLine, Qt.RoundCap))
    for side in (-1, 1):
        for k, dy in enumerate((-4, 6, 16)):
            wob = math.sin(t * 2 + k) * 1.5
            p.drawLine(QPointF(cx + side * 56, fy + 22 + dy * 0.5),
                       QPointF(cx + side * 116, fy + 14 + dy * 1.6 + wob))

    # 키보드
    kw, ky = 300, ground - 22
    kb = QLinearGradient(0, ky, 0, ky + 24)
    kb.setColorAt(0, QColor(252, 252, 255))
    kb.setColorAt(1, QColor(198, 206, 226))
    p.setPen(QPen(QColor(110, 118, 150), 2))
    p.setBrush(QBrush(kb))
    p.drawRoundedRect(QRectF(cx - kw / 2, ky, kw, 24), 8, 8)
    p.setPen(QPen(QColor(140, 150, 180, 170), 1.2))
    for i in range(1, 14):
        x = cx - kw / 2 + kw * i / 14
        p.drawLine(QPointF(x, ky + 4), QPointF(x, ky + 20))
    p.drawLine(QPointF(cx - kw / 2 + 6, ky + 12), QPointF(cx + kw / 2 - 6, ky + 12))

    # 두 발: 쉬면 얼굴 옆, 누르면 키보드로 톡
    for side, v in ((-1, paw[0]), (1, paw[1])):
        px = cx + side * (116 - 24 * v)
        py = hy + 8 + (ky + 8 - (hy + 8)) * v
        pg = QRadialGradient(px - 8, py - 10, 46)
        pg.setColorAt(0, QColor(255, 250, 238))
        pg.setColorAt(1, QColor(255, 204, 140))
        p.setPen(QPen(OUT, 3.2))
        p.setBrush(QBrush(pg))
        p.drawEllipse(QPointF(px, py), 38, 32 - 5 * v)
        p.setPen(QPen(FUR_DARK, 4, Qt.SolidLine, Qt.RoundCap))   # 팔 줄무늬
        p.drawLine(QPointF(px - side * 30, py - 14), QPointF(px - side * 22, py - 18))
        p.setPen(Qt.NoPen)
        p.setBrush(PINK)
        p.drawEllipse(QPointF(px, py + 7), 14, 10)
        for dx in (-17, -6, 6, 17):
            p.drawEllipse(QPointF(px + dx, py - 11 - (3 if abs(dx) < 10 else 0)), 5, 6)
