from PySide6.QtCore import QObject, Signal, Slot

from core.monitor_main_logic import MainLogic
from core.monitor_settings_logic import SettingsLogic


class RuntimeWorker(QObject):
    runtime_ready = Signal(object)

    def __init__(self, language=None):
        super().__init__()
        self.logic = MainLogic()
        if language:
            self.update_language(language)

    @Slot()
    def sample(self):
        self.runtime_ready.emit(self.logic.get_runtime_view())

    @Slot(str)
    def update_language(self, lang_code):
        if not lang_code:
            return
        self.logic.current_language = lang_code
        self.logic.strings = SettingsLogic.load_strings(lang_code)
