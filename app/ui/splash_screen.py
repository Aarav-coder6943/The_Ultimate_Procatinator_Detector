from PySide6.QtWidgets import QSplashScreen, QLabel, QVBoxLayout, QWidget, QProgressBar
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont, QLinearGradient
import math


class SplashScreen(QSplashScreen):
    def __init__(self):
        pixmap = QPixmap(500, 350)
        pixmap.fill(QColor("#0a0e1a"))
        super().__init__(pixmap, Qt.WindowType.FramelessWindowHint)

        self._opacity = 0.0
        self._progress = 0

        widget = QWidget(self)
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title = QLabel("PROCRASTINATION DETECTOR™")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self.title.setStyleSheet("color: #00ffcc; letter-spacing: 3px;")

        self.subtitle = QLabel("INITIALIZING JUDGMENT PROTOCOLS...")
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle.setFont(QFont("Consolas", 10))
        self.subtitle.setStyleSheet("color: #5a6a8a; letter-spacing: 2px;")

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFixedHeight(4)
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("""
            QProgressBar {
                background-color: #1e293b;
                border: none;
                border-radius: 2px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00ffcc, stop:1 #0088ff);
                border-radius: 2px;
            }
        """)

        self.status = QLabel("Loading monitoring subsystem...")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setFont(QFont("Consolas", 9))
        self.status.setStyleSheet("color: #334155;")

        layout.addStretch(3)
        layout.addWidget(self.title)
        layout.addSpacing(10)
        layout.addWidget(self.subtitle)
        layout.addSpacing(20)
        layout.addWidget(self.progress)
        layout.addSpacing(10)
        layout.addWidget(self.status)
        layout.addStretch(2)

    def paintEvent(self, event):
        painter = QPainter(self.pixmap())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.fillRect(self.rect(), QColor("#0a0e1a"))

        time_val = __import__("time").time()
        for i in range(20):
            x = (math.sin(time_val * 0.5 + i * 0.7) * 150) + 250
            y = (math.cos(time_val * 0.3 + i * 0.9) * 100) + 175
            size = 2 + math.sin(time_val + i) * 1
            color = QColor(0, 255, 204, int(30 + math.sin(time_val + i) * 20))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawEllipse(int(x), int(y), int(size), int(size))

        painter.end()

        super().paintEvent(event)
        self.setPixmap(self.pixmap())

    def update_progress(self, value: int, message: str):
        self.progress.setValue(value)
        self.status.setText(message)
        self.repaint()

    def start_animation(self, callback):
        self._progress = 0
        steps = [
            (10, "Loading configuration..."),
            (25, "Initializing activity monitor..."),
            (40, "Calibrating procrastination sensors..."),
            (55, "Loading roast database..."),
            (65, "Preparing judgment algorithms..."),
            (75, "Warming up achievements..."),
            (85, "Assembling dashboard..."),
            (95, "Finalizing procrastination index..."),
            (100, "Ready to judge."),
        ]

        def next_step():
            if steps:
                val, msg = steps.pop(0)
                self.update_progress(val, msg)
                delay = 300 if val < 100 else 800
                QTimer.singleShot(delay, next_step)
            else:
                callback()

        next_step()
