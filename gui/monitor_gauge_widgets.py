from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPen, QColor, QPalette
from PySide6.QtCore import Qt, QRectF, QSize


class GaugeWidget(QWidget):
    GAUGE_SIZE = QSize(46, 42)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0
        self.setFixedSize(self.GAUGE_SIZE)

    def sizeHint(self):
        return self.GAUGE_SIZE

    def minimumSizeHint(self):
        return self.GAUGE_SIZE

    def setValue(self, value):
        new_value = max(0, min(100, int(value)))
        if new_value == self._value:
            return
        self._value = new_value
        self.update()

    @staticmethod
    def _relative_luminance(color: QColor) -> float:
        def channel(value: float) -> float:
            value /= 255.0
            return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4

        return (
            0.2126 * channel(color.red())
            + 0.7152 * channel(color.green())
            + 0.0722 * channel(color.blue())
        )

    @classmethod
    def _contrast_ratio(cls, first: QColor, second: QColor) -> float:
        l1 = cls._relative_luminance(first)
        l2 = cls._relative_luminance(second)
        lighter = max(l1, l2)
        darker = min(l1, l2)
        return (lighter + 0.05) / (darker + 0.05)

    def _background_color(self) -> QColor:
        widget = self.parentWidget()
        while widget is not None:
            color = widget.palette().color(QPalette.ColorRole.Window)
            if color.isValid() and color.alpha() > 0:
                return color
            widget = widget.parentWidget()
        return self.palette().color(QPalette.ColorRole.Window)

    def _text_color(self) -> QColor:
        preferred = self.palette().color(QPalette.ColorRole.Text)
        background = self._background_color()
        if self._contrast_ratio(preferred, background) >= 5.5:
            return preferred

        light_fallback = QColor("#F7FFF9")
        dark_fallback = QColor("#111915")
        light_ratio = self._contrast_ratio(light_fallback, background)
        dark_ratio = self._contrast_ratio(dark_fallback, background)
        return light_fallback if light_ratio >= dark_ratio else dark_fallback

    def _outline_color(self, text_color: QColor) -> QColor:
        background = self._background_color()
        if self._relative_luminance(text_color) > self._relative_luminance(background):
            return QColor(0, 0, 0, 180)
        return QColor(255, 255, 255, 180)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        padding = 3
        text_space = 14

        arc_height = self.height() - text_space - padding
        diameter = min(self.width() - padding * 2, arc_height * 2)

        x = (self.width() - diameter) / 2
        y = padding
        rect = QRectF(x, y, diameter, diameter)

        pen_bg = QPen(QColor(128, 128, 128, 60))
        pen_bg.setWidth(4)
        pen_bg.setCapStyle(Qt.RoundCap)
        painter.setPen(pen_bg)
        painter.drawArc(rect, 180 * 16, -180 * 16)

        if self._value < 50:
            val_color = QColor("#4caf50")
        elif self._value < 85:
            val_color = QColor("#ff9800")
        else:
            val_color = QColor("#f44336")

        if self._value > 0:
            pen_val = QPen(val_color)
            pen_val.setWidth(4)
            pen_val.setCapStyle(Qt.RoundCap)
            painter.setPen(pen_val)
            span_angle = -int((self._value / 100.0) * 180 * 16)
            painter.drawArc(rect, 180 * 16, span_angle)

        text_color = self._text_color()
        outline_color = self._outline_color(text_color)
        font = painter.font()
        font.setPixelSize(10)
        font.setBold(True)
        painter.setFont(font)
        text_rect = QRectF(0, y + diameter / 2 + 2, self.width(), text_space)
        painter.setPen(outline_color)
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            painter.drawText(text_rect.translated(dx, dy), Qt.AlignCenter, f"{self._value}%")
        painter.setPen(text_color)
        painter.drawText(text_rect, Qt.AlignCenter, f"{self._value}%")

        painter.end()
