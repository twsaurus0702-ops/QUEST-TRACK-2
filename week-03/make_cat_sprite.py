"""하얀 병맛 고양이 스프라이트 시트(2x2) 만들기 -> cat-sprite.png

- 1024x1024 투명 배경, 칸 사이 선·글자 없음
- 네 칸 모두 몸/얼굴/위치/크기가 같고, 앞발과 눈만 다르다.
  왼쪽 위 : 두 앞발 번쩍 (만세)
  오른쪽 위: 화면 기준 왼발은 누르고 오른발은 번쩍
  왼쪽 아래: 화면 기준 오른발은 누르고 왼발은 번쩍
  오른쪽 아래: 두 앞발을 모아 앞에 놓고 눈 감고 졸기
"""
import os
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor, QGuiApplication, QImage, QPainter, QPainterPath,
    QPainterPathStroker, QPen, QPolygonF,
)

CELL = 512
INK = QColor(38, 28, 40)          # 두꺼운 외곽선 색
LW = 11                           # 외곽선 굵기
WHITE = QColor(255, 255, 255)
SHADE = QColor(228, 232, 242)     # 하얀 털의 단순한 그늘
PINK = QColor(255, 150, 170)


def pen(w=LW):
    return QPen(INK, w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)


def thick_line(p, path, width, fill=WHITE):
    """굵은 선(팔, 꼬리)을 윤곽선이 있는 도형으로 그린다."""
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


def paw(p, x, y, rx, ry, toes=True):
    p.setPen(pen())
    p.setBrush(WHITE)
    p.drawEllipse(QPointF(x, y), rx, ry)
    p.setPen(QPen(INK, 7, Qt.SolidLine, Qt.RoundCap))
    if toes:
        for dx in (-rx * 0.32, rx * 0.32):
            p.drawLine(QPointF(x + dx, y - ry * 0.95), QPointF(x + dx, y - ry * 0.45))
    p.setPen(Qt.NoPen)
    p.setBrush(PINK)
    p.drawEllipse(QPointF(x, y + ry * 0.22), rx * 0.34, ry * 0.30)


def draw_cell(p, left, right, eyes_closed, tucked=False):
    """left/right: 화면 기준 왼쪽/오른쪽 앞발 상태 'up' | 'press'."""
    cx = 256

    # ---- 꼬리 (오른쪽 뒤, 삐뚤게 꼬불) ----
    tail = QPainterPath(QPointF(340, 440))
    tail.cubicTo(QPointF(450, 450), QPointF(470, 360), QPointF(430, 330))
    tail.cubicTo(QPointF(405, 310), QPointF(445, 285), QPointF(462, 300))
    thick_line(p, tail, 34)

    # ---- 번쩍 든 앞발 (몸·머리 뒤에서 위로) ----
    for side, state in ((-1, left), (1, right)):
        if state != "up":
            continue
        arm = QPainterPath(QPointF(cx + side * 70, 372))
        arm.cubicTo(QPointF(cx + side * 150, 372), QPointF(cx + side * 200, 300),
                    QPointF(cx + side * 190, 190))
        thick_line(p, arm, 52)
        paw(p, cx + side * 190, 160, 50, 56)

    # ---- 몸 ----
    p.setPen(pen())
    p.setBrush(WHITE)
    body = QPainterPath()
    body.addEllipse(QPointF(cx, 385), 118, 102)
    p.drawPath(body)
    p.setPen(Qt.NoPen)
    p.setBrush(SHADE)                       # 머리 밑 그늘(납작한 만화식)
    p.drawChord(QRectF(cx - 100, 300, 200, 80), 180 * 16, 180 * 16)
    p.setPen(pen(8))                        # 배 위 이상한 얼룩 한 줄
    p.drawLine(QPointF(cx - 24, 372), QPointF(cx - 6, 392))

    # ---- 귀 (왼쪽은 쫑긋, 오른쪽은 병맛으로 꺾임) ----
    p.setPen(pen())
    p.setBrush(WHITE)
    p.drawPolygon(QPolygonF([QPointF(140, 170), QPointF(150, 42), QPointF(236, 112)]))
    p.drawPolygon(QPolygonF([QPointF(372, 170), QPointF(430, 96), QPointF(300, 108)]))
    p.setPen(Qt.NoPen)
    p.setBrush(PINK)
    p.drawPolygon(QPolygonF([QPointF(162, 142), QPointF(166, 84), QPointF(208, 118)]))
    p.drawPolygon(QPolygonF([QPointF(358, 140), QPointF(396, 108), QPointF(318, 116)]))

    # ---- 머리 (커다란 두부 모양) ----
    p.setPen(pen())
    p.setBrush(WHITE)
    head = QPainterPath()
    head.addRoundedRect(QRectF(106, 106, 300, 214), 96, 86)
    p.drawPath(head)
    # 머리 위 삐죽 머리카락 세 가닥
    p.setPen(QPen(INK, 9, Qt.SolidLine, Qt.RoundCap))
    for dx, lean in ((-14, -10), (0, 0), (14, 12)):
        p.drawLine(QPointF(cx + dx, 108), QPointF(cx + dx + lean, 76))

    # ---- 얼굴 ----
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 176, 190, 190))               # 볼터치
    p.drawEllipse(QPointF(150, 262), 28, 17)
    p.drawEllipse(QPointF(362, 262), 28, 17)

    if eyes_closed:
        # 졸린 눈: 축 처진 반달 + 한쪽은 삐뚤게
        p.setPen(pen(10))
        p.setBrush(Qt.NoBrush)
        for ex, ey, w in ((198, 204, 38), (314, 210, 28)):
            eye = QPainterPath(QPointF(ex - w, ey - 4))
            eye.quadTo(QPointF(ex, ey + 22), QPointF(ex + w, ey - 4))
            p.drawPath(eye)
    else:
        # 왼쪽 눈은 크고 멍하게 위를 봄 / 오른쪽 눈은 작고 반쯤 감고 아래를 봄
        p.setPen(pen(9))
        p.setBrush(WHITE)
        p.drawEllipse(QPointF(198, 204), 38, 38)
        p.setPen(Qt.NoPen)
        p.setBrush(INK)
        p.drawEllipse(QPointF(210, 188), 8, 13)
        p.setPen(pen(9))
        p.setBrush(WHITE)
        p.drawEllipse(QPointF(314, 212), 25, 25)
        p.setPen(Qt.NoPen)
        p.setBrush(INK)
        p.drawEllipse(QPointF(306, 222), 6, 9)
        p.setBrush(WHITE)                                 # 반쯤 감긴 눈꺼풀
        lid = QPainterPath()
        lid.addRect(QRectF(286, 184, 56, 28))
        clip = QPainterPath()
        clip.addEllipse(QPointF(314, 212), 25, 25)
        p.setBrush(QColor(255, 255, 255))
        p.setPen(Qt.NoPen)
        p.drawPath(lid.intersected(clip))
        p.setPen(pen(8))
        p.drawLine(QPointF(288, 212), QPointF(340, 212))
    # 짝짝이 눈썹
    p.setPen(pen(8))
    p.drawLine(QPointF(160, 150), QPointF(228, 140))
    p.drawLine(QPointF(292, 166), QPointF(346, 176))

    # 코, 입, 혀 (네 칸 똑같음)
    p.setPen(pen(7))
    p.setBrush(PINK)
    p.drawPolygon(QPolygonF([QPointF(240, 252), QPointF(272, 252), QPointF(256, 272)]))
    p.setBrush(Qt.NoBrush)
    p.drawLine(QPointF(256, 272), QPointF(256, 286))
    mouth = QPainterPath(QPointF(222, 292))
    mouth.quadTo(QPointF(240, 312), QPointF(256, 286))
    mouth.quadTo(QPointF(272, 312), QPointF(292, 292))
    p.drawPath(mouth)
    p.setBrush(PINK)                                       # 혀 쏙
    tongue = QPainterPath(QPointF(262, 300))
    tongue.quadTo(QPointF(262, 332), QPointF(282, 328))
    tongue.quadTo(QPointF(298, 322), QPointF(288, 298))
    p.drawPath(tongue)
    # 수염
    p.setPen(QPen(INK, 6, Qt.SolidLine, Qt.RoundCap))
    for side in (-1, 1):
        p.drawLine(QPointF(cx + side * 70, 268), QPointF(cx + side * 168, 252))
        p.drawLine(QPointF(cx + side * 70, 282), QPointF(cx + side * 172, 290))

    # ---- 앞쪽 앞발 (눌렀을 때 / 모았을 때) ----
    if tucked:                              # 두 앞발을 모아 앞에 가지런히
        paw(p, cx - 40, 446, 50, 38)
        paw(p, cx + 40, 446, 50, 38)
        return
    for side, state in ((-1, left), (1, right)):
        x = cx + side * 88
        if state == "press":                # 납작하게 꾹
            paw(p, x, 462, 58, 32)
            p.setPen(QPen(INK, 7, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(QPointF(x + side * 70, 470), QPointF(x + side * 92, 474))
            p.drawLine(QPointF(x + side * 66, 484), QPointF(x + side * 86, 494))
        else:                               # 번쩍 들었으면 아래엔 아무것도 없음
            pass


def main():
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    img = QImage(CELL * 2, CELL * 2, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    cells = [
        (0, 0, "up", "up", False, False),          # 왼쪽 위
        (1, 0, "press", "up", False, False),       # 오른쪽 위
        (0, 1, "up", "press", False, False),       # 왼쪽 아래
        (1, 1, None, None, True, True),            # 오른쪽 아래
    ]
    for cx_, cy_, l, r, closed, tucked in cells:
        p.save()
        p.translate(cx_ * CELL, cy_ * CELL)
        p.setClipRect(0, 0, CELL, CELL)
        draw_cell(p, l, r, closed, tucked)
        p.restore()
    p.end()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cat-sprite.png")
    img.save(out)
    print("저장:", out, img.width(), "x", img.height())


if __name__ == "__main__":
    main()
