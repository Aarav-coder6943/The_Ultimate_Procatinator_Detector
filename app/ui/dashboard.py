import time
from datetime import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QFrame, QPushButton, QProgressBar, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor
from .components import GlowPanel, StatusBadge, ScoreDisplay, InfoCard
from ..scoring.procrastination_scorer import StatusLevel


class DashboardPage(QWidget):
    def __init__(self, app_controller, parent=None):
        super().__init__(parent)
        self.app = app_controller
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(16, 12, 16, 12)

        left_panel = QVBoxLayout()
        left_panel.setSpacing(10)

        title = QLabel("PROCRASTINATION DETECTOR™")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_panel.addWidget(title)

        subtitle = QLabel("ADVANCED PROCRASTINATION MONITORING SYSTEM  •  v1.0.0")
        subtitle.setObjectName("subtitleLabel")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_panel.addWidget(subtitle)

        self.status_badge = StatusBadge("INITIALIZING...")
        left_panel.addWidget(self.status_badge)

        score_panel = GlowPanel(self)
        score_layout = QVBoxLayout(score_panel)
        score_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.score_display = ScoreDisplay()
        score_layout.addWidget(self.score_display)

        self.status_msg = QLabel("Initializing sensors...")
        self.status_msg.setObjectName("smallLabel")
        self.status_msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_msg.setWordWrap(True)
        score_layout.addWidget(self.status_msg)

        left_panel.addWidget(score_panel)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(10)

        self.card_app = InfoCard("CURRENT APP", "—")
        self.card_idle = InfoCard("IDLE TIME", "0s")
        self.card_cpu = InfoCard("CPU", "0%")
        self.card_ram = InfoCard("RAM", "0%")

        for card in [self.card_app, self.card_idle, self.card_cpu, self.card_ram]:
            cards_row.addWidget(card)

        left_panel.addLayout(cards_row)

        session_row = QHBoxLayout()
        session_row.setSpacing(10)

        self.card_session = InfoCard("SESSION", "00:00:00")
        self.card_switches = InfoCard("SWITCHES", "0")
        self.card_events = InfoCard("EVENTS", "0")

        for card in [self.card_session, self.card_switches, self.card_events]:
            session_row.addWidget(card)

        left_panel.addLayout(session_row)

        focus_row = QHBoxLayout()
        focus_row.setSpacing(10)

        self.focus_btn = QPushButton("START FOCUS MODE")
        self.focus_btn.setObjectName("focusButton")
        self.focus_btn.setFixedHeight(50)
        self.focus_btn.clicked.connect(self._toggle_focus)

        self.reset_btn = QPushButton("RESET SESSION")
        self.reset_btn.setObjectName("settingsButton")
        self.reset_btn.setFixedHeight(50)
        self.reset_btn.clicked.connect(self._reset_session)

        focus_row.addWidget(self.focus_btn)
        focus_row.addWidget(self.reset_btn)
        left_panel.addLayout(focus_row)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(6)
        left_panel.addWidget(self.progress_bar)

        main_layout.addLayout(left_panel, 3)

        right_panel = QVBoxLayout()
        right_panel.setSpacing(10)

        evidence_frame = QFrame()
        evidence_frame.setObjectName("panel")
        evidence_layout = QVBoxLayout(evidence_frame)
        evidence_layout.setContentsMargins(10, 10, 10, 10)

        ev_title = QLabel("EVIDENCE COLLECTED")
        ev_title.setObjectName("sectionTitle")
        evidence_layout.addWidget(ev_title)

        self.evidence_text = QTextEdit()
        self.evidence_text.setObjectName("evidencePanel")
        self.evidence_text.setReadOnly(True)
        self.evidence_text.setMaximumHeight(120)
        evidence_layout.addWidget(self.evidence_text)

        right_panel.addWidget(evidence_frame)

        roast_frame = QFrame()
        roast_frame.setObjectName("panel")
        roast_layout = QVBoxLayout(roast_frame)
        roast_layout.setContentsMargins(10, 10, 10, 10)

        roast_title = QLabel("AI ANALYSIS")
        roast_title.setObjectName("sectionTitle")
        roast_layout.addWidget(roast_title)

        self.roast_text = QTextEdit()
        self.roast_text.setObjectName("roastPanel")
        self.roast_text.setReadOnly(True)
        self.roast_text.setMaximumHeight(120)
        roast_layout.addWidget(self.roast_text)

        right_panel.addWidget(roast_frame)

        events_frame = QFrame()
        events_frame.setObjectName("panel")
        events_layout = QVBoxLayout(events_frame)
        events_layout.setContentsMargins(10, 10, 10, 10)

        ev_feed_title = QLabel("ACTIVITY TIMELINE")
        ev_feed_title.setObjectName("sectionTitle")
        events_layout.addWidget(ev_feed_title)

        self.event_feed = QTextEdit()
        self.event_feed.setObjectName("eventFeed")
        self.event_feed.setReadOnly(True)
        self.event_feed.setMinimumHeight(150)
        events_layout.addWidget(self.event_feed)

        right_panel.addWidget(events_frame)

        main_layout.addLayout(right_panel, 2)

        self._animation_timer = QTimer()
        self._animation_timer.timeout.connect(self._animate_glow)
        self._animation_timer.start(2000)
        self._glow_phase = 0

    def _animate_glow(self):
        self._glow_phase = (self._glow_phase + 1) % 10
        score = self.score_display.score.text()
        score_val = int(score) if score.isdigit() else 0
        if score_val > 80:
            opacity = 0.5 + (self._glow_phase % 3) * 0.1
        elif score_val > 50:
            opacity = 0.3 + (self._glow_phase % 5) * 0.05
        else:
            opacity = 0.2
        for child in self.findChildren(GlowPanel):
            child.set_glow(opacity)

    def _toggle_focus(self):
        self.app.toggle_focus_mode()

    def _reset_session(self):
        self.app.reset_session()

    def update_data(self, data: dict):
        score = data.get("score", 0)
        status = data.get("status", "PRODUCTIVE")
        message = data.get("message", "")
        active_app = data.get("active_app", "—")
        window_title = data.get("window_title", "")
        idle = data.get("idle_seconds", 0)
        cpu = data.get("cpu_percent", 0)
        ram = data.get("ram_percent", 0)
        uptime = data.get("session_uptime", 0)
        switches = data.get("total_switches", 0)
        events = data.get("events_count", 0)
        focus_mode = data.get("focus_mode", False)

        self.score_display.set_score(score)

        if score < 25:
            self.score_display.set_color("#00ffcc")
        elif score < 50:
            self.score_display.set_color("#ffaa00")
        elif score < 75:
            self.score_display.set_color("#ff6600")
        else:
            self.score_display.set_color("#ff3333")

        self.status_badge.set_status(status)

        from ..ui.styles import STATUS_STYLES
        style = STATUS_STYLES.get(status, "")
        self.status_badge.setStyleSheet(
            f"QLabel {{ {style} font-size: 14px; font-weight: bold; padding: 8px 20px; border-radius: 6px; }}"
        )

        self.status_msg.setText(message)

        self.card_app.set_value(active_app[:20])
        self.card_idle.set_value(f"{idle:.0f}s")
        self.card_cpu.set_value(f"{cpu:.0f}%")
        self.card_ram.set_value(f"{ram:.0f}%")

        h = int(uptime // 3600)
        m = int((uptime % 3600) // 60)
        s = int(uptime % 60)
        self.card_session.set_value(f"{h:02d}:{m:02d}:{s:02d}")
        self.card_switches.set_value(str(switches))
        self.card_events.set_value(str(events))

        self.progress_bar.setValue(score)

        if focus_mode:
            self.focus_btn.setText("END FOCUS MODE")
            self.focus_btn.setStyleSheet(
                "QPushButton#focusButton { background-color: #ff333315; border: 2px solid #ff3333; color: #ff3333; font-size: 14px; font-weight: bold; padding: 12px 24px; }"
            )
        else:
            self.focus_btn.setText("START FOCUS MODE")
            self.focus_btn.setStyleSheet("")

    def add_event(self, text: str, color: str = "#8892b0"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.event_feed.append(f'<span style="color:#5a6a8a">{timestamp}</span> — <span style="color:{color}">{text}</span>')
        sb = self.event_feed.verticalScrollBar()
        if sb:
            sb.setValue(sb.maximum())

    def add_evidence(self, text: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.evidence_text.append(f'<span style="color:#5a6a8a">{timestamp}</span> — {text}')

    def set_roast(self, text: str):
        self.roast_text.setText(f'"{text}"')

    def set_focus_mode(self, active: bool):
        if active:
            self.focus_btn.setText("END FOCUS MODE")
            self.focus_btn.setStyleSheet(
                "QPushButton#focusButton { background-color: #ff333315; border: 2px solid #ff3333; color: #ff3333; }"
            )
        else:
            self.focus_btn.setText("START FOCUS MODE")
            self.focus_btn.setStyleSheet("")
