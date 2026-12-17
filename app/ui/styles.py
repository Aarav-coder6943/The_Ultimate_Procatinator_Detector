DARK_STYLE = """
QMainWindow, QWidget {
    background-color: #0a0e1a;
    color: #e0e6f0;
    font-family: "Segoe UI", "Consolas", monospace;
}

QWidget#centralWidget {
    background-color: #0a0e1a;
}

QLabel {
    color: #e0e6f0;
}

QLabel#titleLabel {
    font-size: 28px;
    font-weight: bold;
    color: #00ffcc;
    letter-spacing: 3px;
}

QLabel#subtitleLabel {
    font-size: 12px;
    color: #5a6a8a;
    letter-spacing: 2px;
}

QLabel#statusLabel {
    font-size: 18px;
    font-weight: bold;
    padding: 8px 20px;
    border-radius: 6px;
}

QLabel#scoreLabel {
    font-size: 48px;
    font-weight: bold;
    color: #00ffcc;
}

QLabel#smallLabel {
    font-size: 11px;
    color: #7a8aaa;
}

QLabel#sectionTitle {
    font-size: 13px;
    font-weight: bold;
    color: #00ffcc;
    letter-spacing: 1px;
    padding-bottom: 4px;
}

QFrame#panel {
    background-color: #111827;
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 15px;
}

QFrame#glowPanel {
    background-color: #111827;
    border: 1px solid #00ffcc33;
    border-radius: 10px;
    padding: 15px;
}

QTextEdit#eventFeed {
    background-color: #0d1117;
    border: 1px solid #1e293b;
    border-radius: 8px;
    color: #8892b0;
    font-family: "Consolas", monospace;
    font-size: 11px;
    padding: 10px;
}

QTextEdit#roastPanel {
    background-color: #0d1117;
    border: 1px solid #1e293b;
    border-radius: 8px;
    color: #ffcc00;
    font-family: "Consolas", monospace;
    font-size: 12px;
    font-style: italic;
    padding: 12px;
}

QTextEdit#evidencePanel {
    background-color: #0d1117;
    border: 1px solid #1e293b;
    border-radius: 8px;
    color: #ff6b6b;
    font-family: "Consolas", monospace;
    font-size: 11px;
    padding: 10px;
}

QPushButton {
    background-color: #1e293b;
    color: #e0e6f0;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 12px;
}

QPushButton:hover {
    background-color: #334155;
    border-color: #00ffcc;
}

QPushButton:pressed {
    background-color: #00ffcc;
    color: #0a0e1a;
}

QPushButton#focusButton {
    background-color: #00ffcc15;
    border: 2px solid #00ffcc;
    color: #00ffcc;
    font-size: 14px;
    font-weight: bold;
    padding: 12px 24px;
}

QPushButton#focusButton:hover {
    background-color: #00ffcc30;
}

QPushButton#focusButton:pressed {
    background-color: #00ffcc;
    color: #0a0e1a;
}

QPushButton#settingsButton {
    background-color: transparent;
    border: 1px solid #334155;
    font-size: 11px;
    padding: 6px 12px;
}

QProgressBar {
    background-color: #1e293b;
    border: none;
    border-radius: 4px;
    height: 8px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    border-radius: 4px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00ffcc, stop:1 #0088ff);
}

QStackedWidget {
    background-color: transparent;
}

QScrollBar:vertical {
    background-color: #0a0e1a;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background-color: #334155;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #475569;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QCheckBox {
    color: #e0e6f0;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 2px solid #334155;
    border-radius: 4px;
    background-color: #0d1117;
}

QCheckBox::indicator:checked {
    background-color: #00ffcc;
    border-color: #00ffcc;
}

QLineEdit {
    background-color: #0d1117;
    border: 1px solid #334155;
    border-radius: 6px;
    color: #e0e6f0;
    padding: 8px 12px;
    font-size: 12px;
}

QLineEdit:focus {
    border-color: #00ffcc;
}

QSpinBox, QComboBox {
    background-color: #0d1117;
    border: 1px solid #334155;
    border-radius: 6px;
    color: #e0e6f0;
    padding: 6px 10px;
    font-size: 12px;
}

QComboBox::drop-down {
    border: none;
}

QComboBox QAbstractItemView {
    background-color: #111827;
    color: #e0e6f0;
    selection-background-color: #00ffcc33;
}

QTabWidget::pane {
    border: 1px solid #1e293b;
    border-radius: 8px;
    background-color: #111827;
}

QTabBar::tab {
    background-color: #1e293b;
    color: #7a8aaa;
    padding: 10px 20px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #111827;
    color: #00ffcc;
    border-bottom: 2px solid #00ffcc;
}

QTabBar::tab:hover {
    color: #e0e6f0;
}

QSystemTrayIcon {
    background-color: transparent;
}
"""

STATUS_STYLES = {
    "PRODUCTIVE": "color: #00ffcc; background-color: #00ffcc15; border: 1px solid #00ffcc44;",
    "QUESTIONABLE": "color: #ffaa00; background-color: #ffaa0015; border: 1px solid #ffaa0044;",
    "SUSPICIOUS": "color: #ff6600; background-color: #ff660015; border: 1px solid #ff660044;",
    "ABSOLUTELY COOKED": "color: #ff3333; background-color: #ff333315; border: 1px solid #ff333344;",
}

SPIDERMAN_STYLE = """
QMainWindow, QWidget {
    background-color: #1a0000;
    color: #ff4444;
}

QLabel#titleLabel {
    font-size: 28px;
    font-weight: bold;
    color: #ff0000;
    letter-spacing: 3px;
}

QLabel#scoreLabel {
    font-size: 48px;
    font-weight: bold;
    color: #ff0000;
}

QFrame#panel, QFrame#glowPanel {
    background-color: #200000;
    border: 1px solid #ff000044;
}

QPushButton#focusButton {
    background-color: #ff000015;
    border: 2px solid #ff0000;
    color: #ff0000;
}
"""
