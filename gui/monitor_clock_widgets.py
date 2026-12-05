from PySide6.QtCore import QSize, QTime, QTimer, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget


class SevenSegmentClock(QWidget):
    DIGITS = {
        "0": (1, 1, 1, 1, 1, 1, 0),
        "1": (0, 1, 1, 0, 0, 0, 0),
        "2": (1, 1, 0, 1, 1, 0, 1),
        "3": (1, 1, 1, 1, 0, 0, 1),
        "4": (0, 1, 1, 0, 0, 1, 1),
        "5": (1, 0, 1, 1, 0, 1, 1),
        "6": (1, 0, 1, 1, 1, 1, 1),
        "7": (1, 1, 1, 0, 0, 0, 0),
        "8": (1, 1, 1, 1, 1, 1, 1),
        "9": (1, 1, 1, 1, 0, 1, 1),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._time_text = ""
        self._active = QColor(186, 18, 54)
        self._glow = QColor(255, 92, 120, 95)
        self._inactive = QColor(72, 12, 24, 125)
        self.setMinimumSize(210, 96)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.CoarseTimer)
        self._timer.setInterval(60000)
        self._timer.timeout.connect(self._update_time)
        self._update_time()
        self._timer.start()

    def _update_time(self):
        self._time_text = QTime.currentTime().toString("HH:mm")
        self.update()

    def sizeHint(self):
        return QSize(210, 96)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), Qt.transparent)

        width = max(210.0, float(self.width()))
        height = max(96.0, float(self.height()))
        digit_width = min(38.0, max(28.0, width / 6.7))
        digit_height = min(72.0, max(60.0, height * 0.74))
        gap = max(6.0, digit_width * 0.11)
        colon_width = max(12.0, digit_width * 0.16)
        total_width = digit_width * 4 + gap * 4 + colon_width
        start_x = (width - total_width) / 2
        start_y = (height - digit_height) / 2

        x = start_x
        for char in self._time_text:
            if char == ":":
                self._draw_colon(painter, x, start_y, colon_width, digit_height)
                x += colon_width + gap
            else:
                self._draw_digit(painter, x, start_y, digit_width, digit_height, char)
                x += digit_width + gap

    def _draw_digit(self, painter, x, y, width, height, char):
        thickness = max(6.0, min(width, height) * 0.11)
        segments = self.DIGITS.get(char, self.DIGITS["0"])
        paths = self._segment_paths(x, y, width, height, thickness)
        for enabled, path in zip(segments, paths):
            color = self._active if enabled else self._inactive
            if enabled:
                glow_pen = QPen(self._glow, thickness * 0.55, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
                painter.strokePath(path, glow_pen)
            painter.fillPath(path, color)

    def _draw_colon(self, painter, x, y, width, height):
        radius = max(3.0, width * 0.28)
        cx = x + width / 2
        top = y + height * 0.34
        bottom = y + height * 0.66
        painter.setPen(Qt.NoPen)
        painter.setBrush(self._active)
        painter.drawEllipse(int(cx - radius), int(top - radius), int(radius * 2), int(radius * 2))
        painter.drawEllipse(int(cx - radius), int(bottom - radius), int(radius * 2), int(radius * 2))

    def _segment_paths(self, x, y, width, height, thickness):
        inset = thickness * 0.75
        middle_y = y + height / 2
        horiz_len = width - 2 * inset
        vert_len = (height - 3 * inset) / 2
        return (
            self._horizontal_segment(x + inset, y, horiz_len, thickness),
            self._vertical_segment(x + width - thickness, y + inset, thickness, vert_len),
            self._vertical_segment(x + width - thickness, middle_y + inset / 2, thickness, vert_len),
            self._horizontal_segment(x + inset, y + height - thickness, horiz_len, thickness),
            self._vertical_segment(x, middle_y + inset / 2, thickness, vert_len),
            self._vertical_segment(x, y + inset, thickness, vert_len),
            self._horizontal_segment(x + inset, middle_y - thickness / 2, horiz_len, thickness),
        )

    def _horizontal_segment(self, x, y, width, height):
        cut = height * 0.48
        path = QPainterPath()
        path.moveTo(x + cut, y)
        path.lineTo(x + width - cut, y)
        path.lineTo(x + width, y + height / 2)
        path.lineTo(x + width - cut, y + height)
        path.lineTo(x + cut, y + height)
        path.lineTo(x, y + height / 2)
        path.closeSubpath()
        return path

    def _vertical_segment(self, x, y, width, height):
        cut = width * 0.48
        path = QPainterPath()
        path.moveTo(x, y + cut)
        path.lineTo(x + width / 2, y)
        path.lineTo(x + width, y + cut)
        path.lineTo(x + width, y + height - cut)
        path.lineTo(x + width / 2, y + height)
        path.lineTo(x, y + height - cut)
        path.closeSubpath()
        return path
