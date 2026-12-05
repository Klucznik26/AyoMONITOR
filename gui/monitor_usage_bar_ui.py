"""Semantic capacity/load bar, independent of application accent colors."""
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPalette, QPen
from PySide6.QtWidgets import QProgressBar

from gui.monitor_cpu_grid_ui import _color


# Positions describe the entire 0–100% range, not the current filled length.
# Thus low readings never show the warning or critical end of the gradient.
USAGE_STOPS = (
    (0.0, "#35A681"),
    (0.50, "#52D4A0"),
    (0.60, "#80D78A"),
    (0.70, "#D2CC62"),
    (0.80, "#F2B34F"),
    (0.90, "#F17D55"),
    (1.0, "#E96270"),
)


class UsageBarUI(QProgressBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setRange(0, 100)
        self.setTextVisible(True)
        self.setFixedHeight(14)
        self._theme = {}

    def apply_theme(self, theme):
        self._theme = dict(theme or {})
        self.update()

    def _colors(self):
        palette = self.palette()
        return (
            _color(self._theme.get("progress_bg", self._theme.get("field_bg", "")),
                   palette, QPalette.ColorRole.Base),
            _color(self._theme.get("border", ""), palette, QPalette.ColorRole.Mid),
            _color(self._theme.get("text", ""), palette, QPalette.ColorRole.Text),
        )

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            track, border, ink = self._colors()
            outer = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
            if outer.width() <= 2 or outer.height() <= 2:
                return
            radius = min(6.0, outer.height() / 2)
            painter.setPen(QPen(border, 1))
            painter.setBrush(track)
            painter.drawRoundedRect(outer, radius, radius)

            inner = outer.adjusted(1, 1, -1, -1)
            span = self.maximum() - self.minimum()
            fraction = (max(0.0, min(1.0, (self.value() - self.minimum()) / span))
                        if span > 0 else 0.0)
            fill = QPainterPath()
            if fraction > 0:
                filled = QRectF(inner.x(), inner.y(), inner.width() * fraction, inner.height())
                corner = min(5.0, filled.width() / 2, filled.height() / 2)
                fill.addRoundedRect(filled, corner, corner)
                gradient = QLinearGradient(inner.topLeft(), inner.topRight())
                for position, color in USAGE_STOPS:
                    gradient.setColorAt(position, QColor(color))
                painter.fillPath(fill, gradient)
                sheen = QLinearGradient(inner.topLeft(), inner.bottomLeft())
                sheen.setColorAt(0.0, QColor(255, 255, 255, 35))
                sheen.setColorAt(0.45, QColor(255, 255, 255, 0))
                sheen.setColorAt(1.0, QColor(0, 0, 0, 20))
                painter.fillPath(fill, sheen)

            if self.isTextVisible():
                text = self.text()
                font = QFont(self.font())
                font.setPixelSize(11)
                font.setWeight(QFont.Weight.Normal)
                painter.setFont(font)
                flags = Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextSingleLine
                # One centered label, with contrasting ink on either surface.
                track_path = QPainterPath()
                track_path.addRoundedRect(outer, radius, radius)
                painter.save()
                painter.setClipPath(track_path.subtracted(fill))
                painter.setPen(ink)
                painter.drawText(outer, flags, text)
                painter.restore()
                if not fill.isEmpty():
                    painter.save()
                    painter.setClipPath(fill)
                    painter.setPen(QColor("#10251F"))
                    painter.drawText(outer, flags, text)
                    painter.restore()
        finally:
            painter.end()
