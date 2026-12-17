from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame, QPushButton
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class AboutPage(QWidget):
    secret_command = Signal(str)

    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon = QLabel("🕵️")
        icon.setFont(QFont("Segoe UI", 48))
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)

        title = QLabel("THE ULTIMATE PROCRASTINATION DETECTOR™")
        title.setObjectName("titleLabel")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        version = QLabel(f"VERSION {self.config.version}")
        version.setObjectName("smallLabel")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)

        desc = QLabel(
            "A completely unnecessary but entirely magnificent application\n"
            "that monitors your computer activity and judges you accordingly.\n\n"
            "Built with Python, PySide6, and an unreasonable amount of humor."
        )
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("color: #7a8aaa; font-size: 12px; line-height: 1.6;")
        layout.addWidget(desc)

        frame = QFrame()
        frame.setObjectName("panel")
        frame_layout = QVBoxLayout(frame)

        features = [
            "Real-time activity monitoring",
            "Advanced procrastination scoring engine",
            "Context-aware roast generation",
            "Achievement system with ridiculous milestones",
            "Focus mode with session tracking",
            "Beautiful futuristic dark interface",
            "Statistics and visualization",
            "System tray integration",
            "Easter eggs (if you know where to look...)",
        ]

        feat_title = QLabel("FEATURES")
        feat_title.setObjectName("sectionTitle")
        frame_layout.addWidget(feat_title)

        for feat in features:
            f = QLabel(f"  •  {feat}")
            f.setStyleSheet("font-size: 11px; color: #8892b0; padding: 3px 0;")
            frame_layout.addWidget(f)

        layout.addWidget(frame)

        disclaimer = QLabel(
            "⚠️  This application does NOT collect any personal data, keystrokes,\n"
            "screenshots, passwords, or sensitive information. It monitors only\n"
            "application names and system metrics. All data stays local."
        )
        disclaimer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disclaimer.setStyleSheet("color: #ffaa00; font-size: 10px; padding: 12px; border: 1px solid #ffaa0033; border-radius: 6px;")
        layout.addWidget(disclaimer)

        secret_label = QLabel("Psst... try typing /activate_spiderman_protocol in the command line...")
        secret_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        secret_label.setStyleSheet("color: #334155; font-size: 9px; font-style: italic;")
        layout.addWidget(secret_label)

        layout.addStretch()
