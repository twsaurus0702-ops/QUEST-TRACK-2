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
    sx, sy = CX + s * 44, 266
    if state == "fold":     # 가슴 앞으로 모음
        end = QPointF(CX + s * 6, 296)
        mid = QPointF(CX + s * 40, 302)
    elif state == "up":     # 위로 번쩍
        end = QPointF(CX + s * 98, 244)
        mid = QPointF(CX + s * 92, 276)
    else:                   # 아래로 톡
        end = QPointF(CX + s * 58, 332)
        mid = QPointF(CX + s * 64, 300)
    path = QPainterPath(QPointF(sx, sy))
    path.quadTo(mid, end)
    return path, end


def head_path():
    """볼이 볼록하고 위가 살짝 울퉁불퉁한 말랑한 머리."""
    h = QPainterPath(QPointF(CX - 112, 150))
    h.cubicTo(QPointF(CX - 120, 108), QPointF(CX - 70, 100), QPointF(CX - 30, 106))
    h.quadTo(QPointF(CX, 98), QPointF(CX + 30, 106))
    h.cubicTo(QPointF(CX + 70, 100), QPointF(CX + 120, 108), QPointF(CX + 112, 150))
    h.cubicTo(QPointF(CX + 132, 190), QPointF(CX + 102, 228), QPointF(CX + 50, 234))
    h.quadTo(QPointF(CX, 242), QPointF(CX - 50, 234))
    h.cubicTo(QPointF(CX - 102, 228), QPointF(CX - 132, 190), QPointF(CX - 112, 150))
    h.closeSubpath()
    return h


def draw_cell(p, left, right, eyes_closed, smile=False):
    # 꼬리 (오른쪽 아래, 끝에 뾰족)
    tail = QPainterPath(QPointF(CX + 50, 322))
    tail.cubicTo(QPointF(CX + 100, 338), QPointF(CX + 124, 326), QPointF(CX + 126, 306))
    thick(p, tail, 18, BODY)
    p.setPen(pen()); p.setBrush(BODY)
    p.drawPolygon(QPolygonF([QPointF(CX + 118, 318), QPointF(CX + 146, 292), QPointF(CX + 140, 330)]))

    # 작은 흰 날개 (몸 양옆)
    for s in (-1, 1):
        x = CX + s * 56
        p.setPen(pen()); p.setBrush(WHITE)
        p.drawPolygon(QPolygonF([QPointF(x, 262), QPointF(x + s * 46, 238),
                                 QPointF(x + s * 36, 268), QPointF(x + s * 50, 288),
                                 QPointF(x + s * 14, 290)]))

    # 몸(작고 통통), 발
    p.setPen(pen()); p.setBrush(BODY)
    p.drawEllipse(QPointF(CX, 292), 62, 58)
    for s in (-1, 1):
        p.drawEllipse(QPointF(CX + s * 30, 342), 26, 14)

    # 작은 귀(뿔) 두 개: 바깥으로 살짝 기울고 머리와 같은 색
    for s in (-1, 1):
        x = CX + s * 62
        p.setPen(pen()); p.setBrush(BODY)
        p.drawPolygon(QPolygonF([QPointF(x - s * 16, 112), QPointF(x + s * 10, 80), QPointF(x + s * 22, 116)]))

    # 머리
    p.setPen(pen()); p.setBrush(BODY)
    p.drawPath(head_path())
    # 연한 빗금 (손으로 칠한 느낌)
    p.setPen(QPen(HILITE, 4, Qt.SolidLine, Qt.RoundCap))
    for hx, hy in ((-70, 130), (-50, 126), (36, 126), (58, 134), (-92, 170), (92, 170)):
        p.drawLine(QPointF(CX + hx, hy), QPointF(CX + hx + 12, hy + 16))

    # 볼
    p.setPen(Qt.NoPen); p.setBrush(CHEEK)
    if smile:   # 볼에 분홍 빗금
        p.setPen(QPen(CHEEK, 6, Qt.SolidLine, Qt.RoundCap))
        for s_ in (-1, 1):
            bx = CX + s_ * 84
            for k in (-1, 0, 1):
                p.drawLine(QPointF(bx + k * 11 - 5, 204), QPointF(bx + k * 11 + 5, 192))
        p.setPen(Qt.NoPen)
    else:
        p.drawEllipse(QPointF(CX - 82, 198), 19, 12)
        p.drawEllipse(QPointF(CX + 82, 198), 19, 12)
    # 눈
    for s in (-1, 1):
        ex = CX + s * 50
        if eyes_closed:
            p.setPen(pen(4)); p.setBrush(Qt.NoBrush)
            eye = QPainterPath(QPointF(ex - 9, 176))
            eye.quadTo(QPointF(ex, 188), QPointF(ex + 9, 176))
            p.drawPath(eye)
        else:
            p.setPen(Qt.NoPen); p.setBrush(INK)
            p.drawEllipse(QPointF(ex, 178), 7, 8)
    # 입
    if smile:   # 입 크게 벌리고 웃기 (분홍 혀)
        p.setPen(pen(4)); p.setBrush(QColor(235, 100, 110))
        mouth = QPainterPath(QPointF(CX - 18, 184))
        mouth.quadTo(QPointF(CX, 190), QPointF(CX + 18, 184))
        mouth.quadTo(QPointF(CX + 13, 214), QPointF(CX, 214))
        mouth.quadTo(QPointF(CX - 13, 214), QPointF(CX - 18, 184))
        p.drawPath(mouth)
        p.setPen(Qt.NoPen); p.setBrush(QColor(255, 170, 175))
        p.drawEllipse(QPointF(CX, 207), 8, 5)
    else:
        p.setPen(pen(3)); p.setBrush(Qt.NoBrush)
        m = QPainterPath(QPointF(CX - 12, 188))
        m.quadTo(QPointF(CX - 6, 200), QPointF(CX, 190))
        m.quadTo(QPointF(CX + 6, 200), QPointF(CX + 12, 188))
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
