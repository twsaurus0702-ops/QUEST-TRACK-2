"""도롱이 시안 3장 -> dorong-concepts.png (1단계: 모습 고르기용)"""
import os
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QFont, QGuiApplication, QImage, QPainter,
                           QPainterPath, QPainterPathStroker, QPen, QPolygonF)

INK = QColor(40, 30, 50)
LW = 9
CELL = 420


def pen(w=LW):
    return QPen(INK, w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)


def thick(p, path, width, fill):
    st = QPainterPathStroker()
    st.setCapStyle(Qt.RoundCap)
    st.setJoinStyle(Qt.RoundJoin)
    st.setWidth(width + 2 * LW)
    p.setPen(Qt.NoPen)
    p.setBrush(INK)
    p.drawPath(st.createStroke(path))
    st.setWidth(width)
    p.setBrush(fill)
    p.drawPath(st.createStroke(path))


def poly(p, pts, fill):
    p.setPen(pen())
    p.setBrush(fill)
    p.drawPolygon(QPolygonF([QPointF(*q) for q in pts]))


def dorong(p, body, belly, accent, horns, wing_kind, tail_kind):
    cx = 210
    # 꼬리
    tail = QPainterPath(QPointF(280, 330))
    tail.cubicTo(QPointF(370, 340), QPointF(390, 260), QPointF(350, 230))
    thick(p, tail, 28, body)
    if tail_kind == "leaf":
        poly(p, [(350, 235), (400, 190), (392, 250)], accent)
    elif tail_kind == "star":
        p.setPen(pen(7)); p.setBrush(accent)
        p.drawEllipse(QPointF(352, 226), 20, 20)
    # 작은 날개
    for s in (-1, 1):
        x = cx + s * 92
        if wing_kind == "bat":
            poly(p, [(x - s * 6, 250), (x + s * 78, 170), (x + s * 62, 238),
                     (x + s * 92, 252), (x + s * 40, 290), (x, 290)], accent)
        else:
            p.setPen(pen()); p.setBrush(accent)
            p.drawEllipse(QPointF(x + s * 38, 242), 38, 24)
    # 몸
    p.setPen(pen()); p.setBrush(body)
    p.drawEllipse(QPointF(cx, 305), 100, 92)
    p.setPen(Qt.NoPen); p.setBrush(belly)
    p.drawEllipse(QPointF(cx, 322), 62, 62)
    # 발
    for s in (-1, 1):
        p.setPen(pen()); p.setBrush(body)
        p.drawEllipse(QPointF(cx + s * 58, 388), 36, 20)
    # 뿔
    if horns == 1:
        poly(p, [(cx - 16, 122), (cx, 52), (cx + 16, 122)], accent)
    elif horns == 2:
        poly(p, [(cx - 70, 130), (cx - 86, 62), (cx - 36, 112)], accent)
        poly(p, [(cx + 70, 130), (cx + 86, 62), (cx + 36, 112)], accent)
    else:  # 목 주름 대신 머리 위 잎사귀 볏
        for dx, h in ((-26, 46), (0, 64), (26, 46)):
            poly(p, [(cx + dx - 14, 126), (cx + dx, 126 - h), (cx + dx + 14, 126)], accent)
    # 머리
    p.setPen(pen()); p.setBrush(body)
    p.drawEllipse(QPointF(cx, 190), 118, 98)
    # 볼, 눈, 코, 입
    p.setPen(Qt.NoPen); p.setBrush(QColor(255, 150, 160, 200))
    p.drawEllipse(QPointF(cx - 78, 222), 22, 14)
    p.drawEllipse(QPointF(cx + 78, 222), 22, 14)
    for s in (-1, 1):
        ex = cx + s * 46
        p.setPen(pen(7)); p.setBrush(QColor(255, 255, 255))
        p.drawEllipse(QPointF(ex, 190), 24, 28)
        p.setPen(Qt.NoPen); p.setBrush(INK)
        p.drawEllipse(QPointF(ex + s * 2, 194), 15, 19)
        p.setBrush(QColor(255, 255, 255))
        p.drawEllipse(QPointF(ex - 4, 186), 6, 6)
    p.setPen(pen(6)); p.setBrush(Qt.NoBrush)
    p.drawPoint(QPointF(cx - 8, 224)); p.drawPoint(QPointF(cx + 8, 224))
    m = QPainterPath(QPointF(cx - 18, 238))
    m.quadTo(QPointF(cx, 258), QPointF(cx + 18, 238))
    p.drawPath(m)


def main():
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    img = QImage(CELL * 3, CELL + 50, QImage.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    specs = [
        ("A 민트 · 뿔 하나", QColor(150, 225, 190), QColor(255, 245, 205), QColor(255, 190, 90), 1, "bat", "leaf"),
        ("B 하늘색 · 뿔 둘", QColor(140, 195, 250), QColor(240, 248, 255), QColor(255, 140, 170), 2, "round", "star"),
        ("C 복숭아 · 잎 볏", QColor(255, 190, 150), QColor(255, 244, 220), QColor(120, 200, 140), 3, "bat", "leaf"),
    ]
    f = QFont("Malgun Gothic", 16)
    f.setBold(True)
    p.setFont(f)
    for i, (name, b, bl, ac, h, w, t) in enumerate(specs):
        p.save()
        p.translate(i * CELL, 0)
        dorong(p, b, bl, ac, h, w, t)
        p.setPen(INK)
        p.drawText(QRectF(0, CELL + 4, CELL, 40), Qt.AlignCenter, name)
        p.restore()
    p.end()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dorong-concepts.png")
    img.save(out)
    print("저장:", out)


if __name__ == "__main__":
    main()
