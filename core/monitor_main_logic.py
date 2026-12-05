from config.settings import ConfigManager
from core.monitor_engine_logic import MonitorEngine
from core.monitor_settings_logic import SettingsLogic
from core.monitor_view_models import PillowStatusView, RuntimeMonitorView, StaticMonitorView


class MainLogic:
    def __init__(self, engine=None, config=None):
        self.engine = engine or MonitorEngine()
        self.config = config or ConfigManager()
        self.current_theme = self.config.get("theme")
        self.current_language = self.config.get("language")
        self.strings = SettingsLogic.load_strings(self.current_language)
        self._stats_tick = 0
        self._static_view = StaticMonitorView(
            system_info=self.engine.get_system_info(),
            cpu_info=self.engine.get_cpu_info(),
            gpu_names=list(self.engine.gpu_names),
            gpu_mode=self.engine.gpu_mode,
        )

    def get_static_view(self):
        return self._static_view

    def get_language_options(self):
        return SettingsLogic.get_language_options()

    def set_theme(self, theme_name):
        if theme_name and theme_name != self.current_theme:
            self.current_theme = theme_name
            self.config.set("theme", theme_name)

    def set_language(self, lang_code):
        if lang_code and lang_code != self.current_language:
            self.current_language = lang_code
            self.config.set("language", lang_code)
        self.strings = SettingsLogic.load_strings(self.current_language)

    def get_runtime_view(self):
        self._stats_tick += 1
        cpu_percents, avg_cpu = self.engine.get_cpu_usage()
        disk_data = None
        gpu_stats = None
        if self._stats_tick % 5 == 1:
            disk_data = self.engine.get_disk_usage()
        if self._stats_tick % 2 == 1:
            gpu_stats = self.engine.get_gpu_usage(len(self._static_view.gpu_names))
        return RuntimeMonitorView(
            cpu_percents=cpu_percents,
            cpu_ids=getattr(self.engine, 'cpu_sample_ids', None),
            cpu_temperature=self.engine.get_cpu_temperature(),
            memory=self.engine.get_memory_usage(),
            disk=disk_data,
            gpu_stats=gpu_stats,
            pillow_status=self._build_pillow_status(avg_cpu),
        )

    def _build_pillow_status(self, avg_cpu):
        if not self.engine.pillow_available:
            return PillowStatusView(
                state="missing",
                text=self._get_string("status_pillow_missing", "Pillow not installed"),
            )

        state_key = "status_high_load" if avg_cpu > 80 else "status_ok"
        return PillowStatusView(
            state="warn" if avg_cpu > 80 else "ok",
            text=f"{self._get_string('status_system', 'Stan systemu')}: "
            f"{self._get_string(state_key, 'OK')}",
        )

    def _get_string(self, key, default):
        return self.strings.get(key, default)
