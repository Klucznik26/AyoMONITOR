from PySide6.QtWidgets import QFrame, QVBoxLayout, QPushButton
from PySide6.QtCore import Qt

class NarrowPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("narrowPanel")
        self.setFixedWidth(60)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 15, 0, 15)
        layout.setSpacing(15)
        
        self.btn_logo = QPushButton("Ayo")
        self.btn_logo.setToolTip("AyoMONITOR Info")
        self.btn_logo.setObjectName("iconButton")
        self.btn_logo.setCursor(Qt.PointingHandCursor)
        self.btn_logo.setStyleSheet("font-weight: bold; font-size: 14px; color: inherit;")
        self.btn_logo.setFixedSize(44, 44)
        layout.addWidget(self.btn_logo)
        
        layout.addStretch()
        
        self.btn_lang = QPushButton("🌐\uFE0E")
        self.btn_lang.setToolTip("Język / Language")
        self.btn_lang.setObjectName("iconButton")
        self.btn_lang.setCursor(Qt.PointingHandCursor)
        self.btn_lang.setFixedSize(44, 44)
        layout.addWidget(self.btn_lang)
        
        self.btn_theme = QPushButton("⚙")
        self.btn_theme.setToolTip("Motyw / Theme")
        self.btn_theme.setObjectName("iconButton")
        self.btn_theme.setCursor(Qt.PointingHandCursor)
        self.btn_theme.setFixedSize(44, 44)
        layout.addWidget(self.btn_theme)
        
        self.btn_close = QPushButton("⏻")
        self.btn_close.setToolTip("Zamknij program")
        self.btn_close.setObjectName("iconButton")
        self.btn_close.setProperty("danger", True)
        self.btn_close.setCursor(Qt.PointingHandCursor)
        self.btn_close.setFixedSize(44, 44)
        layout.addWidget(self.btn_close)