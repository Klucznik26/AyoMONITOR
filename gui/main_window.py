import os

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from core.controller import MonitorController
from core.paths import resource_path
from gui.info_window import InfoWindow
from gui.language_dialog import LanguageDialog
from gui.narrow_panel import NarrowPanel
from gui.sections import (
    CpuSection,
    DiskSection,
    GpuSection,
    MemorySection,
    PillowStatusSection,
    SystemInfoSection,
)
from gui.settings_dialog import SettingsDialog
from themes.manager import ThemeManager


class SystemMonitor(QWidget):
    def __init__(self):
        super().__init__()

        self.setMinimumSize(1000, 700)
        self.resize(1000, 700)
        self.setObjectName("main_widget")
        self.controller = MonitorController()
        self.strings = self.controller.strings
        self.static_view = self.controller.get_static_view()

        self._init_ui()
        self._connect_signals()
        self._start_update_timer()

        self.refresh_stats()

    def _init_ui(self):
        self.top_layout = QHBoxLayout(self)
        self.top_layout.setSpacing(10)
        self.top_layout.setContentsMargins(10, 10, 10, 10)

        self.narrow_panel = NarrowPanel()
        self._add_shadow(self.narrow_panel)
        self.top_layout.addWidget(self.narrow_panel)

        self.content_panel = QFrame()
        self.content_panel.setObjectName("rightPanel")
        self._add_shadow(self.content_panel)
        self.top_layout.addWidget(self.content_panel, 1)

        self.content_layout = QHBoxLayout(self.content_panel)
        self.content_layout.setSpacing(10)
        self.content_layout.setContentsMargins(12, 12, 12, 12)

        self.main_layout = QVBoxLayout()
        self.main_layout.setSpacing(10)
        self.content_layout.addLayout(self.main_layout, 1)

        self.side_layout = QVBoxLayout()
        self.side_layout.setSpacing(8)
        self.side_layout.setContentsMargins(0, 0, 0, 0)
        self.side_layout.setAlignment(Qt.AlignRight)
        self.content_layout.addLayout(self.side_layout)

        self.sys_section = SystemInfoSection(self.strings, self.static_view.system_info)
        self.cpu_section = CpuSection(self.strings, self.static_view.cpu_info)
        self.mem_section = MemorySection(self.strings)
        self.disk_section = DiskSection(self.strings)
        self.gpu_section = GpuSection(
            self.strings,
            self.static_view.gpu_names,
            self.static_view.gpu_mode,
        )
        self.pillow_section = PillowStatusSection(self.strings)

        self.main_layout.addWidget(self.sys_section)
        self.main_layout.addWidget(self.cpu_section)
        self.main_layout.addWidget(self.mem_section)
        self.main_layout.addWidget(self.disk_section)
        self.main_layout.addWidget(self.gpu_section)
        self.main_layout.addWidget(self.pillow_section)
        self.main_layout.addStretch(1)

        self.side_layout.addStretch(1)
        self.logo_label = QLabel()
        self.logo_label.setObjectName("cornerLogo")
        self.logo_label.setAlignment(Qt.AlignRight | Qt.AlignBottom)
        self._load_logo()
        self.side_layout.addWidget(self.logo_label, 0, Qt.AlignBottom | Qt.AlignRight)

        self.update_texts()
        self.apply_theme()
        self._apply_window_icon()

    def _connect_signals(self):
        self.narrow_panel.btn_close.clicked.connect(self.close)
        self.narrow_panel.btn_theme.clicked.connect(self.open_settings)
        self.narrow_panel.btn_lang.clicked.connect(self.open_language)
        self.narrow_panel.btn_logo.clicked.connect(self.open_info)

    def _start_update_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_stats)
        self.timer.start(1000)

    def _add_shadow(self, widget):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 6)
        shadow_color = shadow.color()
        shadow_color.setRgb(0, 0, 0, 60)
        shadow.setColor(shadow_color)
        widget.setGraphicsEffect(shadow)

    def _apply_window_icon(self):
        logo_path = resource_path("assets", "AMONITOR.png")
        if os.path.exists(logo_path):
            self.setWindowIcon(QIcon(logo_path))

    def _load_logo(self):
        logo_path = resource_path("assets", "AMONITOR.png")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            if not pixmap.isNull():
                self.logo_label.setPixmap(
                    pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                )
                return
        self.logo_label.setText("AyoMONITOR")

    def get_string(self, key, default):
        return self.strings.get(key, default)

    def update_texts(self):
        self.setWindowTitle(self.get_string("app_title", "AyoMONITOR - Monitor Podzespolow v 1.1.0"))
        self.narrow_panel.btn_logo.setToolTip(self.get_string("narrow_logo_tooltip", "AyoMONITOR Info"))
        self.narrow_panel.btn_lang.setToolTip(self.get_string("narrow_lang_tooltip", "Jezyk / Language"))
        self.narrow_panel.btn_theme.setToolTip(self.get_string("narrow_theme_tooltip", "Motyw / Theme"))
        self.narrow_panel.btn_close.setToolTip(self.get_string("narrow_close_tooltip", "Zamknij program"))
        self.sys_section.update_texts(self.strings)
        self.cpu_section.update_texts(self.strings)
        self.mem_section.update_texts(self.strings)
        self.disk_section.update_texts(self.strings)
        self.gpu_section.update_texts(self.strings)
        self.pillow_section.update_texts(self.strings)
        if not self.logo_label.pixmap():
            self.logo_label.setText(self.get_string("app_title", "AyoMONITOR"))

    def apply_theme(self):
        self.setStyleSheet(ThemeManager.get_stylesheet(self.controller.current_theme))

    def open_settings(self):
        dialog = SettingsDialog(self.controller.current_theme, self.strings, self)
        if dialog.exec() and dialog.selected_theme:
            self.controller.set_theme(dialog.selected_theme)
            self.apply_theme()

    def open_language(self):
        dialog = LanguageDialog(
            self.controller.current_theme,
            self.strings,
            self.controller.get_language_options(),
            self,
        )
        if dialog.exec() and dialog.selected_language:
            self.controller.set_language(dialog.selected_language)
            self.strings = self.controller.strings
            self.update_texts()
            self.refresh_stats()

    def open_info(self):
        dialog = InfoWindow(self.strings, self.styleSheet(), self)
        dialog.exec()

    def refresh_stats(self):
        runtime_view = self.controller.get_runtime_view()
        self.cpu_section.update_stats(runtime_view.cpu_percents)
        self.mem_section.update_stats(runtime_view.memory)
        if runtime_view.disk is not None:
            self.disk_section.update_stats(runtime_view.disk)
        if runtime_view.gpu_stats is not None:
            self.gpu_section.update_stats(runtime_view.gpu_stats)
        self.pillow_section.update_stats(runtime_view.pillow_status)
