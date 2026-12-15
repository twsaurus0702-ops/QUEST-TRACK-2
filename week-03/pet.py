"""말랑이 데스크톱 펫 (오리지널 캐릭터).

단계 1: 투명한 창, 항상 위, 화면 오른쪽 아래 구석, 드래그 이동, 우클릭 끝내기.
"""
import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QColor, QPainter
from PySide6.QtWidgets import QApplication, QMenu, QWidget

SIZE = 320


class Pet(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(SIZE, SIZE)
        area = QApplication.primaryScreen().availableGeometry()
        self.move(area.right() - SIZE - 10, area.bottom() - SIZE - 10)
        self._drag = None

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)
        self.timer.start(16)

    # --- 마우스: 왼쪽 드래그로 이동, 오른쪽 클릭 메뉴 ---
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, e):
        if self._drag is not None and e.buttons() & Qt.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, e):
        self._drag = None

    def contextMenuEvent(self, e):
        menu = QMenu(self)
        quit_action = QAction("끝내기", menu)
        quit_action.triggered.connect(QApplication.quit)
        menu.addAction(quit_action)
        menu.exec(e.globalPos())

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setBrush(QColor(170, 140, 230))
        p.setPen(Qt.NoPen)
        p.drawEllipse(60, 100, 200, 180)


def main():
    app = QApplication(sys.argv)
    pet = Pet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
