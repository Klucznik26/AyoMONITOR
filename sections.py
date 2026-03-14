from PySide6.QtWidgets import (QGroupBox, QGridLayout, QVBoxLayout, QLabel, 
                               QProgressBar, QFormLayout, QHBoxLayout)
from PySide6.QtGui import QPixmap, QImage

from gauge_widget import GaugeWidget

class SystemInfoSection(QGroupBox):
    def __init__(self, engine, strings):
        super().__init__(strings.get("sys_info", "System"))
        self.engine = engine
        layout = QGridLayout(self)
        layout.setVerticalSpacing(2)
        sys_info = self.engine.get_system_info()
        self.lbl_distro = QLabel(f"{strings.get('distro', 'Distro')}: {sys_info['distro']}")
        self.lbl_kernel = QLabel(f"{strings.get('kernel', 'Kernel')}: {sys_info['kernel']}")
        self.lbl_arch = QLabel(f"{strings.get('arch', 'Arch')}: {sys_info['arch']}")
        self.lbl_host = QLabel(f"{strings.get('host', 'Host')}: {sys_info['host']}")
        layout.addWidget(self.lbl_distro, 0, 0)
        layout.addWidget(self.lbl_kernel, 0, 1)
        layout.addWidget(self.lbl_arch, 1, 0)
        layout.addWidget(self.lbl_host, 1, 1)

    def update_texts(self, strings):
        self.setTitle(strings.get("sys_info", "System"))
        sys_info = self.engine.get_system_info()
        self.lbl_distro.setText(f"{strings.get('distro', 'Distro')}: {sys_info['distro']}")
        self.lbl_kernel.setText(f"{strings.get('kernel', 'Kernel')}: {sys_info['kernel']}")
        self.lbl_arch.setText(f"{strings.get('arch', 'Arch')}: {sys_info['arch']}")
        self.lbl_host.setText(f"{strings.get('host', 'Host')}: {sys_info['host']}")

class CpuSection(QGroupBox):
    def __init__(self, engine, strings):
        super().__init__(strings.get("cpu", "CPU"))
        self.engine = engine
        layout = QVBoxLayout(self)
        layout.setSpacing(2)
        cpu_info = self.engine.get_cpu_info()
        self.lbl_cpu_info = QLabel(f"{cpu_info['name']} | {strings.get('cores', 'Rdzenie')}: {cpu_info['physical_cores']}/{cpu_info['logical_cores']}")
        layout.addWidget(self.lbl_cpu_info)
        grid_layout = QGridLayout()
        grid_layout.setSpacing(6)
        self.cpu_usage_bars = []
        cpu_count = cpu_info['logical_cores']
        cols = 4
        for i in range(cpu_count):
            gauge = GaugeWidget()
            gauge.setToolTip(f"{strings.get('core', 'Rdzeń')} {i+1}")
            self.cpu_usage_bars.append(gauge)
            grid_layout.addWidget(gauge, i // cols, i % cols)
        layout.addLayout(grid_layout)

    def update_texts(self, strings):
        self.setTitle(strings.get("cpu", "CPU"))
        cpu_info = self.engine.get_cpu_info()
        self.lbl_cpu_info.setText(f"{cpu_info['name']} | {strings.get('cores', 'Rdzenie')}: {cpu_info['physical_cores']}/{cpu_info['logical_cores']}")
        for i, bar in enumerate(self.cpu_usage_bars):
            bar.setToolTip(f"{strings.get('core', 'Rdzeń')} {i+1}")

    def update_stats(self, cpu_percents):
        for bar, val in zip(self.cpu_usage_bars, cpu_percents):
            bar.setValue(int(val))

class MemorySection(QGroupBox):
    def __init__(self, strings):
        super().__init__(strings.get("ram_swap", "RAM / SWAP"))
        self.layout = QFormLayout(self)
        self.layout.setVerticalSpacing(2)
        self.ram_usage_bar = QProgressBar()
        self.ram_usage_bar.setRange(0, 100)
        self.ram_usage_bar.setTextVisible(True)
        self.ram_usage_bar.setFixedHeight(14)
        self.swap_usage_bar = QProgressBar()
        self.swap_usage_bar.setRange(0, 100)
        self.swap_usage_bar.setTextVisible(True)
        self.swap_usage_bar.setFixedHeight(14)
        self.layout.addRow(f"{strings.get('ram', 'RAM')}:", self.ram_usage_bar)
        self.layout.addRow(f"{strings.get('swap', 'SWAP')}:", self.swap_usage_bar)

    def update_texts(self, strings):
        self.setTitle(strings.get("ram_swap", "RAM / SWAP"))
        self.layout.labelForField(self.ram_usage_bar).setText(f"{strings.get('ram', 'RAM')}:")
        self.layout.labelForField(self.swap_usage_bar).setText(f"{strings.get('swap', 'SWAP')}:")

    def update_stats(self, mem_data):
        self.ram_usage_bar.setValue(int(mem_data["ram"]["percent"]))
        self.ram_usage_bar.setFormat(f"%p% ({mem_data['ram']['text']})")
        self.swap_usage_bar.setValue(int(mem_data["swap"]["percent"]))
        self.swap_usage_bar.setFormat(f"%p% ({mem_data['swap']['text']})")

class DiskSection(QGroupBox):
    def __init__(self, strings):
        super().__init__(strings.get("disk", "Dysk (/)"))
        self.layout = QFormLayout(self)
        self.layout.setVerticalSpacing(2)
        self.disk_usage_bar = QProgressBar()
        self.disk_usage_bar.setRange(0, 100)
        self.disk_usage_bar.setTextVisible(True)
        self.disk_usage_bar.setFixedHeight(14)
        self.layout.addRow(f"{strings.get('disk_used', 'Zajęte')}:", self.disk_usage_bar)

    def update_texts(self, strings):
        self.setTitle(strings.get("disk", "Dysk (/)"))
        self.layout.labelForField(self.disk_usage_bar).setText(f"{strings.get('disk_used', 'Zajęte')}:")

    def update_stats(self, disk_data):
        self.disk_usage_bar.setValue(int(disk_data["percent"]))
        self.disk_usage_bar.setFormat(f"%p% ({disk_data['text']})")

class GpuSection(QGroupBox):
    def __init__(self, engine, strings):
        super().__init__(strings.get("gpu", "GPU"))
        self.engine = engine
        self.layout = QFormLayout(self)
        self.layout.setVerticalSpacing(2)
        self.gpu_widgets = []
        if self.engine.gpu_names:
            for i, name in enumerate(self.engine.gpu_names):
                self._add_gpu_widget(name, strings)
        else:
            self.lbl_gpu_not_found = QLabel(strings.get("gpu_not_found", "Nie wykryto GPU..."))
            self.layout.addRow(self.lbl_gpu_not_found)

    def _add_gpu_widget(self, name, strings):
        gpu_bar = QProgressBar()
        gpu_bar.setRange(0, 100)
        gpu_bar.setTextVisible(True)
        gpu_bar.setFixedHeight(14)
        vram_bar = QProgressBar()
        vram_bar.setRange(0, 100)
        vram_bar.setTextVisible(True)
        vram_bar.setFixedHeight(14)
        self.layout.addRow(name, gpu_bar)
        self.layout.addRow(f"{strings.get('gpu_vram', 'VRAM')}:", vram_bar)
        self.gpu_widgets.append({"gpu_bar": gpu_bar, "vram_bar": vram_bar})

    def update_texts(self, strings):
        self.setTitle(strings.get("gpu", "GPU"))
        if not self.engine.gpu_names:
            self.lbl_gpu_not_found.setText(strings.get("gpu_not_found", "Nie wykryto GPU..."))
        else:
            for widget in self.gpu_widgets:
                self.layout.labelForField(widget['vram_bar']).setText(f"{strings.get('gpu_vram', 'VRAM')}:")

    def update_stats(self, gpu_stats):
        for i, stats in enumerate(gpu_stats):
            w = self.gpu_widgets[i]
            w["gpu_bar"].setValue(stats["gpu_util"])
            w["gpu_bar"].setFormat("%p% (GPU)")
            if self.engine.gpu_mode == "nvidia":
                w["vram_bar"].setValue(stats["mem_percent"])
                w["vram_bar"].setFormat(f"%p% ({stats['mem_used']}MiB / {stats['mem_total']}MiB)")
            else:
                w["vram_bar"].setValue(0)
                w["vram_bar"].setFormat("N/A")

class PillowStatusSection(QGroupBox):
    def __init__(self, strings):
        super().__init__(strings.get("status_pillow", "Status (Pillow)"))
        layout = QHBoxLayout(self)
        self.status_label = QLabel("Generowanie...")
        self.icon_label = QLabel()
        layout.addWidget(self.icon_label)
        layout.addWidget(self.status_label)
        layout.addStretch()

    def update_texts(self, strings):
        self.setTitle(strings.get("status_pillow", "Status (Pillow)"))

    def update_stats(self, avg_cpu, engine, strings):
        if not engine.pillow_available:
            self.icon_label.clear()
            self.status_label.setText("Pillow not installed")
            return

        icon_data, size = engine.generate_status_icon_data(avg_cpu)
        qimage = QImage(icon_data, size[0], size[1], QImage.Format.Format_RGBA8888)
        self.icon_label.setPixmap(QPixmap.fromImage(qimage))
        state_str = strings.get("status_high_load", "Wysokie obciążenie") if avg_cpu > 80 else strings.get("status_ok", "OK")
        self.status_label.setText(f"{strings.get('status_system', 'Stan systemu')}: {state_str}")
