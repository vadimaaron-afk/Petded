import sys, os, random, math
from PyQt6.QtWidgets import QApplication, QLabel
from PyQt6.QtCore import Qt, QMovie, QPoint, QTimer, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

def resource_path(name):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

class Snowflake:
    __slots__ = ("x", "y", "r", "speed", "drift", "phase")
    def __init__(self, w, h):
        self.x = random.uniform(0, w)
        self.y = random.uniform(-h, 0)
        self.r = random.uniform(1.5, 4.0)
        self.speed = random.uniform(0.6, 2.0)
        self.drift = random.uniform(-0.3, 0.3)
        self.phase = random.uniform(0, 6.28)

    def update(self, w, h, t):
        self.y += self.speed
        self.x += self.drift + 0.5 * math.sin(t + self.phase)
        if self.y > h + 5:
            self.y = -5
            self.x = random.uniform(0, w)
        if self.x < -5: self.x = w + 5
        if self.x > w + 5: self.x = -5

class Light:
    __slots__ = ("x", "y", "color", "phase", "speed")
    def __init__(self, w, h):
        self.x = random.uniform(0, w)
        self.y = random.uniform(0, h)
        self.color = random.choice([
            QColor(255, 80, 80), QColor(255, 220, 80),
            QColor(80, 255, 120), QColor(80, 160, 255),
            QColor(255, 120, 255), QColor(255, 255, 255)
        ])
        self.phase = random.uniform(0, 6.28)
        self.speed = random.uniform(1.5, 4.0)

    def brightness(self, t):
        return 0.5 + 0.5 * math.sin(t * self.speed + self.phase)

class DesktopPet(QLabel):
    def __init__(self, gif_path):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.movie = QMovie(gif_path)
        self.movie.setCacheMode(QMovie.CacheMode.CacheAll)
        self.setMovie(self.movie)
        self.movie.start()

        self.movie.jumpToFrame(0)
        pix = self.movie.currentPixmap()
        self.w = pix.width() if not pix.isNull() else 400
        self.h = pix.height() if not pix.isNull() else 400
        self.setFixedSize(self.w, self.h)

        self.snow = [Snowflake(self.w, self.h) for _ in range(60)]
        self.lights = [Light(self.w, self.h) for _ in range(18)]
        self.t = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)

        self.drag_pos = QPoint()

    def tick(self):
        self.t += 0.05
        for s in self.snow:
            s.update(self.w, self.h, self.t)
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        for L in self.lights:
            b = L.brightness(self.t)
            c = QColor(L.color)
            c.setAlphaF(0.15 + 0.85 * b)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(c))
            painter.drawEllipse(QRectF(L.x - 2.5, L.y - 2.5, 5, 5))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(255, 255, 255, 220)))
        for s in self.snow:
            painter.drawEllipse(QRectF(s.x - s.r, s.y - s.r, s.r * 2, s.r * 2))

        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        elif event.button() == Qt.MouseButton.RightButton:
            self.close()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gif = resource_path("pet.gif")
    if not os.path.exists(gif):
        print("Положи pet.gif рядом с программой!")
        sys.exit(1)
    pet = DesktopPet(gif)
    pet.move(300, 300)
    pet.show()
    sys.exit(app.exec())