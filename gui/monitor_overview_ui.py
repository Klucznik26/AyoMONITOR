from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from gui.monitor_main_sections_ui import (
    CpuSection,
    DiskSection,
    GpuSection,
    MemorySection,
    PillowStatusSection,
    SystemInfoSection,
)


class OverviewUI(QFrame):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.strings = controller.strings
        self.static_view = controller.get_static_view()
        self.setObjectName('leftPanel')
        self.setMinimumWidth(690)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 8, 15, 8)
        layout.setSpacing(3)

        self.hero = QFrame()
        self.hero.setObjectName('heroPanel')
        self.hero.setMinimumHeight(78)
        self.hero.setMaximumHeight(78)
        hero_layout = QVBoxLayout(self.hero)
        hero_layout.setContentsMargins(16, 4, 16, 4)
        self.title = QLabel()
        self.title.setObjectName('heroDistro')
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setWordWrap(True)
        hero_layout.addWidget(self.title)
        layout.addWidget(self.hero)

        self.sys_section = SystemInfoSection(self.strings, self.static_view.system_info)
        self.cpu_section = CpuSection(self.strings, self.static_view.cpu_info)
        self.mem_section = MemorySection(self.strings)
        self.disk_section = DiskSection(self.strings)
        self.gpu_section = GpuSection(self.strings, self.static_view.gpu_names, self.static_view.gpu_mode)
        self.pillow_section = PillowStatusSection(self.strings)

        layout.addWidget(self.sys_section)
        layout.addWidget(self.cpu_section, 1)
        layout.addWidget(self.mem_section)
        layout.addWidget(self.disk_section)
        layout.addWidget(self.gpu_section)
        layout.addWidget(self.pillow_section)
        self.retranslate_ui()

    def retranslate_ui(self):
        distro_name = self.static_view.system_info.get('distro') or self.strings.get('sys_info', 'System')
        self.title.setText(distro_name)
        self.sys_section.update_texts(self.strings)
        self.cpu_section.update_texts(self.strings)
        self.mem_section.update_texts(self.strings)
        self.disk_section.update_texts(self.strings)
        self.gpu_section.update_texts(self.strings)
        self.pillow_section.update_texts(self.strings)

    def update_texts(self, strings):
        self.strings = strings
        self.retranslate_ui()

    def apply_runtime_view(self, runtime_view):
        self.cpu_section.update_stats(runtime_view.cpu_percents, runtime_view.cpu_ids)
        self.mem_section.update_stats(runtime_view.memory)
        if runtime_view.disk is not None:
            self.disk_section.update_stats(runtime_view.disk)
        if runtime_view.gpu_stats is not None:
            self.gpu_section.update_stats(runtime_view.gpu_stats)
        self.pillow_section.update_stats(runtime_view.pillow_status, runtime_view.cpu_temperature)

    def refresh_stats(self):
        self.apply_runtime_view(self.controller.get_runtime_view())
