"""Qt Quick history charts with a lightweight QWidget fallback."""
import logging
import os

from PySide6.QtCore import Qt, QUrl, QRectF, QPointF
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget, QSizePolicy

from core.monitor_history import MonitorHistory
from core.monitor_paths import resource_path
from gui.monitor_cpu_grid_ui import theme_colors


def history_colors(theme, palette):
    colors = theme_colors(theme, palette)
    light = colors["tile"].lightnessF() > .55
    colors["cpu"] = QColor("#087a4d" if light else "#39e69d")
    colors["gpu"] = QColor("#126a99" if light else "#55b9ee")
    colors["temperature"] = QColor("#a65c00" if light else "#efad58")
    colors["ram"] = QColor("#6943b2" if light else "#b69cf5")
    return colors


class HistoryFallback(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.rows = []
        self.colors = history_colors({}, self.palette())

    def paintEvent(self, _event):
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            colors = self.colors
            row_h = (self.height()-16)/4
            if row_h < 25:
                return
            font = p.font()
            font.setPixelSize(11)
            for i, row in enumerate(self.rows):
                y = i*row_h
                color = colors[MonitorHistory.KEYS[i]]
                p.setFont(font)
                p.setPen(colors["text"])
                p.drawText(QRectF(2, y, self.width()-4, 17), Qt.AlignLeft | Qt.AlignVCenter, row["label"])
                p.setPen(color)
                p.drawText(QRectF(2, y, self.width()-4, 17), Qt.AlignRight | Qt.AlignVCenter, row["value"])
                r = QRectF(2, y+20, max(1, self.width()-36), row_h-25)
                p.setPen(QPen(colors["track"], 1))
                for n in range(3):
                    gy = r.top()+r.height()*n/2
                    p.drawLine(QPointF(r.left(), gy), QPointF(r.right(), gy))
                p.setPen(colors["muted"])
                small = p.font()
                small.setPixelSize(9)
                p.setFont(small)
                p.drawText(QRectF(r.right()+2, r.top()-4, 32, 12), Qt.AlignRight, row["top"])
                p.drawText(QRectF(r.right()+2, r.bottom()-8, 32, 12), Qt.AlignRight, row["bottom"])
                segments = [[]]
                for point in row["points"]:
                    if point["y"] < 0:
                        if segments[-1]:
                            segments.append([])
                    else:
                        segments[-1].append(QPointF(r.x()+point["x"]*r.width(),
                                                   r.bottom()-point["y"]*r.height()))
                p.save()
                p.setClipRect(r.adjusted(-1, -1, 1, 1))
                for segment in segments:
                    if not segment:
                        continue
                    line = QPainterPath(segment[0])
                    for point in segment[1:]:
                        line.lineTo(point)
                    fill = QPainterPath(line)
                    fill.lineTo(segment[-1].x(), r.bottom())
                    fill.lineTo(segment[0].x(), r.bottom())
                    fill.closeSubpath()
                    tint = QColor(color)
                    tint.setAlpha(30)
                    p.fillPath(fill, tint)
                    pen = QPen(color, 1.4)
                    pen.setCapStyle(Qt.RoundCap)
                    pen.setJoinStyle(Qt.RoundJoin)
                    p.setPen(pen)
                    if len(segment) == 1:
                        p.drawPoint(segment[0])
                    else:
                        p.drawPath(line)
                p.restore()
            p.setFont(font)
            p.setPen(colors["muted"])
            p.drawText(QRectF(2, self.height()-14, self.width()-36, 14), Qt.AlignLeft, "−60 s")
            p.drawText(QRectF(2, self.height()-14, self.width()-36, 14), Qt.AlignRight, "0 s")
        finally:
            p.end()


class HistoryUI(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumHeight(190)
        self.history = MonitorHistory()
        self.labels = {"cpu": "CPU", "gpu": "GPU", "temperature": "CPU °C", "ram": "RAM"}
        self.colors = history_colors({}, self.palette())
        self.quick = None
        self.fallback = None
        self.backend = "widgets"
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        mode = os.environ.get("AYOMONITOR_QTQUICK", "auto")
        if mode != "0" and (mode == "1" or QApplication.platformName() not in ("offscreen", "minimal")):
            widget = None
            try:
                from PySide6.QtQuickWidgets import QQuickWidget
                widget = QQuickWidget(self)
                widget.setResizeMode(QQuickWidget.SizeRootObjectToView)
                widget.setClearColor(self.colors["tile"])
                widget.setSource(QUrl.fromLocalFile(resource_path("gui", "qml", "HistoryPanel.qml")))
                if widget.status() != QQuickWidget.Ready or widget.rootObject() is None:
                    raise RuntimeError("; ".join(e.toString() for e in widget.errors()))
                self.quick = widget
                self.backend = "qtquick"
                layout.addWidget(widget)
            except Exception as exc:
                logging.warning("History Qt Quick unavailable, using widgets: %s", exc)
                if widget is not None:
                    widget.hide()
                    widget.deleteLater()
        if self.quick is None:
            self.fallback = HistoryFallback(self)
            layout.addWidget(self.fallback)
        self._refresh()

    def _refresh(self):
        rows = self.history.snapshot(self.labels)
        if self.quick is not None:
            root = self.quick.rootObject()
            root.setProperty("rows", rows)
            root.setProperty("colors", self.colors)
        else:
            self.fallback.rows = rows
            self.fallback.colors = self.colors
            self.fallback.update()

    def set_history(self, history):
        self.history = history
        self._refresh()

    def refresh_history(self):
        self._refresh()

    def update_stats(self, view, gpu_mode):
        self.history.append(view, gpu_mode)
        self._refresh()

    def update_texts(self, strings):
        self.labels["temperature"] = strings.get("cpu_temp", "CPU °C")
        self.labels["cpu"] = strings.get("cpu", "CPU")
        self.labels["gpu"] = strings.get("gpu", "GPU")
        self.labels["ram"] = strings.get("ram", "RAM")
        self._refresh()

    def apply_theme(self, theme):
        self.colors = history_colors(theme, self.palette())
        if self.quick is not None:
            self.quick.setClearColor(self.colors["tile"])
        self._refresh()
