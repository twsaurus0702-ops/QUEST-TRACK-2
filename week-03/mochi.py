"""콩떡이: 머리만 빼꼼 내밀고 두 발로 키보드를 번갈아 치는 오리지널 캐릭터 (그리기 함수)."""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush, QColor, QLinearGradient, QPainterPath, QPen, QRadialGradient,
)

OUTLINE = QColor(70, 96, 92)


def draw_mochi(p, cx, ground, t, paw=(0.0, 0.0), happy=0.0):
    """paw: 왼발/오른발이 내려친 정도(0~1). happy: 기쁨(0~1)."""
    dip = max(paw) * 5            # 칠 때 머리가 살짝 내려앉음
    breath = math.sin(t * 2.2) * 1.5
    hy = ground - 78 + dip - breath      # 머리 중심 y
    hx_r, hy_r = 118, 80

    # 바닥 그림자
    p.setPen(Qt.NoPen)
    sg = QRadialGradient(cx, ground + 4, 150)
    sg.setColorAt(0, QColor(30, 50, 50, 90))
    sg.setColorAt(1, QColor(30, 50, 50, 0))
    p.setBrush(QBrush(sg))
    p.drawEllipse(QPointF(cx, ground + 4), 150, 14)

    # 귀 (둥근 곰 귀)
    for side in (-1, 1):
        ex, ey = cx + side * 80, hy - 62
        eg = QRadialGradient(ex - 5, ey - 6, 34)
        eg.setColorAt(0, QColor(214, 246, 232))
        eg.setColorAt(1, QColor(140, 206, 184))
        p.setPen(QPen(OUTLINE, 3))
        p.setBrush(QBrush(eg))
        p.drawEllipse(QPointF(ex, ey), 27, 25)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 180, 190))
        p.drawEllipse(QPointF(ex, ey + 2), 13, 12)

    # 머리(모찌처럼 말랑한 덩어리)
    head = QPainterPath()
    head.addRoundedRect(QRectF(cx - hx_r, hy - hy_r, hx_r * 2, hy_r * 2 + 40), 76, 70)
    g = QRadialGradient(cx - 40, hy - 50, 190)
    g.setColorAt(0, QColor(244, 255, 250))
    g.setColorAt(0.45, QColor(196, 238, 220))
    g.setColorAt(1, QColor(134, 202, 178))
    p.setPen(QPen(OUTLINE, 3.5))
    p.setBrush(QBrush(g))
    p.drawPath(head)
    # 윗면 반사광
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 255, 255, 170))
    p.drawEllipse(QPointF(cx - 62, hy - 56), 26, 11)
    p.setBrush(QColor(255, 255, 255, 120))
    p.drawEllipse(QPointF(cx - 30, hy - 66), 8, 4)

    # 이마의 노란 새싹 무늬
    p.setBrush(QColor(255, 214, 90))
    p.setPen(QPen(OUTLINE, 2))
    leaf = QPainterPath(QPointF(cx, hy - 64))
    leaf.quadTo(QPointF(cx - 12, hy - 84), QPointF(cx - 2, hy - 98))
    leaf.quadTo(QPointF(cx + 14, hy - 82), QPointF(cx, hy - 64))
    p.drawPath(leaf)

    # 얼굴
    fy = hy + 8
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 150, 175, 130 + int(70 * happy)))
    p.drawEllipse(QPointF(cx - 66, fy + 14), 17, 10)
    p.drawEllipse(QPointF(cx + 66, fy + 14), 17, 10)
    if happy > 0.5:
        p.setPen(QPen(QColor(50, 40, 60), 5, Qt.SolidLine, Qt.RoundCap))
        p.setBrush(Qt.NoBrush)
        for side in (-1, 1):
            x = cx + side * 40
            path = QPainterPath(QPointF(x - 11, fy + 4))
            path.quadTo(QPointF(x, fy - 14), QPointF(x + 11, fy + 4))
            p.drawPath(path)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(120, 40, 70))
        m = QPainterPath(QPointF(cx - 16, fy + 16))
        m.quadTo(QPointF(cx, fy + 46), QPointF(cx + 16, fy + 16))
        m.closeSubpath()
        p.drawPath(m)
        p.setBrush(QColor(255, 130, 150))
        p.drawEllipse(QPointF(cx, fy + 30), 8, 5)
    else:
        blink = 0.1 if (t % 4.0) < 0.15 else 1.0
        for side in (-1, 1):
            x = cx + side * 40
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(50, 40, 60))
            p.drawEllipse(QPointF(x, fy), 8.5, 10.5 * blink)
            if blink > 0.5:
                p.setBrush(QColor(255, 255, 255))
                p.drawEllipse(QPointF(x - 3, fy - 4), 3.4, 3.8)
        p.setPen(QPen(QColor(50, 40, 60), 3.2, Qt.SolidLine, Qt.RoundCap))
        p.setBrush(Qt.NoBrush)
        m = QPainterPath(QPointF(cx - 12, fy + 16))
        m.quadTo(QPointF(cx - 6, fy + 25), QPointF(cx, fy + 17))
        m.quadTo(QPointF(cx + 6, fy + 25), QPointF(cx + 12, fy + 16))
        p.drawPath(m)

    # 키보드(머리 앞, 바닥에)
    kw, ky = 300, ground - 22
    kb = QLinearGradient(0, ky, 0, ky + 24)
    kb.setColorAt(0, QColor(250, 252, 255))
    kb.setColorAt(1, QColor(196, 208, 226))
    p.setPen(QPen(QColor(110, 124, 150), 2))
    p.setBrush(QBrush(kb))
    p.drawRoundedRect(QRectF(cx - kw / 2, ky, kw, 24), 8, 8)
    p.setPen(QPen(QColor(140, 154, 180, 170), 1.2))
    for i in range(1, 14):
        x = cx - kw / 2 + kw * i / 14
        p.drawLine(QPointF(x, ky + 4), QPointF(x, ky + 20))
    p.drawLine(QPointF(cx - kw / 2 + 6, ky + 12), QPointF(cx + kw / 2 - 6, ky + 12))

    # 두 발: 쉬면 얼굴 옆에 번쩍, 누르면 키보드로 쿵
    for side, v in ((-1, paw[0]), (1, paw[1])):
        px = cx + side * (112 - 22 * v)
        py = hy + 6 + (ky + 8 - (hy + 6)) * v
        pg = QRadialGradient(px - 8, py - 10, 46)
        pg.setColorAt(0, QColor(252, 255, 253))
        pg.setColorAt(1, QColor(170, 222, 202))
        p.setPen(QPen(OUTLINE, 3.2))
        p.setBrush(QBrush(pg))
        p.drawEllipse(QPointF(px, py), 38, 32 - 5 * v)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 150, 175))
        p.drawEllipse(QPointF(px, py + 7), 14, 10)          # 발바닥 젤리
        for dx in (-17, -6, 6, 17):
            p.drawEllipse(QPointF(px + dx, py - 11 - (3 if abs(dx) < 10 else 0)), 5, 6)
