import json
import os
from pathlib import Path
from dataclasses import dataclass, field, asdict


CONFIG_DIR = Path.home() / ".procrastination_detector"
CONFIG_FILE = CONFIG_DIR / "config.json"


@dataclass
class DetectionConfig:
    entertainment_apps: list = field(default_factory=lambda: [
        "chrome", "firefox", "edge", "opera", "brave",
        "netflix", "youtube", "twitch", "spotify", "discord",
        "steam", "epicgames", "valorant", "minecraft", "roblox",
        "twitter", "reddit", "instagram", "tiktok", "facebook",
        "calculator", "solitaire", "mspaint",
    ])
    productive_apps: list = field(default_factory=lambda: [
        "code", "vscode", "visual studio", "pycharm", "intellij",
        "sublime", "notepad++", "atom", "vim", "nvim",
        "word", "excel", "powerpoint", "outlook",
        "teams", "slack", "zoom", "teams",
        "terminal", "powershell", "cmd", "wt",
        "git", "github", "docker", "postman",
        "figma", "photoshop", "illustrator",
        "notion", "obsidian", "todoist", "trello",
    ])
    idle_threshold_seconds: int = 120
    switch_rate_window_seconds: int = 60
    max_switches_in_window: int = 8
    entertainment_session_warn_seconds: int = 300
    entertainment_session_danger_seconds: int = 900
    long_break_threshold_seconds: int = 1800
    productivity_streak_threshold_seconds: int = 600


@dataclass
class UIConfig:
    theme: str = "dark"
    show_notifications: bool = True
    show_tray_icon: bool = True
    minimize_to_tray: bool = True
    animation_speed: str = "normal"
    particle_density: str = "normal"


@dataclass
class AppConfig:
    detection: DetectionConfig = field(default_factory=DetectionConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    first_launch: bool = True
    version: str = "1.0.0"
    total_sessions: int = 0
    unlocked_achievements: list = field(default_factory=list)
    easter_eggs_found: list = field(default_factory=list)

    def save(self):
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, "w") as f:
            json.dump(asdict(self), f, indent=2)

    @classmethod
    def load(cls) -> "AppConfig":
        if CONFIG_FILE.exists():
            try:
                with open(CONFIG_FILE) as f:
                    data = json.load(f)
                det = DetectionConfig(**{k: v for k, v in data.get("detection", {}).items() if k in DetectionConfig.__dataclass_fields__})
                ui = UIConfig(**{k: v for k, v in data.get("ui", {}).items() if k in UIConfig.__dataclass_fields__})
                return cls(
                    detection=det,
                    ui=ui,
                    first_launch=data.get("first_launch", True),
                    version=data.get("version", "1.0.0"),
                    total_sessions=data.get("total_sessions", 0),
                    unlocked_achievements=data.get("unlocked_achievements", []),
                    easter_eggs_found=data.get("easter_eggs_found", []),
                )
            except Exception:
                pass
        return cls()


_config: AppConfig | None = None


def get_config() -> AppConfig:
    global _config
    if _config is None:
        _config = AppConfig.load()
    return _config


def save_config():
    if _config:
        _config.save()
