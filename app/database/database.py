import sqlite3
import time
import json
from pathlib import Path
from typing import Optional


DB_DIR = Path.home() / ".procrastination_detector"
DB_FILE = DB_DIR / "stats.db"


class Database:
    def __init__(self):
        DB_DIR.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(DB_FILE), check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self._create_tables()

    def _create_tables(self):
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time REAL,
                end_time REAL,
                avg_score REAL,
                peak_score REAL,
                productive_time REAL,
                entertainment_time REAL,
                total_switches INTEGER,
                events_count INTEGER
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS daily_stats (
                date TEXT PRIMARY KEY,
                productive_minutes REAL,
                entertainment_minutes REAL,
                avg_score REAL,
                peak_score,
                total_events INTEGER,
                total_switches INTEGER,
                longest_productive_streak REAL,
                longest_entertainment_streak REAL,
                achievements_count INTEGER,
                sessions_count INTEGER
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                event_type TEXT,
                app_name TEXT,
                details TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS app_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                app_name TEXT,
                category TEXT,
                focus_count INTEGER,
                total_time REAL
            )
        """)
        self.conn.commit()

    def save_session(self, session_data: dict):
        c = self.conn.cursor()
        c.execute("""
            INSERT INTO sessions (start_time, end_time, avg_score, peak_score,
                productive_time, entertainment_time, total_switches, events_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_data["start_time"],
            session_data.get("end_time", time.time()),
            session_data["avg_score"],
            session_data["peak_score"],
            session_data["productive_time"],
            session_data["entertainment_time"],
            session_data["total_switches"],
            session_data["events_count"],
        ))
        self.conn.commit()

    def save_daily_stats(self, date_str: str, stats: dict):
        c = self.conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO daily_stats
            (date, productive_minutes, entertainment_minutes, avg_score, peak_score,
             total_events, total_switches, longest_productive_streak,
             longest_entertainment_streak, achievements_count, sessions_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            date_str,
            stats.get("productive_minutes", 0),
            stats.get("entertainment_minutes", 0),
            stats.get("avg_score", 0),
            stats.get("peak_score", 0),
            stats.get("total_events", 0),
            stats.get("total_switches", 0),
            stats.get("longest_productive_streak", 0),
            stats.get("longest_entertainment_streak", 0),
            stats.get("achievements_count", 0),
            stats.get("sessions_count", 0),
        ))
        self.conn.commit()

    def save_event(self, timestamp: float, event_type: str, app_name: str, details: str = ""):
        c = self.conn.cursor()
        c.execute("""
            INSERT INTO events (timestamp, event_type, app_name, details)
            VALUES (?, ?, ?, ?)
        """, (timestamp, event_type, app_name, details))
        self.conn.commit()

    def save_app_usage(self, date_str: str, app_name: str, category: str, focus_count: int, total_time: float):
        c = self.conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO app_usage (date, app_name, category, focus_count, total_time)
            VALUES (?, ?, ?, ?, ?)
        """, (date_str, app_name, category, focus_count, total_time))
        self.conn.commit()

    def get_today_stats(self, date_str: str) -> Optional[dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM daily_stats WHERE date = ?", (date_str,))
        row = c.fetchone()
        if row:
            return {
                "date": row[0],
                "productive_minutes": row[1],
                "entertainment_minutes": row[2],
                "avg_score": row[3],
                "peak_score": row[4],
                "total_events": row[5],
                "total_switches": row[6],
                "longest_productive_streak": row[7],
                "longest_entertainment_streak": row[8],
                "achievements_count": row[9],
                "sessions_count": row[10],
            }
        return None

    def get_recent_events(self, limit: int = 100) -> list[dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT ?", (limit,))
        rows = c.fetchall()
        return [
            {"timestamp": r[1], "event_type": r[2], "app_name": r[3], "details": r[4]}
            for r in rows
        ]

    def get_app_usage_today(self, date_str: str) -> list[dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM app_usage WHERE date = ? ORDER BY total_time DESC", (date_str,))
        rows = c.fetchall()
        return [
            {"app_name": r[2], "category": r[3], "focus_count": r[4], "total_time": r[5]}
            for r in rows
        ]

    def get_weekly_stats(self) -> list[dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM daily_stats ORDER BY date DESC LIMIT 7")
        rows = c.fetchall()
        return [
            {
                "date": r[0],
                "productive_minutes": r[1],
                "entertainment_minutes": r[2],
                "avg_score": r[3],
                "peak_score": r[4],
            }
            for r in rows
        ]

    def reset_all(self):
        c = self.conn.cursor()
        c.execute("DELETE FROM sessions")
        c.execute("DELETE FROM daily_stats")
        c.execute("DELETE FROM events")
        c.execute("DELETE FROM app_usage")
        self.conn.commit()

    def close(self):
        self.conn.close()
