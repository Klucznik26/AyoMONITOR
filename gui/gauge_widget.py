from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPen, QColor, QFont
from PySide6.QtCore import Qt, QRectF

class GaugeWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0
        self.setMinimumSize(50, 45) # Kompaktowy rozmiar

    def setValue(self, value):
        new_value = max(0, min(100, int(value)))
        if new_value == self._value:
            return
        self._value = new_value
        self.update() # Wymusza ponowne narysowanie widgetu

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        padding = 4
        text_space = 15
        
        # Obliczenia proporcji dla idealnego półkola
        arc_height = self.height() - text_space - padding
        diameter = min(self.width() - padding * 2, arc_height * 2)
        
        # Prostokąt ograniczający PEŁNY okrąg (rysujemy tylko górną połowę)
        x = (self.width() - diameter) / 2
        y = padding
        rect = QRectF(x, y, diameter, diameter)

        # Tło zegara (półprzezroczysty szary łuk)
        pen_bg = QPen(QColor(128, 128, 128, 60))
        pen_bg.setWidth(5)
        pen_bg.setCapStyle(Qt.RoundCap)
        painter.setPen(pen_bg)
        # W Qt kąty podawane są w 1/16 stopnia. 180 st. to godzina 9:00.
        painter.drawArc(rect, 180 * 16, -180 * 16)

        # Wybór koloru w zależności od obciążenia
        if self._value < 50:
            val_color = QColor("#4caf50") # Zielony
        elif self._value < 85:
            val_color = QColor("#ff9800") # Żółty
        else:
            val_color = QColor("#f44336") # Czerwony

        # Wartość na zegarze (kolorowy łuk postępu)
        if self._value > 0:
            pen_val = QPen(val_color)
            pen_val.setWidth(5)
            pen_val.setCapStyle(Qt.RoundCap)
            painter.setPen(pen_val)
            span_angle = -int((self._value / 100.0) * 180 * 16)
            painter.drawArc(rect, 180 * 16, span_angle)

        # Tekst z wartością w centrum
        painter.setPen(self.palette().color(self.foregroundRole()))
        font = painter.font()
        font.setPixelSize(10)
        font.setBold(True)
        painter.setFont(font)
        text_rect = QRectF(0, y + diameter / 2 + 2, self.width(), text_space)
        painter.drawText(text_rect, Qt.AlignCenter, f"{self._value}%")
        
        painter.end()
