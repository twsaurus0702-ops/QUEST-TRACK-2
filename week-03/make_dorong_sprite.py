"""도롱이(연두색 아기 용) 그림 시트 2x2 만들기 -> art/dorong-sheet.png

- 2048x1024 투명 배경(가로 4칸 x 세로 2칸), 칸 사이 선·글자 없음
- 네 칸 모두 머리/몸/날개/꼬리 위치가 같고, 팔과 눈만 다르다.
  윗줄(보통 얼굴): 0 팔 모음 / 1 왼팔 톡, 오른팔 올림 / 2 오른팔 톡, 왼팔 올림 / 3 눈 감고 쉬기
  아랫줄(웃는 얼굴, 입 벌리고 웃음): 0 팔 모음 / 1 왼팔 톡 / 2 오른팔 톡 / 3 비어 있음
"""
import os
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QGuiApplication, QImage, QPainter,
                           QPainterPath, QPainterPathStroker, QPen, QPolygonF)

CELL = 512
INK = QColor(70, 75, 60)
LW = 5
BODY = QColor(178, 232, 120)
WHITE = QColor(255, 255, 255)
CHEEK = QColor(255, 140, 150)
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


def arm_path(state, s):
    """s=-1 화면 왼쪽 팔, s=+1 오른쪽 팔. 어깨에서 손끝까지."""
    sx, sy = CX + s * 50, 268
    if state == "fold":     # 가슴 앞으로 모음
        end = QPointF(CX + s * 8, 300)
        mid = QPointF(CX + s * 44, 306)
    elif state == "up":     # 위로 번쩍
        end = QPointF(CX + s * 96, 214)
        mid = QPointF(CX + s * 90, 262)
    else:                   # 아래로 톡
        end = QPointF(CX + s * 64, 352)
        mid = QPointF(CX + s * 70, 312)
    path = QPainterPath(QPointF(sx, sy))
    path.quadTo(mid, end)
    return path, end


def draw_cell(p, left, right, eyes_closed, smile=False):
    # 꼬리 (오른쪽 아래, 끝에 뾰족)
    tail = QPainterPath(QPointF(262, 338))
    tail.cubicTo(QPointF(310, 352), QPointF(332, 340), QPointF(338, 318))
    thick(p, tail, 22, BODY)
    p.setPen(pen()); p.setBrush(BODY)
    p.drawPolygon(QPolygonF([QPointF(330, 330), QPointF(358, 300), QPointF(352, 342)]))

    # 작은 흰 날개 (몸 양옆)
    for s in (-1, 1):
        x = CX + s * 62
        p.setPen(pen()); p.setBrush(WHITE)
        p.drawPolygon(QPolygonF([QPointF(x, 262), QPointF(x + s * 52, 236),
                                 QPointF(x + s * 40, 268), QPointF(x + s * 56, 290),
                                 QPointF(x + s * 16, 292)]))

    # 몸, 발
    p.setPen(pen()); p.setBrush(BODY)
    p.drawEllipse(QPointF(CX, 296), 66, 70)
    for s in (-1, 1):
        p.drawEllipse(QPointF(CX + s * 32, 366), 30, 17)

    # 뿔 두 개 (작고 짙은 색)
    for s in (-1, 1):
        x = CX + s * 40
        p.setPen(pen(4)); p.setBrush(INK)
        p.drawPolygon(QPolygonF([QPointF(x - 14, 104), QPointF(x + s * 8, 70), QPointF(x + 14, 104)]))

    # 머리 (넓적하고 둥근 네모)
    head = QPainterPath()
    head.addRoundedRect(QRectF(CX - 124, 96, 248, 150), 62, 58)
    p.setPen(pen()); p.setBrush(BODY)
    p.drawPath(head)

    # 볼, 눈, 입
    p.setPen(Qt.NoPen); p.setBrush(CHEEK)
    if smile:   # 볼에 분홍 빗금
        p.setPen(QPen(CHEEK, 6, Qt.SolidLine, Qt.RoundCap))
        for s_ in (-1, 1):
            bx = CX + s_ * 84
            for k in (-1, 0, 1):
                p.drawLine(QPointF(bx + k * 11 - 5, 196), QPointF(bx + k * 11 + 5, 184))
        p.setPen(Qt.NoPen)
    else:
        p.drawEllipse(QPointF(CX - 84, 190), 17, 11)
        p.drawEllipse(QPointF(CX + 84, 190), 17, 11)
    for s in (-1, 1):
        ex = CX + s * 44
        if eyes_closed:
            p.setPen(pen(5)); p.setBrush(Qt.NoBrush)
            eye = QPainterPath(QPointF(ex - 10, 170))
            eye.quadTo(QPointF(ex, 182), QPointF(ex + 10, 170))
            p.drawPath(eye)
        else:
            p.setPen(Qt.NoPen); p.setBrush(INK)
            p.drawEllipse(QPointF(ex, 172), 7, 8)
    if smile:   # 입 크게 벌리고 웃기 (분홍 혀)
        p.setPen(pen(4)); p.setBrush(QColor(210, 90, 100))
        mouth = QPainterPath(QPointF(CX - 17, 180))
        mouth.quadTo(QPointF(CX, 184), QPointF(CX + 17, 180))
        mouth.quadTo(QPointF(CX + 12, 208), QPointF(CX, 208))
        mouth.quadTo(QPointF(CX - 12, 208), QPointF(CX - 17, 180))
        p.drawPath(mouth)
        p.setPen(Qt.NoPen); p.setBrush(QColor(255, 160, 170))
        p.drawEllipse(QPointF(CX, 202), 8, 5)
    else:
        p.setPen(pen(4)); p.setBrush(Qt.NoBrush)
        m = QPainterPath(QPointF(CX - 14, 184))
        m.quadTo(QPointF(CX - 7, 198), QPointF(CX, 186))
        m.quadTo(QPointF(CX + 7, 198), QPointF(CX + 14, 184))
        p.drawPath(m)

    # 팔 (머리 아래, 몸 앞)
    for s, state in ((-1, left), (1, right)):
        path, end = arm_path(state, s)
        thick(p, path, 22, BODY)
        if state == "down":      # 톡! 부딪히는 선
            p.setPen(QPen(INK, 4, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(QPointF(end.x() + s * 22, end.y() + 4), QPointF(end.x() + s * 38, end.y() + 8))
            p.drawLine(QPointF(end.x() + s * 18, end.y() + 16), QPointF(end.x() + s * 32, end.y() + 26))


def main():
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    img = QImage(CELL * 4, CELL * 2, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    cells = [
        (0, 0, "fold", "fold", False, False),
        (1, 0, "down", "up", False, False),
        (2, 0, "up", "down", False, False),
        (3, 0, "fold", "fold", True, False),
        (0, 1, "fold", "fold", False, True),
        (1, 1, "down", "up", False, True),
        (2, 1, "up", "down", False, True),
    ]
    scale = 1.15
    for cx_, cy_, l, r, closed, smile in cells:
        p.save()
        p.translate(cx_ * CELL, cy_ * CELL)
        p.setClipRect(0, 0, CELL, CELL)
        p.translate(CELL / 2 - CX * scale, 24)
        p.scale(scale, scale)
        draw_cell(p, l, r, closed, smile)
        p.restore()
    p.end()
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "art"), exist_ok=True)
    out = os.path.join(here, "art", "dorong-sheet.png")
    img.save(out)
    print("저장:", out, img.width(), "x", img.height())


if __name__ == "__main__":
    main()
