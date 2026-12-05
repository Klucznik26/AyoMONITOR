from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QSizePolicy, QVBoxLayout

from gui.monitor_clock_widgets import SevenSegmentClock
from gui.monitor_signature_ui import SignatureUI
from gui.monitor_history_ui import HistoryUI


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
        self.top_glass.setMinimumHeight(155)
        self.top_glass.setMaximumHeight(205)
        self.mid_glass = QFrame(objectName='glassPanel')
        self.bottom_glass = SignatureUI(self)

        self.clock_widget = SevenSegmentClock()
        top_layout = QVBoxLayout(self.top_glass)
        top_layout.setContentsMargins(8, 8, 8, 8)
        top_layout.addStretch(1)
        top_layout.addWidget(self.clock_widget, 0, Qt.AlignCenter)
        top_layout.addStretch(1)

        mid_layout = QVBoxLayout(self.mid_glass)
        mid_layout.setContentsMargins(8, 8, 8, 8)
        self.history = HistoryUI(self.mid_glass)
        mid_layout.addWidget(self.history, 1)

        layout.addWidget(self.top_glass, 0)
        layout.addWidget(self.mid_glass, 1)
        layout.addWidget(self.bottom_glass, 0)
