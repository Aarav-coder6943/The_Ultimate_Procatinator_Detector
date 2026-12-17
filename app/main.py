import sys
import os
import time
import subprocess

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

from .config.settings import get_config
from .ui.splash_screen import SplashScreen
from .ui.main_window import MainWindow


def check_easter_eggs():
    args = sys.argv[1:]
    if "/activate_spiderman_protocol" in args:
        print("🕷️  SPIDERMAN PROTOCOL ACTIVATED")
        print("   The dashboard is now monitoring threats in your vicinity.")
        config = get_config()
        if "spiderman" not in config.easter_eggs_found:
            config.easter_eggs_found.append("spiderman")
            config.save()
    if "/matrix" in args:
        print("💊 Wake up, Neo...")
        config = get_config()
        if "matrix" not in config.easter_eggs_found:
            config.easter_eggs_found.append("matrix")
            config.save()
    if "/konami" in args:
        print("⬆️ ⬆️ ⬇️ ⬇️ ← → ← → B A - You found the Konami code!")
        config = get_config()
        if "konami" not in config.easter_eggs_found:
            config.easter_eggs_found.append("konami")
            config.save()


def main():
    check_easter_eggs()

    app = QApplication(sys.argv)
    app.setApplicationName("The Ultimate Procrastination Detector")
    app.setOrganizationName("ProcrastinationTech")
    app.setApplicationVersion("1.0.0")

    font = QFont("Segoe UI", 10)
    app.setFont(font)

    splash = SplashScreen()
    splash.show()

    config = get_config()

    def on_splash_done():
        global window
        window = MainWindow(splash)
        window.show()

        if config.first_launch:
            config.first_launch = False
            config.save()
            window.dashboard.add_event("Welcome! First launch detected.", "#00ffcc")
            window.dashboard.set_roast(window.roast_engine.get_roast("first_launch"))

    splash.start_animation(on_splash_done)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
