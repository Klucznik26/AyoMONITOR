from PySide6.QtCore import QObject, Signal, Slot

from core.monitor_main_logic import MainLogic
from core.monitor_settings_logic import SettingsLogic


class RuntimeWorker(QObject):
    runtime_ready = Signal(object)
    sample_failed = Signal(str)

    def __init__(self, language=None, *, logic=None):
        super().__init__()
        self.logic = logic if logic is not None else MainLogic()
        if language:
            self.update_language(language)

    @Slot()
    def sample(self):
        try:
            self.runtime_ready.emit(self.logic.get_runtime_view())
        except Exception as exc:
            self.sample_failed.emit(str(exc))

    @Slot(str)
    def update_language(self, lang_code):
        if not lang_code:
            return
        self.logic.current_language = lang_code
        self.logic.strings = SettingsLogic.load_strings(lang_code)
