import os

from PySide6.QtWidgets import QFrame, QVBoxLayout, QPushButton
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap
from core.paths import resource_path

class NarrowPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("narrowPanel")
        self.setFixedWidth(60)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(20)

        self.btn_logo = QPushButton()
        self.btn_logo.setToolTip("AyoMONITOR Info")
        self.btn_logo.setObjectName("iconButton")
        self.btn_logo.setCursor(Qt.PointingHandCursor)
        self.btn_logo.setFixedSize(44, 44)
        logo_path = resource_path("assets", "ayomonitor.png")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            if not pixmap.isNull():
                self.btn_logo.setIcon(QIcon(pixmap))
                self.btn_logo.setIconSize(QSize(40, 40))
        else:
            self.btn_logo.setText("ⓘ")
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
