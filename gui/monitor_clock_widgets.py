from PySide6.QtCore import QRectF, QSize, QTime, QTimer, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPalette, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget


from gui.monitor_cpu_grid_ui import _color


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
        self._theme = {}
        self.setMinimumSize(210, 96)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.CoarseTimer)
        self._timer.setInterval(60000)
        self._timer.timeout.connect(self._update_time)
        self._update_time()
        self._timer.start()

    def apply_theme(self, theme):
        self._theme = dict(theme or {})
        self.update()

    def _segment_colors(self):
        background = _color(self._theme.get("bg_panel", ""), self.palette(),
                            QPalette.ColorRole.Window)
        # Keep neutral metallic digits, without inheriting the theme accent.
        if background.lightnessF() > 0.55:
            return ("#64737D", "#44535E", "#303D47",
                    QColor(45, 59, 70, 19), QColor(65, 78, 89, 15))
        return ("#EFF5F7", "#C6D3DB", "#98ABB7",
                QColor(203, 218, 227, 19), QColor(208, 229, 241, 23))

    def _paint_segment(self, painter, path, enabled, colors):
        top, middle, bottom, inactive, glow = colors
        if not enabled:
            painter.fillPath(path, inactive)
            return
        bounds = path.boundingRect()
        gradient = QLinearGradient(bounds.topLeft(), bounds.bottomLeft())
        gradient.setColorAt(0, QColor(top))
        gradient.setColorAt(0.45, QColor(middle))
        gradient.setColorAt(1, QColor(bottom))
        painter.strokePath(path, QPen(glow, 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.fillPath(path, gradient)
        # Round the bevel's tiny corners without losing the seven-segment form.
        painter.strokePath(path, QPen(QColor(middle), 0.45, Qt.SolidLine,
                                      Qt.RoundCap, Qt.RoundJoin))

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
        thickness = max(3.2, min(width, height) * 0.115)
        segments = self.DIGITS.get(char, self.DIGITS["0"])
        paths = self._segment_paths(x, y, width, height, thickness)
        colors = self._segment_colors()
        for enabled, path in zip(segments, paths):
            self._paint_segment(painter, path, enabled, colors)

    def _draw_colon(self, painter, x, y, width, height):
        radius = max(2.0, width * 0.20)
        cx = x + width / 2
        colors = self._segment_colors()
        for cy in (y + height * 0.34, y + height * 0.66):
            dot = QPainterPath()
            dot.addEllipse(QRectF(cx - radius, cy - radius, radius * 2, radius * 2))
            self._paint_segment(painter, dot, True, colors)

    def _segment_paths(self, x, y, width, height, thickness):
        inset = thickness + 1.5
        middle_y = y + height / 2
        horiz_len = width - 2 * inset
        upper_y = y + inset
        lower_y = middle_y + thickness / 2 + 1.5
        vert_len = middle_y - thickness / 2 - 1.5 - upper_y
        return (
            self._horizontal_segment(x + inset, y, horiz_len, thickness),
            self._vertical_segment(x + width - thickness, upper_y, thickness, vert_len),
            self._vertical_segment(x + width - thickness, lower_y, thickness, vert_len),
            self._horizontal_segment(x + inset, y + height - thickness, horiz_len, thickness),
            self._vertical_segment(x, lower_y, thickness, vert_len),
            self._vertical_segment(x, upper_y, thickness, vert_len),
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
