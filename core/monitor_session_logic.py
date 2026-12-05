from core.monitor_main_logic import MainLogic


class MonitorSessionLogic:
    def __init__(self, controller=None):
        self.controller = controller or MainLogic()

    @property
    def strings(self):
        return self.controller.strings

    @property
    def current_theme(self):
        return self.controller.current_theme

    @property
    def current_language(self):
        return self.controller.current_language

    def get_static_view(self):
        return self.controller.get_static_view()

    def get_language_options(self):
        return self.controller.get_language_options()

    def set_theme(self, theme_name):
        self.controller.set_theme(theme_name)

    def set_language(self, lang_code):
        self.controller.set_language(lang_code)

    def get_runtime_view(self):
        return self.controller.get_runtime_view()
