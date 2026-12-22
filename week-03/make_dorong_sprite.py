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
INK = QColor(75, 80, 65)
LW = 4
BODY = QColor(172, 230, 120)
BELLY = QColor(255, 247, 214)
HILITE = QColor(196, 242, 150)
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
    sx, sy = CX + s * 44, 276
    if state == "fold":     # 가슴 앞으로 모음
        end = QPointF(CX + s * 6, 304)
        mid = QPointF(CX + s * 40, 310)
    elif state == "up":     # 위로 번쩍
        end = QPointF(CX + s * 102, 254)
        mid = QPointF(CX + s * 96, 288)
    else:                   # 아래로 톡
        end = QPointF(CX + s * 58, 338)
        mid = QPointF(CX + s * 66, 308)
    path = QPainterPath(QPointF(sx, sy))
    path.quadTo(mid, end)
    return path, end


def head_path():
    """넓고 통통한 매끈한 머리(이마 거의 없음)."""
    h = QPainterPath(QPointF(CX - 112, 196))
    h.cubicTo(QPointF(CX - 112, 148), QPointF(CX - 60, 128), QPointF(CX, 128))
    h.cubicTo(QPointF(CX + 60, 128), QPointF(CX + 112, 142), QPointF(CX + 112, 196))
    h.cubicTo(QPointF(CX + 112, 240), QPointF(CX + 70, 258), QPointF(CX, 258))
    h.cubicTo(QPointF(CX - 70, 258), QPointF(CX - 112, 240), QPointF(CX - 112, 196))
    h.closeSubpath()
    return h


def draw_cell(p, left, right, eyes_closed, smile=False):
    # 꼬리 (오른쪽 아래, 끝에 뾰족)
    tail = QPainterPath(QPointF(CX + 52, 330))
    tail.cubicTo(QPointF(CX + 100, 346), QPointF(CX + 126, 334), QPointF(CX + 128, 312))
    thick(p, tail, 18, BODY)
    p.setPen(pen()); p.setBrush(BODY)
    p.drawEllipse(QPointF(CX + 134, 312), 13, 13)

    # 작은 흰 날개 (둥글게)
    for s in (-1, 1):
        x = CX + s * 56
        w = QPainterPath(QPointF(x, 276))
        w.cubicTo(QPointF(x + s * 18, 246), QPointF(x + s * 46, 238), QPointF(x + s * 56, 244))
        w.cubicTo(QPointF(x + s * 52, 258), QPointF(x + s * 60, 270), QPointF(x + s * 50, 284))
        w.cubicTo(QPointF(x + s * 40, 278), QPointF(x + s * 30, 288), QPointF(x + s * 12, 292))
        w.closeSubpath()
        p.setPen(pen()); p.setBrush(WHITE)
        p.drawPath(w)

    # 몸(작고 통통), 발
    p.setPen(pen()); p.setBrush(BODY)
    p.drawEllipse(QPointF(CX, 300), 62, 54)
    p.setPen(Qt.NoPen); p.setBrush(BELLY)
    p.drawEllipse(QPointF(CX, 306), 32, 30)
    p.setPen(pen()); p.setBrush(BODY)
    for s in (-1, 1):
        p.drawEllipse(QPointF(CX + s * 30, 346), 26, 14)

    # 작은 둥근 귀(뿔)
    for s in (-1, 1):
        x = CX + s * 64
        p.setPen(pen()); p.setBrush(BODY)
        ear = QPainterPath(QPointF(x - s * 18, 152))
        ear.quadTo(QPointF(x - s * 8, 126), QPointF(x + s * 14, 126))
        ear.quadTo(QPointF(x + s * 24, 138), QPointF(x + s * 22, 156))
        ear.closeSubpath()
        p.drawPath(ear)

    # 머리
    p.setPen(pen()); p.setBrush(BODY)
    p.drawPath(head_path())

    # 볼
    p.setPen(Qt.NoPen); p.setBrush(CHEEK)
    if smile:   # 볼에 분홍 빗금
        p.setPen(QPen(CHEEK, 6, Qt.SolidLine, Qt.RoundCap))
        for s_ in (-1, 1):
            bx = CX + s_ * 66
            for k in (-1, 0, 1):
                p.drawLine(QPointF(bx + k * 9 - 4, 226), QPointF(bx + k * 9 + 4, 214))
        p.setPen(Qt.NoPen)
    else:
        p.drawEllipse(QPointF(CX - 66, 226), 19, 13)
        p.drawEllipse(QPointF(CX + 66, 226), 19, 13)
    # 눈
    for s in (-1, 1):
        ex = CX + s * 40
        if eyes_closed:
            p.setPen(pen(4)); p.setBrush(Qt.NoBrush)
            eye = QPainterPath(QPointF(ex - 9, 204))
            eye.quadTo(QPointF(ex, 216), QPointF(ex + 9, 204))
            p.drawPath(eye)
        else:
            p.setPen(Qt.NoPen); p.setBrush(INK)
            p.drawEllipse(QPointF(ex, 208), 10, 12)
            p.setBrush(WHITE)
            p.drawEllipse(QPointF(ex - 3, 203), 3.6, 3.6)
            p.drawEllipse(QPointF(ex + 3.5, 213), 1.9, 1.9)
    # 입
    if smile:   # 입 크게 벌리고 웃기 (분홍 혀)
        p.setPen(pen(4)); p.setBrush(QColor(235, 100, 110))
        mouth = QPainterPath(QPointF(CX - 15, 214))
        mouth.quadTo(QPointF(CX, 219), QPointF(CX + 15, 214))
        mouth.cubicTo(QPointF(CX + 16, 242), QPointF(CX - 16, 242), QPointF(CX - 15, 214))
        p.drawPath(mouth)
        p.setPen(Qt.NoPen); p.setBrush(QColor(255, 170, 175))
        p.drawEllipse(QPointF(CX, 233), 8, 5.5)
    else:
        p.setPen(pen(3)); p.setBrush(Qt.NoBrush)
        m = QPainterPath(QPointF(CX - 13, 218))
        m.quadTo(QPointF(CX - 6, 232), QPointF(CX, 220))
        m.quadTo(QPointF(CX + 6, 232), QPointF(CX + 13, 218))
        p.drawPath(m)

    # 팔 (머리 아래, 몸 앞)
    for s, state in ((-1, left), (1, right)):
        path, end = arm_path(state, s)
        thick(p, path, 18, BODY)
        if state == "down":      # 톡! 부딪히는 선
            p.setPen(QPen(INK, 3, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(QPointF(end.x() + s * 20, end.y() + 4), QPointF(end.x() + s * 34, end.y() + 8))
            p.drawLine(QPointF(end.x() + s * 16, end.y() + 14), QPointF(end.x() + s * 28, end.y() + 22))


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
    scale = 1.5
    for cx_, cy_, l, r, closed, smile in cells:
        p.save()
        p.translate(cx_ * CELL, cy_ * CELL)
        p.setClipRect(0, 0, CELL, CELL)
        p.translate(CELL / 2 - (CX + 14) * scale, 60 - 112 * scale)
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
