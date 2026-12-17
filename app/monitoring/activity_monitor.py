import time
from dataclasses import dataclass
from typing import Optional
import psutil

from ..monitoring.windows_api import get_active_window_title, get_active_process_name, get_idle_duration


@dataclass
class AppInfo:
    name: str
    title: str
    category: str
    timestamp: float


@dataclass
class ActivitySnapshot:
    active_app: str
    window_title: str
    category: str
    idle_seconds: float
    cpu_percent: float
    ram_percent: float
    timestamp: float
    session_uptime: float


class ActivityMonitor:
    def __init__(self, config):
        self.config = config
        self.session_start = time.time()
        self.app_focus_counts: dict[str, int] = {}
        self.app_focus_times: dict[str, float] = {}
        self.last_app: Optional[str] = None
        self.last_switch_time: float = time.time()
        self.switch_history: list[float] = []
        self._app_open_events: list[tuple[float, str, str]] = []

    def classify_app(self, process_name: str, window_title: str) -> str:
        name_lower = process_name.lower()
        title_lower = window_title.lower()

        for app in self.config.detection.productive_apps:
            if app.lower() in name_lower or app.lower() in title_lower:
                return "productive"

        for app in self.config.detection.entertainment_apps:
            if app.lower() in name_lower or app.lower() in title_lower:
                return "entertainment"

        browser_indicators = ["chrome", "firefox", "edge", "opera", "brave", "browser"]
        for b in browser_indicators:
            if b in name_lower:
                title_entertainment = ["youtube", "netflix", "reddit", "twitter", "facebook",
                                       "instagram", "tiktok", "twitch", "discord", "steam",
                                       "funny", "meme", "game", "video", "movie"]
                for t in title_entertainment:
                    if t in title_lower:
                        return "entertainment"
                title_productive = ["github", "stackoverflow", "docs", "documentation",
                                     "jira", "confluence", "notion", "linear", "codepen"]
                for t in title_productive:
                    if t in title_lower:
                        return "productive"
                return "browser"

        return "unknown"

    def get_snapshot(self) -> ActivitySnapshot:
        try:
            process_name = get_active_process_name()
        except Exception:
            process_name = "unknown"
        try:
            window_title = get_active_window_title()
        except Exception:
            window_title = "Unknown"
        try:
            idle = get_idle_duration()
        except Exception:
            idle = 0.0
        try:
            cpu = psutil.cpu_percent(interval=0)
        except Exception:
            cpu = 0.0
        try:
            ram = psutil.virtual_memory().percent
        except Exception:
            ram = 0.0

        category = self.classify_app(process_name, window_title)
        now = time.time()

        if process_name != self.last_app:
            if self.last_app is not None:
                self.switch_history.append(now)
                self.switch_history = [t for t in self.switch_history if now - t < self.config.detection.switch_rate_window_seconds]
                self._app_open_events.append((now, process_name, "switched"))
            else:
                self._app_open_events.append((now, process_name, "opened"))

            self.app_focus_counts[process_name] = self.app_focus_counts.get(process_name, 0) + 1
            self.app_focus_times[process_name] = self.app_focus_times.get(process_name, 0) + 1
            self.last_app = process_name

        return ActivitySnapshot(
            active_app=process_name,
            window_title=window_title,
            category=category,
            idle_seconds=idle,
            cpu_percent=cpu,
            ram_percent=ram,
            timestamp=now,
            session_uptime=now - self.session_start,
        )

    def get_recent_events(self, count: int = 20) -> list[tuple[float, str, str]]:
        return self._app_open_events[-count:]

    def get_switches_in_window(self) -> int:
        now = time.time()
        window = self.config.detection.switch_rate_window_seconds
        return sum(1 for t in self.switch_history if now - t < window)

    def get_app_focus_count(self, app: str) -> int:
        return self.app_focus_counts.get(app, 0)

    def reset_session(self):
        self.session_start = time.time()
        self.app_focus_counts.clear()
        self.app_focus_times.clear()
        self.last_app = None
        self.switch_history.clear()
        self._app_open_events.clear()
