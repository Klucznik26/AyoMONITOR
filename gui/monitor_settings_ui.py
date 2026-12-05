import os

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QFrame, QPushButton, QSizePolicy, QSpacerItem, QVBoxLayout

from core.monitor_icon_crop_logic import crop_alpha_pixmap


class SettingsUI(QFrame):
    def __init__(self, assets_root, parent=None):
        super().__init__(parent)
        self.assets_root = assets_root
        self.setObjectName("narrowPanel")
        self.setFixedWidth(60)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(20)

        self.btn_logo = QPushButton()
        self.btn_logo.setObjectName("iconButton")
        self.btn_lang = QPushButton("🌐︎")
        self.btn_lang.setObjectName("iconButton")
        self.btn_theme = QPushButton("⚙")
        self.btn_theme.setObjectName("iconButton")
        self.btn_close = QPushButton("⏻")
        self.btn_close.setObjectName("iconButton")
        self.btn_close.setProperty("danger", True)

        for button in (self.btn_logo, self.btn_lang, self.btn_theme, self.btn_close):
            button.setFixedSize(52, 52)
            button.setCursor(Qt.PointingHandCursor)

        layout.addWidget(self.btn_logo, 0, Qt.AlignCenter)
        layout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        layout.addWidget(self.btn_lang, 0, Qt.AlignCenter)
        layout.addWidget(self.btn_theme, 0, Qt.AlignCenter)
        layout.addWidget(self.btn_close, 0, Qt.AlignCenter)

        self._load_icons()

    def _load_icons(self):
        self._set_logo('ayomonitor.png')
        self._set_icon(self.btn_lang, 'languages.png', '🌐︎')
        self._set_icon(self.btn_theme, 'settings.png', '⚙')
        self._set_icon(self.btn_close, 'exit.png', '⏻')

    def _set_logo(self, filename):
        path = os.path.join(self.assets_root, filename)
        if os.path.exists(path):
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                self.btn_logo.setIcon(QIcon(crop_alpha_pixmap(pixmap)))
                self.btn_logo.setIconSize(QSize(41, 41))
                return
        self.btn_logo.setText('A')

    def _set_icon(self, button, filename, fallback):
        path = os.path.join(self.assets_root, 'icons', filename)
        if os.path.exists(path):
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                button.setText('')
                button.setIcon(QIcon(crop_alpha_pixmap(pixmap)))
                button.setIconSize(QSize(87, 87))
                return
        button.setText(fallback)
