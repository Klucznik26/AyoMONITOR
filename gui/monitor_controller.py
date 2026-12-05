"""Bind explicitly supplied views to one MonitorCore, without shell ownership."""
from PySide6.QtCore import QObject, Slot
from core.monitor_theme_selector_logic import ThemeSelectorLogic


class MonitorController(QObject):
    def __init__(self, core, parent=None, *, overview=None, system=None,
                 cpu=None, memory=None, disk=None, gpu=None, status=None,
                 history=None, clock=None, theme_provider=None):
        super().__init__(parent)
        if overview is not None and any(p is not None for p in (system, cpu, memory, disk, gpu, status)):
            raise ValueError("Attach an overview or individual sections, not both")
        self.core = core
        self.overview = overview
        self.system, self.cpu, self.memory = system, cpu, memory
        self.disk, self.gpu, self.status = disk, gpu, status
        self.history = history
        self.clock = clock
        self.theme_provider = theme_provider
        core.runtime_changed.connect(self.apply_runtime)
        core.language_changed.connect(self.retranslate)
        core.theme_changed.connect(self.refresh_style)
        if history is not None:
            history.set_history(core.history)
        self.retranslate()
        self.refresh_style()
        if core.latest is not None:
            self.apply_runtime(core.latest)

    @Slot(object)
    def apply_runtime(self, view):
        if self.overview is not None:
            self.overview.apply_runtime_view(view)
        else:
            if self.cpu is not None:
                self.cpu.update_stats(view.cpu_percents, view.cpu_ids)
            if self.memory is not None:
                self.memory.update_stats(view.memory)
            if self.disk is not None and view.disk is not None:
                self.disk.update_stats(view.disk)
            if self.gpu is not None and view.gpu_stats is not None:
                self.gpu.update_stats(view.gpu_stats)
            if self.status is not None:
                self.status.update_stats(view.pillow_status, view.cpu_temperature)
        if self.history is not None:
            self.history.refresh_history()

    @Slot()
    @Slot(str)
    def retranslate(self, _code=None):
        for panel in (self.overview, self.system, self.cpu, self.memory,
                      self.disk, self.gpu, self.status, self.history):
            if panel is not None:
                panel.update_texts(self.core.strings)

    @Slot()
    @Slot(str)
    def refresh_style(self, _code=None):
        theme = (self.theme_provider() if self.theme_provider is not None
                 else ThemeSelectorLogic.get_theme(self.core.current_theme))
        if self.overview is not None:
            self.overview.hero.apply_theme(theme)
            panels = (self.overview.cpu_section, self.overview.mem_section,
                      self.overview.disk_section, self.overview.gpu_section, self.overview.pillow_section)
        else:
            panels = (self.cpu, self.memory, self.disk, self.gpu, self.status)
        for panel in panels:
            if panel is not None:
                panel.apply_theme(theme)
        if self.history is not None:
            self.history.apply_theme(theme)
        if self.clock is not None:
            self.clock.apply_theme(theme)
