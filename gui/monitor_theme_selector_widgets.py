from PySide6.QtCore import Qt, QRect, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QPushButton


class HoverButton(QPushButton):
    hovered = Signal(str, str)
    left = Signal()

    def __init__(self, icon_path, theme_name, code, is_top=False, glow_color="#FFFFFF", parent=None):
        super().__init__("", parent)
        self.theme_name = theme_name
        self.code = code
        self._hovered = False
        self._selected = False
        self.glow_color = glow_color

        original_pixmap = QPixmap(icon_path)
        normal_target = 195 if is_top else 171
        hover_target = 205 if is_top else 180
        scaled_normal = original_pixmap.scaled(normal_target, normal_target, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        scaled_hover = original_pixmap.scaled(hover_target, hover_target, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        self.pix_normal = self._crop_pixmap(scaled_normal)
        self.pix_hover = self._crop_pixmap(scaled_hover)

        self.setFixedSize(self.pix_hover.width(), self.pix_hover.height())
        self.setFlat(True)
        self.setStyleSheet("background: transparent; border: none;")
        self.setCursor(Qt.PointingHandCursor)

        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setBlurRadius(12)
        self.shadow.setOffset(0, 0)
        self._apply_shadow(50, 12)
        self.setGraphicsEffect(self.shadow)

    @staticmethod
    def _crop_pixmap(pixmap):
        if pixmap.isNull():
            return pixmap
        image = pixmap.toImage().convertToFormat(QImage.Format_ARGB32)
        width, height = image.width(), image.height()
        min_x, min_y, max_x, max_y = width, height, -1, -1
        for y in range(height):
            for x in range(width):
                if (image.pixel(x, y) >> 24) & 0xFF > 5:
                    min_x = min(min_x, x)
                    max_x = max(max_x, x)
                    min_y = min(min_y, y)
                    max_y = max(max_y, y)
        if min_x <= max_x and min_y <= max_y:
            return pixmap.copy(QRect(min_x, min_y, max_x - min_x + 1, max_y - min_y + 1))
        return pixmap

    def _apply_shadow(self, alpha, blur):
        color = QColor(self.glow_color)
        color.setAlpha(alpha)
        self.shadow.setColor(color)
        self.shadow.setBlurRadius(blur)

    def set_selected(self, selected):
        self._selected = selected
        if selected:
            self._apply_shadow(160, 25)
        else:
            self._apply_shadow(50, 12)
        self.update()

    def enterEvent(self, event):
        self._hovered = True
        self.raise_()
        if not self._selected:
            self._apply_shadow(100, 18)
        self.update()
        self.hovered.emit(self.theme_name, self.code)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        if not self._selected:
            self._apply_shadow(50, 12)
        self.update()
        self.left.emit()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.Antialiasing, True)
            painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
            current_pix = self.pix_hover if self._hovered else self.pix_normal
            if current_pix and not current_pix.isNull():
                px = (self.width() - current_pix.width()) // 2
                py = (self.height() - current_pix.height()) // 2
                painter.drawPixmap(px, py, current_pix)
        finally:
            painter.end()
