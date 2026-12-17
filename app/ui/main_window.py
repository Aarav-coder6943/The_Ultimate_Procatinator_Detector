import sys
import time
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QStackedWidget, QSystemTrayIcon, QMenu, QApplication,
    QMessageBox, QSplashScreen, QFrame
)
from PySide6.QtCore import Qt, QTimer, Signal, Slot
from PySide6.QtGui import QFont, QIcon, QAction, QColor, QPainter, QPixmap

from ..config.settings import get_config, save_config, AppConfig
from ..monitoring.activity_monitor import ActivityMonitor
from ..scoring.procrastination_scorer import ProcrastinationScorer, StatusLevel
from ..roasts.roast_engine import RoastEngine
from ..achievements.achievement_manager import AchievementManager
from ..database.database import Database
from ..statistics.stats_manager import StatsManager
from ..ui.dashboard import DashboardPage
from ..ui.settings_page import SettingsPage
from ..ui.stats_page import StatsPage
from ..ui.about_page import AboutPage
from ..ui.achievements_page import AchievementsPage
from ..ui.styles import DARK_STYLE, SPIDERMAN_STYLE


def create_app_icon():
    pixmap = QPixmap(64, 64)
    pixmap.fill(QColor("#0a0e1a"))
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    painter.setBrush(QColor("#00ffcc"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawEllipse(12, 12, 40, 40)

    painter.setBrush(QColor("#0a0e1a"))
    painter.drawEllipse(16, 16, 32, 32)

    painter.setBrush(QColor("#00ffcc"))
    painter.setFont(QFont("Consolas", 20, QFont.Weight.Bold))
    painter.drawText(16, 16, 32, 32, Qt.AlignmentFlag.AlignCenter, "P")

    painter.end()
    return QIcon(pixmap)


class ToastNotification(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet("""
            QLabel {
                background-color: #111827;
                border: 1px solid #00ffcc44;
                border-radius: 8px;
                color: #e0e6f0;
                padding: 12px 20px;
                font-size: 12px;
            }
        """)
        self.setFixedWidth(300)
        self._opacity = 0.0
        self._showing = False

    def show_toast(self, text: str, color: str = "#00ffcc", duration: int = 3000):
        self.setText(f'<span style="color:{color}">●</span> {text}')
        self.adjustSize()
        if self.parent():
            p = self.parent()
            self.move(p.width() - self.width() - 20, p.height() - self.height() - 20)
        self.show()
        self.raise_()
        QTimer.singleShot(duration, self.hide)


class MainWindow(QMainWindow):
    def __init__(self, splash=None):
        super().__init__()
        self.config = get_config()
        self.db = Database()
        self.activity_monitor = ActivityMonitor(self.config)
        self.scorer = ProcrastinationScorer(self.config)
        self.roast_engine = RoastEngine()
        self.achievement_manager = AchievementManager()
        self.achievement_manager.load_unlocked(self.config.unlocked_achievements)
        self.stats_manager = StatsManager(self.db)

        self.toast = ToastNotification()
        self.spiderman_mode = False
        self.focus_mode = False
        self.focus_start = 0
        self.focus_distractions = 0
        self.current_roast_event = None
        self.last_event_time = 0
        self.event_cooldown = 5
        self.last_score_for_events = 0
        self.cooked_count = 0
        self.first_entertainment_shown = False
        self.high_score_seen = False

        self._setup_window()
        self._setup_ui()
        self._setup_tray()
        self._setup_timers()

        self.config.total_sessions += 1
        self.config.save()

        if splash:
            splash.finish(self)

    def _setup_window(self):
        self.setWindowTitle("The Ultimate Procrastination Detector™")
        self.setMinimumSize(1100, 700)
        self.resize(1200, 750)
        self.setWindowIcon(create_app_icon())

    def _setup_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        nav = QFrame()
        nav.setFixedHeight(50)
        nav.setStyleSheet("background-color: #0d1117; border-bottom: 1px solid #1e293b;")
        nav_layout = QHBoxLayout(nav)
        nav_layout.setContentsMargins(20, 0, 20, 0)

        nav_title = QLabel("PROCRASTINATION DETECTOR™")
        nav_title.setStyleSheet("color: #00ffcc; font-size: 12px; font-weight: bold; letter-spacing: 2px;")
        nav_layout.addWidget(nav_title)

        nav_layout.addStretch()

        self.nav_buttons = {}
        pages = [
            ("Dashboard", 0),
            ("Statistics", 1),
            ("Achievements", 2),
            ("Settings", 3),
            ("About", 4),
        ]

        for name, idx in pages:
            btn = QPushButton(name)
            btn.setObjectName("settingsButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, i=idx: self._switch_page(i))
            self.nav_buttons[name] = btn
            nav_layout.addWidget(btn)

        self.nav_buttons["Dashboard"].setChecked(True)

        main_layout.addWidget(nav)

        self.stack = QStackedWidget()

        self.dashboard = DashboardPage(self)
        self.settings_page = SettingsPage(self.config)
        self.stats_page = StatsPage(self.stats_manager, self.db)
        self.achievements_page = AchievementsPage(self.achievement_manager)
        self.about_page = AboutPage(self.config)

        self.stack.addWidget(self.dashboard)
        self.stack.addWidget(self.stats_page)
        self.stack.addWidget(self.achievements_page)
        self.stack.addWidget(self.settings_page)
        self.stack.addWidget(self.about_page)

        main_layout.addWidget(self.stack)

        self.settings_page.settings_changed.connect(self._on_settings_changed)

        self.setStyleSheet(DARK_STYLE)

    def _setup_tray(self):
        if not self.config.ui.show_tray_icon:
            return

        self.tray = QSystemTrayIcon(create_app_icon(), self)
        self.tray.setToolTip("Procrastination Detector™")
        self.tray.activated.connect(self._tray_activated)

        menu = QMenu()
        menu.setStyleSheet("""
            QMenu { background-color: #111827; color: #e0e6f0; border: 1px solid #1e293b; }
            QMenu::item:selected { background-color: #00ffcc22; }
        """)

        show_action = QAction("Show Dashboard", self)
        show_action.triggered.connect(self._show_window)
        menu.addAction(show_action)

        focus_action = QAction("Toggle Focus Mode", self)
        focus_action.triggered.connect(self.toggle_focus_mode)
        menu.addAction(focus_action)

        menu.addSeparator()

        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self._quit)
        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)
        self.tray.show()

    def _setup_timers(self):
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self._monitor_tick)
        self.monitor_timer.start(2000)

        self.event_timer = QTimer()
        self.event_timer.timeout.connect(self._check_events)
        self.event_timer.start(5000)

        self.save_timer = QTimer()
        self.save_timer.timeout.connect(self._auto_save)
        self.save_timer.start(60000)

        self.achievement_timer = QTimer()
        self.achievement_timer.timeout.connect(self._check_achievements)
        self.achievement_timer.start(3000)

    def _monitor_tick(self):
        try:
            snapshot = self.activity_monitor.get_snapshot()
            score_result = self.scorer.calculate_score(snapshot)

            self.scorer.update_switch_count(self.activity_monitor.get_switches_in_window())
            self.stats_manager.update(snapshot.category)

            data = {
                "score": score_result.score,
                "status": score_result.status.value,
                "message": score_result.message,
                "active_app": snapshot.active_app,
                "window_title": snapshot.window_title,
                "idle_seconds": snapshot.idle_seconds,
                "cpu_percent": snapshot.cpu_percent,
                "ram_percent": snapshot.ram_percent,
                "session_uptime": snapshot.session_uptime,
                "total_switches": self.activity_monitor.get_switches_in_window(),
                "events_count": self.stats_manager.events_count,
                "focus_mode": self.focus_mode,
            }

            self.dashboard.update_data(data)

            if self.tray:
                self.tray.setToolTip(f"Score: {score_result.score} | {score_result.status.value}")

            self._generate_roasts(score_result, snapshot)

        except Exception as e:
            pass

    def _check_events(self):
        try:
            events = self.activity_monitor.get_recent_events(5)
            now = time.time()

            for ts, app, event_type in events:
                if now - ts > 10:
                    continue
                if now - self.last_event_time < self.event_cooldown:
                    continue

                self.last_event_time = now

                category = self.activity_monitor.classify_app(app, "")
                is_entertainment = category == "entertainment"

                if event_type == "switched" or event_type == "opened":
                    self.stats_manager.record_event(
                        "app_opened" if event_type == "opened" else "app_switched",
                        app,
                        f"Category: {category}"
                    )
                    self.dashboard.add_event(
                        f"Switched to {app}",
                        "#00ffcc" if category == "productive" else
                        "#ffaa00" if category == "entertainment" else "#8892b0"
                    )
                    self.stats_manager.record_switch()

                    if is_entertainment and not self.first_entertainment_shown:
                        self.first_entertainment_shown = True
                        self.dashboard.add_evidence(f"🎭 First entertainment app detected: {app}")
                        self._show_achievement_toast("First Offense", "🎭", "Opened an entertainment application")

                    count = self.activity_monitor.get_app_focus_count(app)
                    if count > 2:
                        self.dashboard.add_evidence(
                            f"⚠️ {app} opened {count} times this session"
                        )

                    if self.activity_monitor.get_switches_in_window() > 6:
                        self.dashboard.add_evidence("🔍 Rapid application switching detected")
                        self.stats_manager.record_event("rapid_switching", app, "High switch rate")

        except Exception:
            pass

    def _generate_roasts(self, score_result, snapshot):
        now = time.time()
        if now - self.last_event_time < 8:
            return

        category = snapshot.category
        event_type = None
        kwargs = {}

        if self.activity_monitor.get_switches_in_window() > 6:
            event_type = "rapid_switching"
            kwargs["switch_count"] = self.activity_monitor.get_switches_in_window()
        elif snapshot.idle_seconds > 300:
            event_type = "idle"
        elif category == "productive" and score_result.score < 30:
            event_type = "return_to_productive"

        if event_type or now - self.current_roast_event > 20 if self.current_roast_event else True:
            roast = self.roast_engine.get_roast(
                self._score_to_roast_category(score_result.score),
                **kwargs
            )
            self.dashboard.set_roast(roast)
            self.current_roast_event = now

    def _score_to_roast_category(self, score):
        if score < 25:
            return "productivity"
        elif score < 45:
            return "mild_concern"
        elif score < 65:
            return "moderate_concern"
        elif score < 85:
            return "high_concern"
        else:
            return "critical"

    def _check_achievements(self):
        try:
            context = {
                "events_count": self.stats_manager.events_count,
                "total_switches": self.activity_monitor.total_switches if hasattr(self.activity_monitor, 'total_switches') else 0,
                "entertainment_time_minutes": self.stats_manager.entertainment_time,
                "productive_time_minutes": self.stats_manager.productive_time,
                "current_score": int(self.scorer.current_score),
                "peak_score": self.scorer.peak_score,
                "category": self.activity_monitor.last_app or "unknown",
                "switched_recently": self.activity_monitor.get_switches_in_window() > 3,
                "high_score_seen": self.high_score_seen,
                "first_entertainment": self.first_entertainment_shown,
                "hour": time.localtime().tm_hour,
                "score_drop_in_5min": self._calculate_score_drop(),
                "cooked_count": self.cooked_count,
                "switch_count_recent": self.activity_monitor.get_switches_in_window(),
            }

            if self.scorer.current_score >= 80:
                self.high_score_seen = True

            newly_unlocked = self.achievement_manager.check_achievements(context)
            for ach in newly_unlocked:
                self._show_achievement_toast(ach.name, ach.icon, ach.description)
                self.config.unlocked_achievements = self.achievement_manager.get_unlocked_ids()
                self.config.save()

        except Exception:
            pass

    def _calculate_score_drop(self):
        history = self.scorer.score_history
        now = time.time()
        recent = [s for t, s in history if now - t < 300]
        if len(recent) < 2:
            return 0
        return max(recent) - min(recent)

    def _show_achievement_toast(self, name, icon, desc):
        if self.config.ui.show_notifications:
            self.toast.show_toast(
                f"{icon} Achievement Unlocked: {name}\n{desc}",
                "#ffaa00",
                4000
            )
            self.dashboard.add_event(f"🏆 Achievement: {name}", "#ffaa00")

    def toggle_focus_mode(self):
        self.focus_mode = not self.focus_mode
        if self.focus_mode:
            self.focus_start = time.time()
            self.focus_distractions = 0
            self.dashboard.set_focus_mode(True)
            self.dashboard.add_event("🎯 Focus mode activated", "#00ffcc")
            if self.config.ui.show_notifications:
                self.toast.show_toast("Focus mode activated. Stay focused!", "#00ffcc")
        else:
            elapsed = time.time() - self.focus_start
            minutes = elapsed / 60
            report = (
                f"Focus Session Complete!\n"
                f"Duration: {minutes:.1f} minutes\n"
                f"Distractions: {self.focus_distractions}\n"
                f"Average Score: {self.scorer.get_average_score():.0f}"
            )
            self.dashboard.set_focus_mode(False)
            self.dashboard.add_event("🎯 Focus mode ended", "#ffaa00")
            if self.config.ui.show_notifications:
                self.toast.show_toast(f"Focus session ended: {minutes:.0f}m, {self.focus_distractions} distractions", "#ffaa00", 5000)

    def reset_session(self):
        self.activity_monitor.reset_session()
        self.scorer.current_score = 0
        self.scorer.target_score = 0
        self.scorer.score_history.clear()
        self.scorer.consecutive_productive_time = 0
        self.scorer.consecutive_entertainment_time = 0
        self.scorer.peak_score = 0
        self.stats_manager.reset()
        self.first_entertainment_shown = False
        self.high_score_seen = False
        self.cooked_count = 0
        self.dashboard.event_feed.clear()
        self.dashboard.evidence_text.clear()
        self.dashboard.roast_text.clear()
        self.dashboard.add_event("Session reset", "#ffaa00")

    def _switch_page(self, idx):
        self.stack.setCurrentIndex(idx)
        for name, btn in self.nav_buttons.items():
            btn.setChecked(False)
        pages = ["Dashboard", "Statistics", "Achievements", "Settings", "About"]
        self.nav_buttons[pages[idx]].setChecked(True)

        if idx == 1:
            self.stats_page.refresh()
        elif idx == 2:
            self.achievements_page.refresh()

    def _tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._show_window()

    def _show_window(self):
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def _on_settings_changed(self):
        self.setStyleSheet(DARK_STYLE)

    def _auto_save(self):
        try:
            self.stats_manager.save_daily()
        except Exception:
            pass

    def closeEvent(self, event):
        try:
            self.stats_manager.save_daily()
            score_data = {
                "avg_score": self.scorer.get_average_score(),
                "peak_score": self.scorer.peak_score,
            }
            self.stats_manager.save_session(score_data)
            self.config.save()
        except Exception:
            pass
        event.accept()

    def _quit(self):
        try:
            self.stats_manager.save_daily()
            score_data = {
                "avg_score": self.scorer.get_average_score(),
                "peak_score": self.scorer.peak_score,
            }
            self.stats_manager.save_session(score_data)
            self.config.save()
        except Exception:
            pass
        QApplication.quit()
