"""도롱이(민트 · 뿔 하나) 그림 시트 2x2 만들기 -> art/dorong-sheet.png

- 1024x1024 투명 배경, 칸 사이 선·글자 없음
- 네 칸 모두 몸/얼굴/위치/크기가 같고, 앞발과 눈만 다르다.
  왼쪽 위 : 두 앞발 번쩍
  오른쪽 위: 화면 기준 왼발은 누르고 오른발은 번쩍
  왼쪽 아래: 화면 기준 오른발은 누르고 왼발은 번쩍
  오른쪽 아래: 두 앞발 모으고 눈 감고 쉬기
"""
import os
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QGuiApplication, QImage, QPainter,
                           QPainterPath, QPainterPathStroker, QPen, QPolygonF)

CELL = 512
INK = QColor(40, 30, 50)
LW = 9
BODY = QColor(150, 225, 190)
BELLY = QColor(255, 245, 205)
ACCENT = QColor(255, 190, 90)
WHITE = QColor(255, 255, 255)
PINK = QColor(255, 150, 160)
CX = 210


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


def paw(p, x, y, rx, ry):
    p.setPen(pen())
    p.setBrush(BODY)
    p.drawEllipse(QPointF(x, y), rx, ry)
    p.setPen(QPen(INK, 5, Qt.SolidLine, Qt.RoundCap))
    for dx in (-rx * 0.35, rx * 0.35):
        p.drawLine(QPointF(x + dx, y - ry * 0.9), QPointF(x + dx, y - ry * 0.4))


def draw_cell(p, left, right, eyes_closed, tucked=False):
    """left/right: 화면 기준 왼쪽/오른쪽 앞발 'up' | 'press'."""
    # 꼬리 (끝에 잎)
    tail = QPainterPath(QPointF(285, 335))
    tail.cubicTo(QPointF(350, 350), QPointF(372, 320), QPointF(362, 290))
    thick(p, tail, 26, BODY)
    poly(p, [(362, 296), (372, 232), (410, 296)], ACCENT)

    # 날개
    for s in (-1, 1):
        x = CX + s * 92
        poly(p, [(x - s * 6, 238), (x + s * 78, 160), (x + s * 62, 226),
                 (x + s * 92, 240), (x + s * 40, 280), (x, 280)], ACCENT)

    # 번쩍 든 앞발 (날개 앞, 몸·머리 뒤)
    for s, state in ((-1, left), (1, right)):
        if state == "up" and not tucked:
            arm = QPainterPath(QPointF(CX + s * 70, 300))
            arm.cubicTo(QPointF(CX + s * 130, 300), QPointF(CX + s * 150, 250),
                        QPointF(CX + s * 148, 190))
            thick(p, arm, 30, BODY)
            paw(p, CX + s * 148, 168, 32, 34)

    # 몸 + 배
    p.setPen(pen())
    p.setBrush(BODY)
    p.drawEllipse(QPointF(CX, 305), 100, 92)
    p.setPen(Qt.NoPen)
    p.setBrush(BELLY)
    p.drawEllipse(QPointF(CX, 322), 62, 62)

    # 뒷발
    for s in (-1, 1):
        p.setPen(pen())
        p.setBrush(BODY)
        p.drawEllipse(QPointF(CX + s * 58, 388), 36, 20)

    # 뿔
    poly(p, [(CX - 22, 130), (CX, 38), (CX + 22, 130)], ACCENT)

    # 머리
    p.setPen(pen())
    p.setBrush(BODY)
    p.drawEllipse(QPointF(CX, 190), 118, 98)

    # 볼
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 150, 160, 200))
    p.drawEllipse(QPointF(CX - 78, 222), 22, 14)
    p.drawEllipse(QPointF(CX + 78, 222), 22, 14)

    # 눈
    for s in (-1, 1):
        ex = CX + s * 46
        if eyes_closed:
            p.setPen(pen(7))
            p.setBrush(Qt.NoBrush)
            eye = QPainterPath(QPointF(ex - 22, 190))
            eye.quadTo(QPointF(ex, 214), QPointF(ex + 22, 190))
            p.drawPath(eye)
        else:
            p.setPen(pen(7))
            p.setBrush(WHITE)
            p.drawEllipse(QPointF(ex, 190), 24, 28)
            p.setPen(Qt.NoPen)
            p.setBrush(INK)
            p.drawEllipse(QPointF(ex + s * 2, 194), 15, 19)
            p.setBrush(WHITE)
            p.drawEllipse(QPointF(ex - 4, 186), 6, 6)
    # 콧구멍, 입
    p.setPen(pen(6))
    p.setBrush(Qt.NoBrush)
    p.drawPoint(QPointF(CX - 8, 224))
    p.drawPoint(QPointF(CX + 8, 224))
    m = QPainterPath(QPointF(CX - 18, 238))
    m.quadTo(QPointF(CX, 258), QPointF(CX + 18, 238))
    p.drawPath(m)

    # 앞쪽 앞발
    if tucked:
        paw(p, CX - 36, 404, 36, 24)
        paw(p, CX + 36, 404, 36, 24)
        return
    for s, state in ((-1, left), (1, right)):
        if state == "press":
            x = CX + s * 84
            paw(p, x, 412, 42, 24)
            p.setPen(QPen(INK, 5, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(QPointF(x + s * 52, 414), QPointF(x + s * 74, 418))
            p.drawLine(QPointF(x + s * 48, 428), QPointF(x + s * 66, 438))


def main():
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    img = QImage(CELL * 2, CELL * 2, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    cells = [
        (0, 0, "up", "up", False, False),
        (1, 0, "press", "up", False, False),
        (0, 1, "up", "press", False, False),
        (1, 1, None, None, True, True),
    ]
    scale = 1.1
    for cx_, cy_, l, r, closed, tucked in cells:
        p.save()
        p.translate(cx_ * CELL, cy_ * CELL)
        p.setClipRect(0, 0, CELL, CELL)
        p.translate(CELL / 2 - CX * scale, 18)
        p.scale(scale, scale)
        draw_cell(p, l, r, closed, tucked)
        p.restore()
    p.end()
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "art"), exist_ok=True)
    out = os.path.join(here, "art", "dorong-sheet.png")
    img.save(out)
    print("저장:", out, img.width(), "x", img.height())


if __name__ == "__main__":
    main()
