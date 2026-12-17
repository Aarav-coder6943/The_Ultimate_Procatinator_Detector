from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame, QScrollArea, QGridLayout
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class AchievementsPage(QWidget):
    def __init__(self, achievement_manager, parent=None):
        super().__init__(parent)
        self.manager = achievement_manager
        self._setup_ui()

    def _setup_ui(self):
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("ACHIEVEMENTS")
        title.setObjectName("titleLabel")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        layout.addWidget(title)

        unlocked = self.manager.get_unlocked()
        total = len(self.manager.get_all())
        progress_label = QLabel(f"{len(unlocked)} / {total} UNLOCKED")
        progress_label.setObjectName("smallLabel")
        layout.addWidget(progress_label)

        self.grid = QGridLayout()
        self.grid.setSpacing(12)

        achievements = self.manager.get_all()
        for i, ach in enumerate(achievements):
            card = QFrame()
            card.setObjectName("panel")
            card_layout = QVBoxLayout(card)
            card_layout.setSpacing(6)

            icon = QLabel(ach.icon)
            icon.setFont(QFont("Segoe UI", 24))
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(icon)

            name = QLabel(ach.name)
            name.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            name.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(name)

            desc = QLabel(ach.description)
            desc.setStyleSheet("font-size: 10px; color: #7a8aaa;")
            desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
            desc.setWordWrap(True)
            card_layout.addWidget(desc)

            if ach.unlocked:
                card.setStyleSheet("QFrame#panel { border: 1px solid #00ffcc44; }")
                status = QLabel("UNLOCKED")
                status.setStyleSheet("color: #00ffcc; font-size: 10px; font-weight: bold;")
            else:
                card.setStyleSheet("QFrame#panel { border: 1px solid #1e293b; opacity: 0.5; }")
                status = QLabel("LOCKED")
                status.setStyleSheet("color: #334155; font-size: 10px;")

            status.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(status)

            self.grid.addWidget(card, i // 3, i % 3)

        layout.addLayout(self.grid)
        layout.addStretch()

        scroll.setWidget(content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def refresh(self):
        for i in reversed(self.grid.count()):
            widget = self.grid.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        achievements = self.manager.get_all()
        for i, ach in enumerate(achievements):
            card = QFrame()
            card.setObjectName("panel")
            card_layout = QVBoxLayout(card)
            card_layout.setSpacing(6)

            icon = QLabel(ach.icon)
            icon.setFont(QFont("Segoe UI", 24))
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(icon)

            name = QLabel(ach.name)
            name.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            name.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(name)

            desc = QLabel(ach.description)
            desc.setStyleSheet("font-size: 10px; color: #7a8aaa;")
            desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
            desc.setWordWrap(True)
            card_layout.addWidget(desc)

            if ach.unlocked:
                card.setStyleSheet("QFrame#panel { border: 1px solid #00ffcc44; }")
                status = QLabel("UNLOCKED")
                status.setStyleSheet("color: #00ffcc; font-size: 10px; font-weight: bold;")
            else:
                card.setStyleSheet("QFrame#panel { border: 1px solid #1e293b; }")
                status = QLabel("LOCKED")
                status.setStyleSheet("color: #334155; font-size: 10px;")

            status.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(status)

            self.grid.addWidget(card, i // 3, i % 3)
