from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QSpinBox, QScrollArea, QFrame, QTextEdit,
    QMessageBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class SettingsPage(QWidget):
    settings_changed = Signal()

    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self._setup_ui()

    def _setup_ui(self):
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("SETTINGS")
        title.setObjectName("titleLabel")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        layout.addWidget(title)

        det_section = QLabel("DETECTION THRESHOLDS")
        det_section.setObjectName("sectionTitle")
        layout.addWidget(det_section)

        det_frame = QFrame()
        det_frame.setObjectName("panel")
        det_layout = QVBoxLayout(det_frame)
        det_layout.setSpacing(12)

        self.idle_spin = self._add_spin_row(
            det_layout, "Idle Threshold (seconds)",
            self.config.detection.idle_threshold_seconds, 30, 600
        )
        self.switch_spin = self._add_spin_row(
            det_layout, "Max Switches in Window",
            self.config.detection.max_switches_in_window, 2, 30
        )
        self.ent_warn_spin = self._add_spin_row(
            det_layout, "Entertainment Warn (seconds)",
            self.config.detection.entertainment_session_warn_seconds, 60, 1800
        )
        self.ent_danger_spin = self._add_spin_row(
            det_layout, "Entertainment Danger (seconds)",
            self.config.detection.entertainment_session_danger_seconds, 120, 3600
        )

        layout.addWidget(det_frame)

        ui_section = QLabel("UI SETTINGS")
        ui_section.setObjectName("sectionTitle")
        layout.addWidget(ui_section)

        ui_frame = QFrame()
        ui_frame.setObjectName("panel")
        ui_layout = QVBoxLayout(ui_frame)
        ui_layout.setSpacing(12)

        self.notif_check = QCheckBox("Show Toast Notifications")
        self.notif_check.setChecked(self.config.ui.show_notifications)
        ui_layout.addWidget(self.notif_check)

        self.tray_check = QCheckBox("Show System Tray Icon")
        self.tray_check.setChecked(self.config.ui.show_tray_icon)
        ui_layout.addWidget(self.tray_check)

        self.minimize_check = QCheckBox("Minimize to System Tray")
        self.minimize_check.setChecked(self.config.ui.minimize_to_tray)
        ui_layout.addWidget(self.minimize_check)

        layout.addWidget(ui_frame)

        apps_section = QLabel("APP CATEGORIES")
        apps_section.setObjectName("sectionTitle")
        layout.addWidget(apps_section)

        apps_frame = QFrame()
        apps_frame.setObjectName("panel")
        apps_layout = QVBoxLayout(apps_frame)

        apps_layout.addWidget(QLabel("Entertainment Apps (comma-separated):"))
        self.entertainment_edit = QLineEdit()
        self.entertainment_edit.setText(", ".join(self.config.detection.entertainment_apps))
        apps_layout.addWidget(self.entertainment_edit)

        apps_layout.addWidget(QLabel("Productive Apps (comma-separated):"))
        self.productive_edit = QLineEdit()
        self.productive_edit.setText(", ".join(self.config.detection.productive_apps))
        apps_layout.addWidget(self.productive_edit)

        layout.addWidget(apps_frame)

        actions_section = QLabel("ACTIONS")
        actions_section.setObjectName("sectionTitle")
        layout.addWidget(actions_section)

        actions_frame = QFrame()
        actions_frame.setObjectName("panel")
        actions_layout = QHBoxLayout(actions_frame)

        save_btn = QPushButton("SAVE SETTINGS")
        save_btn.clicked.connect(self._save)
        actions_layout.addWidget(save_btn)

        reset_btn = QPushButton("RESET ALL DATA")
        reset_btn.setStyleSheet("QPushButton { color: #ff3333; border-color: #ff333344; }")
        reset_btn.clicked.connect(self._reset_data)
        actions_layout.addWidget(reset_btn)

        layout.addWidget(actions_frame)

        layout.addStretch()

        scroll.setWidget(content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _add_spin_row(self, layout, label_text, value, min_val, max_val) -> QSpinBox:
        row = QHBoxLayout()
        label = QLabel(label_text)
        label.setStyleSheet("font-size: 12px;")
        row.addWidget(label)
        row.addStretch()
        spin = QSpinBox()
        spin.setRange(min_val, max_val)
        spin.setValue(value)
        spin.setFixedWidth(100)
        row.addWidget(spin)
        layout.addLayout(row)
        return spin

    def _save(self):
        self.config.detection.idle_threshold_seconds = self.idle_spin.value()
        self.config.detection.max_switches_in_window = self.switch_spin.value()
        self.config.detection.entertainment_session_warn_seconds = self.ent_warn_spin.value()
        self.config.detection.entertainment_session_danger_seconds = self.ent_danger_spin.value()
        self.config.ui.show_notifications = self.notif_check.isChecked()
        self.config.ui.show_tray_icon = self.tray_check.isChecked()
        self.config.ui.minimize_to_tray = self.minimize_check.isChecked()
        self.config.detection.entertainment_apps = [
            a.strip() for a in self.entertainment_edit.text().split(",") if a.strip()
        ]
        self.config.detection.productive_apps = [
            a.strip() for a in self.productive_edit.text().split(",") if a.strip()
        ]
        self.config.save()
        self.settings_changed.emit()

    def _reset_data(self):
        reply = QMessageBox.question(
            self,
            "Reset All Data",
            "This will delete all statistics and history. Are you sure?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            from ..database.database import Database
            db = Database()
            db.reset_all()
            db.close()
            QMessageBox.information(self, "Reset Complete", "All data has been reset.")
