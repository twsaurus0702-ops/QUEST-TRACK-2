"""도롱이(연두색 아기 용) 그림 시트 만들기 -> art/dorong-sheet.png

- 2048x1024 투명 배경(가로 4칸 x 세로 2칸), 칸 사이 선·글자 없음
- 모든 칸에서 머리/몸/날개/꼬리 위치가 같고, 팔과 눈, 입만 다르다.
  윗줄(보통 얼굴): 0 팔 모음 / 1 왼팔 톡, 오른팔 올림 / 2 오른팔 톡, 왼팔 올림 / 3 눈 감고 쉬기
  아랫줄(웃는 얼굴): 0 팔 모음 / 1 왼팔 톡 / 2 오른팔 톡 / 3 비어 있음
"""
import os
import sys

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import (QColor, QGuiApplication, QImage, QPainter,
                           QPainterPath, QPainterPathStroker, QPen, QPolygonF)

CELL = 512
INK = QColor(28, 26, 26)
LW = 5
BODY = QColor(186, 240, 144)
HILITE = QColor(210, 250, 175)
WHITE = QColor(255, 255, 255)
CHEEK = QColor(255, 105, 105)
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
    """s=-1 화면 왼쪽 팔, s=+1 오른쪽 팔."""
    sx, sy = CX + s * 40, 282
    if state == "fold":
        end, mid = QPointF(CX + s * 4, 308), QPointF(CX + s * 36, 316)
    elif state == "up":
        end, mid = QPointF(CX + s * 96, 270), QPointF(CX + s * 88, 300)
    else:
        end, mid = QPointF(CX + s * 52, 350), QPointF(CX + s * 58, 318)
    path = QPainterPath(QPointF(sx, sy))
    path.quadTo(mid, end)
    return path, end


def head_path():
    """윗면이 납작한 네모난 덩어리 머리. 양옆이 살짝 출렁인다."""
    h = QPainterPath(QPointF(CX - 112, 178))
    h.cubicTo(QPointF(CX - 126, 150), QPointF(CX - 96, 144), QPointF(CX - 60, 141))
    h.cubicTo(QPointF(CX - 30, 135), QPointF(CX + 30, 135), QPointF(CX + 60, 141))
    h.cubicTo(QPointF(CX + 96, 144), QPointF(CX + 126, 150), QPointF(CX + 112, 178))
    h.cubicTo(QPointF(CX + 108, 198), QPointF(CX + 126, 216), QPointF(CX + 112, 238))
    h.cubicTo(QPointF(CX + 104, 258), QPointF(CX + 70, 264), QPointF(CX + 40, 264))
    h.cubicTo(QPointF(CX + 20, 266), QPointF(CX - 20, 266), QPointF(CX - 40, 264))
    h.cubicTo(QPointF(CX - 70, 264), QPointF(CX - 104, 258), QPointF(CX - 112, 238))
    h.cubicTo(QPointF(CX - 126, 216), QPointF(CX - 108, 198), QPointF(CX - 112, 178))
    h.closeSubpath()
    return h


def zigzag(p, cx, cy):
    """볼의 빨간 'w' 낙서."""
    p.setPen(QPen(CHEEK, 7, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    pts = [(-15, -4), (-8, 6), (0, -3), (8, 6), (15, -4)]
    for a, b in zip(pts, pts[1:]):
        p.drawLine(QPointF(cx + a[0], cy + a[1]), QPointF(cx + b[0], cy + b[1]))


def draw_cell(p, left, right, eyes_closed, smile=False):
    # 꼬리 (오른쪽 아래, 뾰족한 삼각형)
    p.setPen(pen()); p.setBrush(BODY)
    p.drawPolygon(QPolygonF([QPointF(CX + 54, 336), QPointF(CX + 114, 318),
                             QPointF(CX + 100, 372), QPointF(CX + 56, 374)]))

    # 작은 흰 날개 (몸 위쪽 양옆, 박쥐처럼 물결 끝)
    for s in (-1, 1):
        x = CX + s * 56
        pts = [(x, 272), (x + s * 52, 246), (x + s * 52, 272), (x + s * 38, 278),
               (x + s * 40, 298), (x + s * 20, 286), (x, 292)]
        p.setPen(pen()); p.setBrush(WHITE)
        p.drawPolygon(QPolygonF([QPointF(*q) for q in pts]))

    # 발 두 개, 길쭉한 몸
    p.setPen(pen()); p.setBrush(BODY)
    body = QPainterPath()
    body.addRoundedRect(CX - 62, 236, 124, 136, 56, 56)
    p.drawPath(body)
    for s in (-1, 1):
        p.drawEllipse(QPointF(CX + s * 30, 374), 25, 14)

    # 귀: 머리 위 작은 돌기
    for s in (-1, 1):
        x = CX + s * 62
        p.setPen(pen()); p.setBrush(QColor(236, 252, 224))
        p.drawPolygon(QPolygonF([QPointF(x - 15, 146), QPointF(x - s * 2, 116), QPointF(x + 15, 144)]))

    # 머리
    p.setPen(pen()); p.setBrush(BODY)
    p.drawPath(head_path())
    # 크레용 같은 연한 빗금
    p.setPen(QPen(HILITE, 4, Qt.SolidLine, Qt.RoundCap))
    for hx, hy in ((-86, 170), (-52, 160), (-12, 156), (40, 160), (76, 172), (-70, 236), (60, 240)):
        p.drawLine(QPointF(CX + hx, hy), QPointF(CX + hx + 14, hy - 22))
    for hx, hy in ((-40, 320), (-14, 300), (24, 334), (30, 296)):
        p.drawLine(QPointF(CX + hx, hy), QPointF(CX + hx + 10, hy - 20))

    # 볼 (빨간 w)
    zigzag(p, CX - 78, 218)
    zigzag(p, CX + 78, 218)
    # 눈 (까만 점)
    for s in (-1, 1):
        ex = CX + s * 44
        if eyes_closed:
            p.setPen(pen(5)); p.setBrush(Qt.NoBrush)
            eye = QPainterPath(QPointF(ex - 9, 200))
            eye.quadTo(QPointF(ex, 212), QPointF(ex + 9, 200))
            p.drawPath(eye)
        else:
            p.setPen(Qt.NoPen); p.setBrush(INK)
            p.drawEllipse(QPointF(ex, 202), 8.5, 9)
    # 입
    if smile:
        p.setPen(pen(5)); p.setBrush(QColor(255, 150, 158))
        mouth = QPainterPath(QPointF(CX - 14, 204))
        mouth.quadTo(QPointF(CX, 199), QPointF(CX + 14, 204))
        mouth.cubicTo(QPointF(CX + 13, 222), QPointF(CX + 7, 230), QPointF(CX, 230))
        mouth.cubicTo(QPointF(CX - 7, 230), QPointF(CX - 13, 222), QPointF(CX - 14, 204))
        p.drawPath(mouth)
    else:
        p.setPen(pen(4)); p.setBrush(Qt.NoBrush)
        m = QPainterPath(QPointF(CX - 15, 204))
        m.quadTo(QPointF(CX - 8, 214), QPointF(CX, 206))
        m.quadTo(QPointF(CX + 8, 214), QPointF(CX + 15, 204))
        p.drawPath(m)

    # 팔
    for s, state in ((-1, left), (1, right)):
        path, end = arm_path(state, s)
        thick(p, path, 16, BODY)
        if state == "down":
            p.setPen(QPen(INK, 4, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(QPointF(end.x() + s * 20, end.y() + 2), QPointF(end.x() + s * 36, end.y() + 6))
            p.drawLine(QPointF(end.x() + s * 16, end.y() + 14), QPointF(end.x() + s * 30, end.y() + 22))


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
        p.translate(CELL / 2 - (CX - 4) * scale, 50 - 116 * scale)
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
