"""도롱이 데스크톱 펫.

- 화면 오른쪽 아래에 배경이 투명한 창으로 항상 위에 떠 있다.
- 키를 칠 때마다 왼팔/오른팔이 번갈아 톡 하고 내려온다.
- 치는 동안은 입을 벌리고 웃고, 잠깐 멈추면 보통 얼굴로 돌아온다.
- 5초 동안 안 치면 눈을 감고 쉰다.
- 끌어서 옮길 수 있고, 우클릭 메뉴로 끝낼 수 있다.
- 어떤 키를 눌렀는지는 저장도 전송도 하지 않고, 몇 번 눌렀는지만 센다.
"""
import os
import sys
import time

from PySide6.QtCore import QPoint, QRectF, Qt, QTimer
from PySide6.QtGui import QAction, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QWidget

SIZE = 240            # 화면에 그리는 크기(픽셀)
TAP_SECONDS = 0.16    # 팔이 내려가 있는 시간
SMILE_SECONDS = 1.2   # 마지막 키 이후 이만큼은 웃는 얼굴
SLEEP_SECONDS = 5.0   # 이만큼 안 치면 눈 감고 쉼
MARGIN = 16


def resource(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def load_frames():
    """그림 시트를 Pillow 로 잘라 QPixmap 으로 만든다.
    윗줄 0 기본, 1 왼팔 톡, 2 오른팔 톡, 3 쉬기 / 아랫줄 0~2 는 웃는 얼굴.
    frames[(웃음 여부, 번호)] 로 꺼낸다."""
    from PIL import Image
    img = Image.open(resource(os.path.join("art", "dorong-sheet.png"))).convert("RGBA")
    w, h = img.size
    frames = {}
    for row, col in ((0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2)):
        cell = img.crop((col * w // 4, row * h // 2, (col + 1) * w // 4, (row + 1) * h // 2))
        qi = QImage(cell.tobytes(), cell.width, cell.height, cell.width * 4,
                    QImage.Format_RGBA8888).copy()
        frames[(bool(row), col)] = QPixmap.fromImage(qi)
    return frames


class KeyCounter:
    """키를 몇 번 눌렀는지만 센다. 어떤 키인지는 받자마자 버린다."""

    def __init__(self):
        self.count = 0
        self.last = time.time()
        self.listener = None

    def hit(self, *_ignored):
        self.count += 1
        self.last = time.time()

    def start(self):
        from pynput import keyboard
        self.listener = keyboard.Listener(on_press=self.hit)
        self.listener.daemon = True
        self.listener.start()


class Pet(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(SIZE, SIZE)
        self.frames = load_frames()
        self.counter = KeyCounter()
        self.counter.start()
        self.seen = 0              # 지금까지 반영한 키 횟수
        self.tap_side = 0          # 0 왼팔, 1 오른팔 (다음에 톡 칠 팔)
        self.tap_until = 0.0
        self.tap_frame = 1
        self.frame = (False, 0)
        self.drag = None
        area = QApplication.primaryScreen().availableGeometry()
        self.move(area.right() - SIZE - MARGIN, area.bottom() - SIZE - MARGIN)
        timer = QTimer(self)
        timer.timeout.connect(self.tick)
        timer.start(16)

    def tick(self):
        now = time.time()
        n = self.counter.count
        if n != self.seen:
            self.seen = n
            self.tap_frame = 1 if self.tap_side == 0 else 2   # 왼팔/오른팔 번갈아
            self.tap_side = 1 - self.tap_side
            self.tap_until = now + TAP_SECONDS
        idle = now - self.counter.last
        smile = idle < SMILE_SECONDS
        if now < self.tap_until:
            frame = (smile, self.tap_frame)
        elif idle > SLEEP_SECONDS:
            frame = (False, 3)
        else:
            frame = (smile, 0)
        if frame != self.frame:
            self.frame = frame
            self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        pix = self.frames[self.frame]
        p.drawPixmap(QRectF(0, 0, SIZE, SIZE), pix, QRectF(pix.rect()))

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()
        elif e.button() == Qt.RightButton:
            menu = QMenu(self)
            quit_action = QAction("끝내기", menu)
            quit_action.triggered.connect(QApplication.quit)
            menu.addAction(quit_action)
            menu.exec(e.globalPosition().toPoint())

    def mouseMoveEvent(self, e):
        if self.drag is not None and e.buttons() & Qt.LeftButton:
            self.move(e.globalPosition().toPoint() - self.drag)

    def mouseReleaseEvent(self, _e):
        self.drag = None


def main():
    app = QApplication(sys.argv)
    pet = Pet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
