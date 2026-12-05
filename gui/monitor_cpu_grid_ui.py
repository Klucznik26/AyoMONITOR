"""Qt Quick CPU overview, with a matching QWidget fallback."""
import logging
import os
import re

from PySide6.QtCore import QSize, Qt, QUrl, QRectF, QPointF
from PySide6.QtGui import QColor, QPalette, QPainter, QPen, QPainterPath
from PySide6.QtWidgets import (QApplication, QListView, QStyledItemDelegate,
                               QVBoxLayout, QWidget, QSizePolicy)

from core.monitor_paths import resource_path
from gui.monitor_cpu_grid_model import CpuGridModel, grid_columns


def _color(value, palette, fallback):
    if value.startswith("palette("):
        roles = {"window": QPalette.Window, "base": QPalette.Base,
                 "text": QPalette.Text, "mid": QPalette.Mid,
                 "button": QPalette.Button}
        return palette.color(roles.get(value[8:-1], fallback))
    match = re.fullmatch(r"rgba\(\s*(\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\s*\)", value)
    if match:
        r, g, b, a = match.groups()
        alpha = float(a)
        return QColor(int(r), int(g), int(b), round(alpha * 255 if alpha <= 1 else alpha))
    result = QColor(value)
    return result if result.isValid() else palette.color(fallback)


def theme_colors(theme, palette):
    keys = {"background": ("bg_panel_alt", QPalette.Window),
            "tile": ("bg_panel", QPalette.Base),
            "border": ("border", QPalette.Mid),
            "text": ("text", QPalette.Text),
            "muted": ("text_muted", QPalette.Text),
            "accent": ("accent", QPalette.Highlight)}
    colors = {key: _color(theme.get(source, ""), palette, role)
              for key, (source, role) in keys.items()}
    track = QColor(colors["text"])
    track.setAlpha(42)
    colors["track"] = track
    # Keep distinct load bands in every theme, including orange-accent themes.
    light = colors["tile"].lightnessF() > 0.55
    colors["loadLow"] = QColor("#087a4d" if light else "#39e69d")
    colors["loadMedium"] = QColor("#a65c00" if light else "#ffc05a")
    colors["loadHigh"] = QColor("#c52836" if light else "#ff6469")
    return colors


def load_color(usage, colors):
    return colors["loadHigh" if usage >= 85 else
                  "loadMedium" if usage >= 50 else "loadLow"]


class CpuTileDelegate(QStyledItemDelegate):
    def __init__(self, parent):
        super().__init__(parent)
        self.colors = theme_colors({}, parent.palette())

    def paint(self, painter, option, index):
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        r = QRectF(option.rect).adjusted(2, 2, -2, -2)
        c = self.colors
        usage = index.data(CpuGridModel.UsageRole)
        painter.setPen(QPen(c["loadHigh"] if usage >= 85 else c["border"], 1))
        painter.setBrush(c["tile"])
        painter.drawRoundedRect(r, 8, 8)
        font = painter.font()
        font.setPixelSize(10)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(c["text"])
        painter.drawText(QRectF(r.x(), r.y()+3, r.width(), 12), Qt.AlignCenter,
                         index.data(CpuGridModel.CpuRole))

        loads = index.data(CpuGridModel.ThreadUsagesRole)
        if loads:
            meter_width = min(max(1.0, r.width()-10), len(loads)*24)
            gap = 4
            column = max(1.0, (meter_width-gap*(len(loads)-1))/len(loads))
            left = r.center().x()-meter_width/2
            top = r.y()+16
            height = max(1.0, r.height()-32)
            segments = 8
            pitch = height/segments
            line = min(1.35, pitch*.30)
            rise = pitch*.55
            inset = min(line/2+.5, column/3)

            def stroke(path, color):
                pen = QPen(color)
                pen.setWidthF(line)
                pen.setCapStyle(Qt.RoundCap)
                pen.setJoinStyle(Qt.RoundJoin)
                painter.setPen(pen)
                painter.setBrush(Qt.NoBrush)
                painter.drawPath(path)

            for n, load in enumerate(loads):
                x = left+n*(column+gap)
                if load < 0:
                    painter.setPen(c["muted"])
                    painter.drawText(QRectF(x, top, column, height), Qt.AlignCenter, "—")
                    continue
                for j in range(segments):
                    y = top+height-(j+.5)*pitch
                    path = QPainterPath(QPointF(x+inset, y+rise/2))
                    path.lineTo(x+column/2, y-rise/2)
                    path.lineTo(x+column-inset, y+rise/2)
                    stroke(path, c["track"])
                    fraction = max(0, min(1, load*segments/100-j))
                    if fraction:
                        color = QColor(c["loadLow" if j < 4 else "loadMedium" if j < 6 else "loadHigh"])
                        color.setAlphaF(fraction)
                        stroke(path, color)

        value = f"{usage}%" if usage >= 0 else "—"
        font.setPixelSize(12)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(c["text"])
        painter.drawText(QRectF(r.x(), r.bottom()-17, r.width(), 14), Qt.AlignCenter, value)
        painter.restore()


class CpuWidgetGrid(QListView):
    def __init__(self, model, parent):
        super().__init__(parent)
        self.setModel(model)
        self.setViewMode(QListView.IconMode)
        self.setFlow(QListView.LeftToRight)
        self.setWrapping(True)
        self.setResizeMode(QListView.Adjust)
        self.setMovement(QListView.Static)
        self.setUniformItemSizes(True)
        self.setSelectionMode(QListView.NoSelection)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QListView.ScrollPerPixel)
        self.setFrameShape(QListView.NoFrame)
        self.setItemDelegate(CpuTileDelegate(self))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        width = self.viewport().width()
        columns = grid_columns(self.model().rowCount(), width, self.model().minimumCellWidth)
        self.setGridSize(QSize(max(1, width // columns),
                               max(70, min(90, self.viewport().height() // 2))))


class CpuGridUI(QWidget):
    def __init__(self, cpu_info, strings, parent=None):
        super().__init__(parent)
        self.model = CpuGridModel(cpu_info, strings, self)
        self.setMinimumHeight(144)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.quick = None
        self.fallback = None
        self.backend = "widgets"
        mode = os.environ.get("AYOMONITOR_QTQUICK", "auto")
        platform = QApplication.platformName()
        if mode != "0" and (mode == "1" or platform not in ("offscreen", "minimal")):
            self._create_quick()
        if self.quick is None:
            self.fallback = CpuWidgetGrid(self.model, self)
            self.layout.addWidget(self.fallback)

    def _create_quick(self):
        widget = None
        try:
            from PySide6.QtQuickWidgets import QQuickWidget
            widget = QQuickWidget(self)
            widget.setResizeMode(QQuickWidget.SizeRootObjectToView)
            widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            widget.rootContext().setContextProperty("cpuModel", self.model)
            widget.setSource(QUrl.fromLocalFile(resource_path("gui", "qml", "CpuGrid.qml")))
            if widget.status() != QQuickWidget.Ready or widget.rootObject() is None:
                raise RuntimeError("; ".join(error.toString() for error in widget.errors()))
            self.quick = widget
            self.layout.addWidget(widget)
            self.backend = "qtquick"
        except Exception as exc:
            logging.warning("CPU Qt Quick view unavailable, using widgets: %s", exc)
            if widget is not None:
                widget.hide()
                widget.deleteLater()

    def apply_theme(self, theme):
        colors = theme_colors(theme, self.palette())
        if self.quick is not None:
            self.quick.setClearColor(colors["background"])
            self.quick.rootObject().setProperty("colors", colors)
        if self.fallback is not None:
            self.fallback.itemDelegate().colors = colors
            self.fallback.setStyleSheet(
                "QListView { border: none; background: " +
                colors["background"].name() + "; }")
            self.fallback.viewport().update()

    def update_texts(self, strings):
        self.model.update_texts(strings)

    def update_stats(self, cpu_percents, cpu_ids=None):
        self.model.update_usage(cpu_percents, cpu_ids)
