from PySide6.QtWidgets import (
    QFrame, QLabel, QVBoxLayout, QHBoxLayout, QSizePolicy
)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QFont


class GlowPanel(QFrame):
    def __init__(self, parent=None, glow_color="#00ffcc"):
        super().__init__(parent)
        self.setObjectName("glowPanel")
        self.glow_color = glow_color
        self._glow_opacity = 0.3
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

    def paintEvent(self, event):
        from PySide6.QtGui import QPainter, QColor, QPen, QBrush
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        color = QColor(self.glow_color)
        color.setAlphaF(self._glow_opacity)

        pen = QPen(color, 2)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor(17, 24, 39, 240)))
        painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 10, 10)

        glow_color_dim = QColor(self.glow_color)
        glow_color_dim.setAlphaF(0.05)
        painter.setBrush(QBrush(glow_color_dim))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(self.rect().adjusted(2, 2, -2, -2), 10, 10)

        painter.end()

    def set_glow(self, opacity: float):
        self._glow_opacity = opacity
        self.update()


class StatusBadge(QLabel):
    def __init__(self, text="PRODUCTIVE", parent=None):
        super().__init__(text, parent)
        self.setObjectName("statusLabel")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.setMinimumHeight(40)
        self._status = text

    def set_status(self, status: str):
        self._status = status
        self.setText(status)
        self.style().unpolish(self)
        self.style().polish(self)


class ScoreDisplay(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("panel")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title = QLabel("PROCRASTINATION INDEX")
        self.title.setObjectName("sectionTitle")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.score = QLabel("0")
        self.score.setObjectName("scoreLabel")
        self.score.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.score.setFont(QFont("Consolas", 52, QFont.Weight.Bold))

        self.max_label = QLabel("/ 100")
        self.max_label.setObjectName("smallLabel")
        self.max_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.title)
        layout.addWidget(self.score)
        layout.addWidget(self.max_label)

    def set_score(self, value: int):
        current = int(self.score.text()) if self.score.text().isdigit() else 0
        if current != value:
            self.score.setText(str(value))

    def set_color(self, color: str):
        self.score.setStyleSheet(f"color: {color};")


class InfoCard(QFrame):
    def __init__(self, title: str, value: str = "0", parent=None):
        super().__init__(parent)
        self.setObjectName("panel")

        layout = QVBoxLayout(self)
        layout.setSpacing(4)

        self.title = QLabel(title.upper())
        self.title.setObjectName("smallLabel")

        self.value = QLabel(value)
        self.value.setFont(QFont("Consolas", 16, QFont.Weight.Bold))
        self.value.setStyleSheet("color: #e0e6f0;")

        layout.addWidget(self.title)
        layout.addWidget(self.value)

    def set_value(self, value: str):
        self.value.setText(value)


class AnimatedCounter(QLabel):
    def __init__(self, parent=None):
        super().__init__("0", parent)
        self._value = 0.0
        self._target = 0.0

    @Property(float)
    def display_value(self):
        return self._value

    @display_value.setter
    def display_value(self, val):
        self._value = val
        self.setText(f"{val:.0f}")

    def animate_to(self, target: float):
        self._target = target
        self._start_animation()

    def _start_animation(self):
        self.anim = QPropertyAnimation(self, b"display_value")
        self.anim.setDuration(500)
        self.anim.setStartValue(self._value)
        self.anim.setEndValue(self._target)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.start()
