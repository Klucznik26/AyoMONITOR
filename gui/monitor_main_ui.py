import os

from PySide6.QtCore import QThread, QTimer, Signal, Slot
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMainWindow

from core.monitor_runtime_worker_logic import RuntimeWorker
from core.monitor_session_logic import MonitorSessionLogic
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from gui.monitor_settings_info_ui import SettingsInfoUI
from gui.monitor_settings_language_ui import SettingsLanguageUI
from gui.monitor_theme_selector_ui import ThemeSelectorUI
from gui.monitor_workspace_ui import WorkspaceUI


class MainUI(QMainWindow):
    REFRESH_INTERVAL_MS = 1500
    request_runtime_refresh = Signal()
    worker_language_changed = Signal(str)

    def __init__(self):
        super().__init__()
        self.session_logic = MonitorSessionLogic()
        self.controller = self.session_logic.controller
        self.strings = self.session_logic.strings
        self.workspace_ui = None
        self.settings_ui = None
        self.overview_ui = None
        self._runtime_thread = None
        self._runtime_worker = None
        self._runtime_refresh_pending = False
        self.setMinimumSize(1050, 700)
        self.resize(1050, 700)
        self._build_ui()
        self._connect_signals()
        self._setup_runtime_worker()
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(self.REFRESH_INTERVAL_MS)
        self._refresh_timer.timeout.connect(self.refresh_stats)
        self.retranslate_ui()
        self.apply_theme()
        self.force_refresh_stats()

    def _build_ui(self):
        self.setWindowTitle('AyoMONITOR')
        assets_root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'assets'))
        icon_path = os.path.join(assets_root, 'AMONITOR.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.workspace_ui = WorkspaceUI(self.session_logic, assets_root, self)
        self.setCentralWidget(self.workspace_ui)
        self.settings_ui = self.workspace_ui.settings_ui
        self.overview_ui = self.workspace_ui.overview_ui

    def _connect_signals(self):
        self.settings_ui.btn_close.clicked.connect(self.close)
        self.settings_ui.btn_logo.clicked.connect(self.open_info)
        self.settings_ui.btn_lang.clicked.connect(self.open_language)
        self.settings_ui.btn_theme.clicked.connect(self.open_theme)

    def _setup_runtime_worker(self):
        self._runtime_thread = QThread(self)
        self._runtime_worker = RuntimeWorker(self.controller.current_language)
        self._runtime_worker.moveToThread(self._runtime_thread)
        self.request_runtime_refresh.connect(self._runtime_worker.sample)
        self.worker_language_changed.connect(self._runtime_worker.update_language)
        self._runtime_worker.runtime_ready.connect(self._apply_runtime_view)
        self._runtime_thread.start()


    def retranslate_ui(self):
        self.strings = self.controller.strings
        self.setWindowTitle(self.strings.get('app_title', 'AyoMONITOR'))
        self.settings_ui.btn_logo.setToolTip(self.strings.get('narrow_logo_tooltip', 'AyoMONITOR Info'))
        self.settings_ui.btn_lang.setToolTip(self.strings.get('narrow_lang_tooltip', 'Jezyk / Language'))
        self.settings_ui.btn_theme.setToolTip(self.strings.get('narrow_theme_tooltip', 'Motyw / Theme'))
        self.settings_ui.btn_close.setToolTip(self.strings.get('narrow_close_tooltip', 'Zamknij program'))
        self.overview_ui.update_texts(self.strings)
        self.workspace_ui.preview_ui.history.update_texts(self.strings)

    def update_texts(self):
        self.retranslate_ui()

    def apply_theme(self):
        self.setStyleSheet(ThemeSelectorLogic.get_stylesheet(self.controller.current_theme))
        theme = ThemeSelectorLogic.get_theme(self.controller.current_theme)
        self.settings_ui.apply_theme(theme)
        self.overview_ui.cpu_section.apply_theme(theme)
        self.workspace_ui.preview_ui.history.apply_theme(theme)

    def _queue_runtime_refresh(self, force=False):
        if not force and not self.isVisible():
            return
        if self._runtime_refresh_pending or self._runtime_worker is None:
            return
        self._runtime_refresh_pending = True
        self.request_runtime_refresh.emit()

    def refresh_stats(self):
        self._queue_runtime_refresh(force=False)

    def force_refresh_stats(self):
        self._queue_runtime_refresh(force=True)

    @Slot(object)
    def _apply_runtime_view(self, runtime_view):
        self._runtime_refresh_pending = False
        if self.overview_ui is not None:
            self.overview_ui.apply_runtime_view(runtime_view)
            self.workspace_ui.preview_ui.history.update_stats(
                runtime_view, self.overview_ui.static_view.gpu_mode)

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
            self.session_logic.set_language(dialog.selected_language)
            self.worker_language_changed.emit(dialog.selected_language)
            self.retranslate_ui()
            self.force_refresh_stats()

    def open_theme(self):
        dialog = ThemeSelectorUI(self.strings, self)
        dialog.theme_selected.connect(self._on_theme_selected)
        dialog.exec()

    def _on_theme_selected(self, theme_id):
        self.session_logic.set_theme(theme_id)
        self.apply_theme()

    @property
    def current_theme_name(self):
        return self.controller.current_theme

    def showEvent(self, event):
        super().showEvent(event)
        if not self._refresh_timer.isActive():
            self._refresh_timer.start()
            self.force_refresh_stats()

    def hideEvent(self, event):
        if self._refresh_timer.isActive():
            self._refresh_timer.stop()
        super().hideEvent(event)

    def shutdown(self):
        if self._refresh_timer.isActive():
            self._refresh_timer.stop()
        if self._runtime_thread is not None:
            try:
                self.request_runtime_refresh.disconnect(self._runtime_worker.sample)
            except Exception:
                pass
            try:
                self.worker_language_changed.disconnect(self._runtime_worker.update_language)
            except Exception:
                pass
            try:
                self._runtime_worker.runtime_ready.disconnect(self._apply_runtime_view)
            except Exception:
                pass
            self._runtime_thread.quit()
            if not self._runtime_thread.wait(2000):
                self._runtime_thread.terminate()
                self._runtime_thread.wait(1000)
            self._runtime_worker.deleteLater()
            self._runtime_thread.deleteLater()
            self._runtime_worker = None
            self._runtime_thread = None
            self._runtime_refresh_pending = False

    def closeEvent(self, event):
        self.shutdown()
        super().closeEvent(event)
