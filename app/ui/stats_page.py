from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QPainter, QColor, QPen
import math


class BarChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.labels = []
        self.colors = []
        self.setMinimumHeight(150)

    def set_data(self, data: list[float], labels: list[str], colors: list[str]):
        self.data = data
        self.labels = labels
        self.colors = colors
        self.update()

    def paintEvent(self, event):
        if not self.data:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        margin = 40
        chart_w = w - margin * 2
        chart_h = h - margin * 2

        max_val = max(self.data) if self.data else 1
        if max_val == 0:
            max_val = 1

        bar_width = max(20, min(50, chart_w // max(len(self.data), 1) - 10))

        painter.setPen(QPen(QColor("#1e293b"), 1))
        for i in range(5):
            y = margin + chart_h * (1 - i / 4)
            painter.drawLine(margin, int(y), w - margin, int(y))
            val = int(max_val * i / 4)
            painter.setPen(QColor("#5a6a8a"))
            painter.drawText(5, int(y + 4), str(val))
            painter.setPen(QPen(QColor("#1e293b"), 1))

        for i, (val, label, color) in enumerate(zip(self.data, self.labels, self.colors)):
            bar_h = (val / max_val) * chart_h
            x = margin + i * (bar_width + 10)
            y = margin + chart_h - bar_h

            c = QColor(color)
            painter.setBrush(c)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(int(x), int(y), bar_width, int(bar_h), 4, 4)

            painter.setPen(QColor("#7a8aaa"))
            painter.setFont(QFont("Consolas", 8))
            painter.drawText(int(x), margin + chart_h + 15, label[:6])

        painter.end()


class DonutChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.segments = []
        self.setMinimumHeight(120)

    def set_data(self, segments: list[tuple[float, str, str]]):
        self.segments = segments
        self.update()

    def paintEvent(self, event):
        if not self.segments:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        size = min(w, h) - 20
        x = (w - size) / 2
        y = (h - size) / 2

        total = sum(s[0] for s in self.segments)
        if total == 0:
            total = 1

        start_angle = 0
        for val, color, label in self.segments:
            span = int(val / total * 360 * 16)
            painter.setBrush(QColor(color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPie(int(x), int(y), size, size, start_angle, span)
            start_angle += span

        inner_size = size * 0.55
        inner_x = x + (size - inner_size) / 2
        inner_y = y + (size - inner_size) / 2
        painter.setBrush(QColor("#111827"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(int(inner_x), int(inner_y), int(inner_size), int(inner_size))

        painter.setPen(QColor("#e0e6f0"))
        painter.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        painter.drawText(
            int(x), int(y), size, size,
            Qt.AlignmentFlag.AlignCenter,
            f"{total:.0f}min"
        )

        legend_x = w - 100
        legend_y = 20
        for val, color, label in self.segments:
            painter.setBrush(QColor(color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(legend_x, legend_y, 10, 10, 2, 2)
            painter.setPen(QColor("#7a8aaa"))
            painter.setFont(QFont("Consolas", 9))
            pct = (val / total) * 100 if total > 0 else 0
            painter.drawText(legend_x + 15, legend_y + 9, f"{label} {pct:.0f}%")
            legend_y += 22

        painter.end()


class StatsPage(QWidget):
    def __init__(self, stats_manager, db, parent=None):
        super().__init__(parent)
        self.stats = stats_manager
        self.db = db
        self._setup_ui()
        self._refresh_timer = QTimer()
        self._refresh_timer.timeout.connect(self.refresh)
        self._refresh_timer.start(5000)

    def _setup_ui(self):
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        self.layout = QVBoxLayout(content)
        self.layout.setSpacing(16)
        self.layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("STATISTICS")
        title.setObjectName("titleLabel")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        self.layout.addWidget(title)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        self.metric_productive = self._create_metric_card("PRODUCTIVE TIME", "0m", "#00ffcc")
        self.metric_procrastination = self._create_metric_card("PROCRASTINATION TIME", "0m", "#ff3333")
        self.metric_avg_score = self._create_metric_card("AVG SCORE", "0", "#ffaa00")
        self.metric_peak_score = self._create_metric_card("PEAK SCORE", "0", "#ff6600")

        for card in [self.metric_productive, self.metric_procrastination,
                     self.metric_avg_score, self.metric_peak_score]:
            top_row.addWidget(card)

        self.layout.addLayout(top_row)

        mid_row = QHBoxLayout()
        mid_row.setSpacing(12)

        self.metric_switches = self._create_metric_card("TOTAL SWITCHES", "0", "#0088ff")
        self.metric_distractions = self._create_metric_card("DISTRACTIONS", "0", "#ff44ff")
        self.metric_longest_prod = self._create_metric_card("LONGEST PRODUCTIVE", "0m", "#00ffcc")
        self.metric_longest_ent = self._create_metric_card("LONGEST PROCRASTINATION", "0m", "#ff3333")

        for card in [self.metric_switches, self.metric_distractions,
                     self.metric_longest_prod, self.metric_longest_ent]:
            mid_row.addWidget(card)

        self.layout.addLayout(mid_row)

        charts_row = QHBoxLayout()
        charts_row.setSpacing(12)

        prod_chart_frame = QFrame()
        prod_chart_frame.setObjectName("panel")
        prod_chart_layout = QVBoxLayout(prod_chart_frame)
        prod_chart_label = QLabel("TIME DISTRIBUTION")
        prod_chart_label.setObjectName("sectionTitle")
        prod_chart_layout.addWidget(prod_chart_label)

        self.donut_chart = DonutChartWidget()
        prod_chart_layout.addWidget(self.donut_chart)
        charts_row.addWidget(prod_chart_frame, 1)

        app_chart_frame = QFrame()
        app_chart_frame.setObjectName("panel")
        app_chart_layout = QVBoxLayout(app_chart_frame)
        app_chart_label = QLabel("TOP APPLICATIONS")
        app_chart_label.setObjectName("sectionTitle")
        app_chart_layout.addWidget(app_chart_label)

        self.bar_chart = BarChartWidget()
        app_chart_layout.addWidget(self.bar_chart)
        charts_row.addWidget(app_chart_frame, 1)

        self.layout.addLayout(charts_row)

        events_frame = QFrame()
        events_frame.setObjectName("panel")
        events_layout = QVBoxLayout(events_frame)
        events_label = QLabel("RECENT EVENTS")
        events_label.setObjectName("sectionTitle")
        events_layout.addWidget(events_label)

        self.events_list = QLabel("No events recorded yet.")
        self.events_list.setStyleSheet("font-size: 11px; color: #8892b0; padding: 10px;")
        self.events_list.setWordWrap(True)
        events_layout.addWidget(self.events_list)
        self.layout.addWidget(events_frame)

        self.layout.addStretch()

        scroll.setWidget(content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _create_metric_card(self, title, value, color) -> QFrame:
        frame = QFrame()
        frame.setObjectName("panel")
        layout = QVBoxLayout(frame)
        layout.setSpacing(4)

        t = QLabel(title)
        t.setObjectName("smallLabel")
        t.setStyleSheet(f"color: {color}; font-size: 10px; letter-spacing: 1px;")

        v = QLabel(value)
        v.setFont(QFont("Consolas", 20, QFont.Weight.Bold))
        v.setStyleSheet(f"color: {color};")

        layout.addWidget(t)
        layout.addWidget(v)

        frame._value_label = v
        return frame

    def refresh(self):
        summary = self.stats.get_session_summary()

        prod_m = summary["productive_time"]
        ent_m = summary["entertainment_time"]

        self.metric_productive._value_label.setText(f"{prod_m:.0f}m")
        self.metric_procrastination._value_label.setText(f"{ent_m:.0f}m")
        self.metric_avg_score._value_label.setText(f"{summary['total_events']}")
        self.metric_peak_score._value_label.setText(f"{summary['total_switches']}")
        self.metric_switches._value_label.setText(str(summary["total_switches"]))
        self.metric_distractions._value_label.setText(str(summary["suspicious_events"]))
        self.metric_longest_prod._value_label.setText(f"{summary['longest_productive_streak']:.0f}m")
        self.metric_longest_ent._value_label.setText(f"{summary['longest_entertainment_streak']:.0f}m")

        self.donut_chart.set_data([
            (prod_m, "#00ffcc", "Productive"),
            (ent_m, "#ff3333", "Procrastination"),
            (max(0, 60 - prod_m - ent_m), "#334155", "Other"),
        ])

        app_counts = {}
        for app, count in self.stats.db.conn.execute(
            "SELECT app_name, COUNT(*) FROM events WHERE app_name != 'unknown' GROUP BY app_name ORDER BY COUNT(*) DESC LIMIT 8"
        ).fetchall():
            app_counts[app] = count

        if app_counts:
            apps = list(app_counts.keys())[:6]
            counts = [app_counts[a] for a in apps]
            colors = ["#00ffcc", "#0088ff", "#ff6b6b", "#ffaa00", "#ff44ff", "#00ccff"]
            self.bar_chart.set_data(counts, apps, colors[:len(apps)])

        events = self.db.get_recent_events(8)
        if events:
            lines = []
            for e in events:
                ts = __import__("datetime").datetime.fromtimestamp(e["timestamp"]).strftime("%H:%M:%S")
                lines.append(f"• {ts} — {e['event_type']}: {e['app_name']}")
            self.events_list.setText("\n".join(lines))
