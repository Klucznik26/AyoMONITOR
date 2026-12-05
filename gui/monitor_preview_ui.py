from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QSizePolicy, QVBoxLayout

from gui.monitor_clock_widgets import SevenSegmentClock
from gui.monitor_signature_ui import SignatureUI
from gui.monitor_history_ui import HistoryUI


class PreviewUI(QFrame):
    def __init__(self, assets_root=None, parent=None, *, signature_factory=SignatureUI,
                 with_clock=True, with_history=True):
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
        self.bottom_glass = signature_factory(self) if signature_factory is not None else None

        self.clock_widget = SevenSegmentClock() if with_clock else None
        top_layout = QVBoxLayout(self.top_glass)
        top_layout.setContentsMargins(8, 8, 8, 8)
        top_layout.addStretch(1)
        if self.clock_widget is not None:
            top_layout.addWidget(self.clock_widget, 0, Qt.AlignCenter)
        top_layout.addStretch(1)

        mid_layout = QVBoxLayout(self.mid_glass)
        mid_layout.setContentsMargins(8, 8, 8, 8)
        self.history = HistoryUI(self.mid_glass) if with_history else None
        if self.history is not None:
            mid_layout.addWidget(self.history, 1)

        layout.addWidget(self.top_glass, 0)
        layout.addWidget(self.mid_glass, 1)
        if self.bottom_glass is not None:
            layout.addWidget(self.bottom_glass, 0)
        self.top_glass.setVisible(with_clock)
        self.mid_glass.setVisible(with_history)
