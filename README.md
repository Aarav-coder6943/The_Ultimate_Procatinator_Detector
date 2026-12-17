# The Ultimate Procatinator Detector

A desktop procrastination monitor that tracks your active windows, scores how procrastinatory your activity is, roasts you for it, and keeps stats and achievements over time.

## Features

- **Active-window tracking** — monitors which application has focus (psutil / pywin32)
- **Procrastination scoring** — categorises apps and scores your browsing/work patterns
- **Roasts** — the app talks back when your score climbs
- **Achievements & stats** — progress tracked in a local SQLite database
- **Dashboard** — PySide6 UI with live stats

## Tech Stack

Python 3.10+, PySide6, psutil, pywin32 (Windows)

## Getting Started

```bat
setup.bat
```

This creates a virtual environment and installs PySide6, psutil and pywin32.

Then launch:

```bat
run.bat
```

(`setup.bat` / `run.bat` — entry point is `run.py` → `app/main.py`.)

## Project Layout

```
The_Ultimate_Procatinator_Detector/
├── run.py              # Entry point
├── setup.bat           # One-time environment setup
├── run.bat             # Launch
├── requirements.txt
└── app/
    ├── main.py         # App bootstrap
    ├── ...             # tracking, scoring, UI modules
```

## How it works

```mermaid
graph LR
    W["Active window tracker<br/>psutil / pywin32"] --> S["Procrastination scorer<br/>app categories + browsing patterns"]
    S --> R["Roast engine"]
    S --> DB[("SQLite<br/>stats & achievements")]
    S --> UI["PySide6 dashboard<br/>live score, toasts, roasts"]
    R --> UI
    DB --> UI
```

## Notes

- **Windows only** (relies on win32 APIs for window titles).
- The tracker stores its database locally; nothing leaves your machine.

---

**About the author:** I'm Aarav, a 15-year-old developer, and this project is one of my self-taught experiments. Found a bug or have an idea? Open an issue — I'd love to hear it.