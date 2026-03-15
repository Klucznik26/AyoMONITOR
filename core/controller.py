from config.config_manager import ConfigManager
from core.localization import LANGUAGE_OPTIONS, load_strings
from core.monitor_engine import MonitorEngine
from core.view_models import PillowStatusView, RuntimeMonitorView, StaticMonitorView


class MonitorController:
    def __init__(self, engine=None, config=None):
        self.engine = engine or MonitorEngine()
        self.config = config or ConfigManager()
        self.current_theme = self.config.get("theme")
        self.current_language = self.config.get("language")
        self.strings = load_strings(self.current_language)
        self._stats_tick = 0
        self._pillow_cache = {}
        self._static_view = StaticMonitorView(
            system_info=self.engine.get_system_info(),
            cpu_info=self.engine.get_cpu_info(),
            gpu_names=list(self.engine.gpu_names),
            gpu_mode=self.engine.gpu_mode,
        )

    def get_static_view(self):
        return self._static_view

    def get_language_options(self):
        return LANGUAGE_OPTIONS

    def set_theme(self, theme_name):
        if theme_name and theme_name != self.current_theme:
            self.current_theme = theme_name
            self.config.set("theme", theme_name)

    def set_language(self, lang_code):
        if lang_code and lang_code != self.current_language:
            self.current_language = lang_code
            self.config.set("language", lang_code)
        self.strings = load_strings(self.current_language)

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
            memory=self.engine.get_memory_usage(),
            disk=disk_data,
            gpu_stats=gpu_stats,
            pillow_status=self._build_pillow_status(avg_cpu),
        )

    def _build_pillow_status(self, avg_cpu):
        if not self.engine.pillow_available:
            return PillowStatusView(
                icon_data=None,
                icon_size=None,
                text=self._get_string("status_pillow_missing", "Pillow not installed"),
            )

        state = "low" if avg_cpu < 50 else "mid" if avg_cpu < 80 else "high"
        if state not in self._pillow_cache:
            sample = 10 if state == "low" else 60 if state == "mid" else 90
            self._pillow_cache[state] = self.engine.generate_status_icon_data(sample)
        icon_data, icon_size = self._pillow_cache[state]
        state_key = "status_high_load" if avg_cpu > 80 else "status_ok"
        return PillowStatusView(
            icon_data=icon_data,
            icon_size=icon_size,
            text=f"{self._get_string('status_system', 'Stan systemu')}: "
            f"{self._get_string(state_key, 'OK')}",
        )

    def _get_string(self, key, default):
        return self.strings.get(key, default)
