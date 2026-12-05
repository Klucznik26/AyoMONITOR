import os

from PySide6.QtCore import QSize, Qt, QEvent, QTimer
from PySide6.QtGui import QIcon, QPixmap, QColor
from PySide6.QtWidgets import QApplication, QFrame, QPushButton, QSizePolicy, QSpacerItem, QVBoxLayout

from core.monitor_icon_crop_logic import crop_alpha_pixmap
from gui.monitor_carbon_panel_ui import create_carbon_background, background_color
from gui.monitor_silver_orbit_ui import install_silver_orbit


class SettingsUI(QFrame):
    def __init__(self, assets_root, parent=None):
        super().__init__(parent)
        self.assets_root = assets_root
        self.setObjectName("narrowPanel")
        self.setFixedWidth(60)
        self._carbon_background = None
        self._carbon_attempted = False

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
            button.setFixedSize(44, 44)
            button.setProperty("monitorSidebarOrbit", True)
            button.installEventFilter(self)
            button.setCursor(Qt.PointingHandCursor)

        layout.addWidget(self.btn_logo, 0, Qt.AlignCenter)
        layout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        layout.addWidget(self.btn_lang, 0, Qt.AlignCenter)
        layout.addWidget(self.btn_theme, 0, Qt.AlignCenter)
        layout.addWidget(self.btn_close, 0, Qt.AlignCenter)

        self._load_icons()
        install_silver_orbit(QApplication.instance())

    def apply_theme(self, theme):
        self._carbon_clear_color = QColor(theme.get("bg_main", ""))
        if not self._carbon_clear_color.isValid():
            self._carbon_clear_color = self.palette().color(self.backgroundRole())
        if not self._carbon_attempted:
            self._carbon_attempted = True
            self._install_carbon_background()
        if self._carbon_background is not None:
            self._carbon_background.setClearColor(background_color(self))

    def _install_carbon_background(self):
        view = create_carbon_background(self)
        if view is None:
            return
        self._carbon_background = view
        view.setGeometry(self.rect())
        view.lower()
        for button in (self.btn_logo, self.btn_lang, self.btn_theme, self.btn_close):
            button.raise_()
        view.sceneGraphError.connect(self._carbon_failed)
        root = view.rootObject()
        if hasattr(root, "shaderFailedChanged"):
            root.shaderFailedChanged.connect(self._check_carbon_shader)
        view.show()
        QTimer.singleShot(0, self._check_carbon_shader)

    def _check_carbon_shader(self):
        view = self._carbon_background
        if view is not None:
            root = view.rootObject()
            if root is not None and root.property("shaderFailed"):
                self._carbon_failed("ShaderEffect", root.property("shaderLog"))

    def _carbon_failed(self, *details):
        view = self._carbon_background
        if view is None:
            return
        print("[AyoMONITOR] Carbon render failed:", *details)
        self._carbon_background = None
        view.hide()
        view.deleteLater()
        self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._carbon_background is not None:
            self._carbon_background.setGeometry(self.rect())

    def eventFilter(self, obj, event):
        if event.type() in (QEvent.Type.Enter, QEvent.Type.Leave):
            hovered = event.type() == QEvent.Type.Enter
            if obj is self.btn_logo:
                size = 43 if hovered else 39
            elif obj in (self.btn_lang, self.btn_theme, self.btn_close):
                size = 35 if hovered else 32
            else:
                return super().eventFilter(obj, event)
            obj.setIconSize(QSize(size, size))
        return super().eventFilter(obj, event)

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
                self.btn_logo.setIconSize(QSize(39, 39))
                return
        self.btn_logo.setText('A')

    def _set_icon(self, button, filename, fallback):
        svg = os.path.join(self.assets_root, 'icons', os.path.splitext(filename)[0] + '_outline.svg')
        icon = QIcon(svg)
        if os.path.isfile(svg) and not icon.pixmap(QSize(32, 32)).isNull():
            button.setText('')
            button.setIcon(icon)
            button.setIconSize(QSize(32, 32))
            return
        path = os.path.join(self.assets_root, 'icons', filename)
        if os.path.exists(path):
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                button.setText('')
                button.setIcon(QIcon(crop_alpha_pixmap(pixmap)))
                button.setIconSize(QSize(32, 32))
                return
        button.setText(fallback)
