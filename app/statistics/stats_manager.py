import time
from datetime import datetime
from typing import Optional

from ..database.database import Database


class StatsManager:
    def __init__(self, db: Database):
        self.db = db
        self.session_start = time.time()
        self.productive_time = 0
        self.entertainment_time = 0
        self.unknown_time = 0
        self.total_switches = 0
        self.events_count = 0
        self.achievements_count = 0
        self.last_category = "unknown"
        self.last_category_time = time.time()
        self.longest_productive_streak = 0
        self.longest_entertainment_streak = 0
        self.current_productive_streak = 0
        self.current_entertainment_streak = 0
        self.suspicious_events = 0

    def update(self, category: str, dt: float = 2.0):
        now = time.time()
        elapsed = now - self.last_category_time

        if category == "productive":
            self.productive_time += elapsed / 60
            self.current_productive_streak += elapsed / 60
            self.current_entertainment_streak = 0
            if self.current_productive_streak > self.longest_productive_streak:
                self.longest_productive_streak = self.current_productive_streak
        elif category == "entertainment":
            self.entertainment_time += elapsed / 60
            self.current_entertainment_streak += elapsed / 60
            self.current_productive_streak = 0
            if self.current_entertainment_streak > self.longest_entertainment_streak:
                self.longest_entertainment_streak = self.current_entertainment_streak
        else:
            self.unknown_time += elapsed / 60

        self.last_category = category
        self.last_category_time = now

    def record_event(self, event_type: str, app_name: str, details: str = ""):
        self.events_count += 1
        if event_type in ("suspicious", "rapid_switching", "extended_entertainment"):
            self.suspicious_events += 1
        self.db.save_event(time.time(), event_type, app_name, details)

    def record_switch(self):
        self.total_switches += 1

    def save_daily(self):
        today = datetime.now().strftime("%Y-%m-%d")
        avg_score = 0
        stats = self.db.get_today_stats(today)
        if stats:
            avg_score = stats["avg_score"]

        self.db.save_daily_stats(today, {
            "productive_minutes": self.productive_time,
            "entertainment_minutes": self.entertainment_time,
            "avg_score": avg_score,
            "peak_score": 0,
            "total_events": self.events_count,
            "total_switches": self.total_switches,
            "longest_productive_streak": self.longest_productive_streak,
            "longest_entertainment_streak": self.longest_entertainment_streak,
            "achievements_count": self.achievements_count,
            "sessions_count": 1,
        })

    def save_session(self, score_data: dict):
        self.db.save_session({
            "start_time": self.session_start,
            "end_time": time.time(),
            "avg_score": score_data.get("avg_score", 0),
            "peak_score": score_data.get("peak_score", 0),
            "productive_time": self.productive_time,
            "entertainment_time": self.entertainment_time,
            "total_switches": self.total_switches,
            "events_count": self.events_count,
        })

    def get_session_summary(self) -> dict:
        return {
            "productive_time": self.productive_time,
            "entertainment_time": self.entertainment_time,
            "total_switches": self.total_switches,
            "events_count": self.events_count,
            "suspicious_events": self.suspicious_events,
            "longest_productive_streak": self.longest_productive_streak,
            "longest_entertainment_streak": self.longest_entertainment_streak,
        }

    def reset(self):
        self.productive_time = 0
        self.entertainment_time = 0
        self.unknown_time = 0
        self.total_switches = 0
        self.events_count = 0
        self.achievements_count = 0
        self.longest_productive_streak = 0
        self.longest_entertainment_streak = 0
        self.current_productive_streak = 0
        self.current_entertainment_streak = 0
        self.suspicious_events = 0
        self.session_start = time.time()
        self.last_category_time = time.time()
