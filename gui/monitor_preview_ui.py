import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy, QVBoxLayout

from gui.monitor_clock_widgets import SevenSegmentClock


class PreviewUI(QFrame):
    def __init__(self, assets_root, parent=None):
        super().__init__(parent)
        self.assets_root = assets_root
        self.setObjectName('rightPanel')
        self.setMinimumWidth(260)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        self.top_glass = QFrame(objectName='glassPanel')
        self.mid_glass = QFrame(objectName='glassPanel')
        self.bottom_glass = QFrame(objectName='glassPanel')

        self.clock_widget = SevenSegmentClock()
        top_layout = QVBoxLayout(self.top_glass)
        top_layout.setContentsMargins(8, 8, 8, 8)
        top_layout.addStretch(1)
        top_layout.addWidget(self.clock_widget, 0, Qt.AlignCenter)
        top_layout.addStretch(1)

        mid_layout = QVBoxLayout(self.mid_glass)
        mid_layout.setContentsMargins(8, 8, 8, 8)
        mid_layout.addStretch(1)

        self.logo_label = QLabel(alignment=Qt.AlignCenter)
        self.logo_label.setObjectName('cornerLogo')
        bottom_layout = QVBoxLayout(self.bottom_glass)
        bottom_layout.addWidget(self.logo_label, 0, Qt.AlignCenter)

        layout.addWidget(self.top_glass, 1)
        layout.addWidget(self.mid_glass, 2)
        layout.addWidget(self.bottom_glass, 1)
        self._load_logo()


    def _load_logo(self):
        path = os.path.join(self.assets_root, 'AMONITOR.png')
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            self.logo_label.setPixmap(
                pixmap.scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
