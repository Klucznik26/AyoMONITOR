import logging
import os

from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMainWindow

from core.monitor_core import MonitorCore
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from gui.monitor_settings_info_ui import SettingsInfoUI
from gui.monitor_settings_language_ui import SettingsLanguageUI
from gui.monitor_theme_selector_ui import ThemeSelectorUI
from gui.monitor_workspace_ui import WorkspaceUI


class MainUI(QMainWindow):
    REFRESH_INTERVAL_MS = 1500

    def __init__(self):
        super().__init__()
        self.core = MonitorCore(self, interval_ms=self.REFRESH_INTERVAL_MS)
        self.session_logic = self.core.session
        self.controller = self.session_logic.controller
        self.strings = self.session_logic.strings
        self.workspace_ui = None
        self.settings_ui = None
        self.overview_ui = None
        self._close_pending = False
        self.core.closed.connect(self._on_core_closed)
        self.core.error.connect(self._on_sampling_error)
        self.setMinimumSize(1050, 700)
        self.resize(1050, 700)
        self._build_ui()
        self._connect_signals()
        self.retranslate_ui()
        self.apply_theme()

    def _build_ui(self):
        self.setWindowTitle('AyoMONITOR')
        assets_root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'assets'))
        icon_path = os.path.join(assets_root, 'AMONITOR.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.workspace_ui = WorkspaceUI(assets_root=assets_root, parent=self, core=self.core)
        self.setCentralWidget(self.workspace_ui)
        self.settings_ui = self.workspace_ui.settings_ui
        self.overview_ui = self.workspace_ui.overview_ui

    def _connect_signals(self):
        self.settings_ui.btn_close.clicked.connect(self.close)
        self.settings_ui.btn_logo.clicked.connect(self.open_info)
        self.settings_ui.btn_lang.clicked.connect(self.open_language)
        self.settings_ui.btn_theme.clicked.connect(self.open_theme)

    def retranslate_ui(self):
        self.strings = self.controller.strings
        self.setWindowTitle(self.strings.get('app_title', 'AyoMONITOR'))
        self.settings_ui.btn_logo.setToolTip(self.strings.get('narrow_logo_tooltip', 'AyoMONITOR Info'))
        self.settings_ui.btn_lang.setToolTip(self.strings.get('narrow_lang_tooltip', 'Jezyk / Language'))
        self.settings_ui.btn_theme.setToolTip(self.strings.get('narrow_theme_tooltip', 'Motyw / Theme'))
        self.settings_ui.btn_close.setToolTip(self.strings.get('narrow_close_tooltip', 'Zamknij program'))
        self.workspace_ui.controller.retranslate()

    def update_texts(self):
        self.retranslate_ui()

    def apply_theme(self):
        self.setStyleSheet(ThemeSelectorLogic.get_stylesheet(self.controller.current_theme))
        self.workspace_ui.refresh_style()

    def refresh_stats(self):
        if self.isVisible():
            self.core.refresh()

    def force_refresh_stats(self):
        self.core.refresh()

    def open_info(self):
        SettingsInfoUI(self.strings, self.styleSheet(), self.controller.current_theme, self).exec()

    def open_language(self):
        dialog = SettingsLanguageUI(
            self.session_logic.current_theme,
            self.strings,
            self.session_logic.get_language_options(),
            self,
            current_language=self.session_logic.current_language,
        )
        if dialog.exec() and dialog.selected_language:
            self.core.set_language(dialog.selected_language)
            self.retranslate_ui()
            self.force_refresh_stats()

    def open_theme(self):
        dialog = ThemeSelectorUI(self.strings, self)
        dialog.theme_selected.connect(self._on_theme_selected)
        dialog.exec()

    def _on_theme_selected(self, theme_id):
        self.core.set_theme(theme_id)
        self.apply_theme()

    @property
    def current_theme_name(self):
        return self.controller.current_theme

    def showEvent(self, event):
        super().showEvent(event)
        self.core.start()

    def hideEvent(self, event):
        self.core.stop()
        super().hideEvent(event)

    def shutdown(self):
        return self.core.shutdown()

    def _on_sampling_error(self, message):
        logging.warning('AyoMONITOR sampling failed: %s', message)

    def _on_core_closed(self):
        if self._close_pending:
            QTimer.singleShot(0, self.close)

    def closeEvent(self, event):
        if not self.shutdown():
            self._close_pending = True
            event.ignore()
            return
        super().closeEvent(event)
