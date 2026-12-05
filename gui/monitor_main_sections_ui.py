from PySide6.QtWidgets import (
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtCore import Qt
from gui.monitor_gauge_widgets import GaugeWidget


class SystemInfoSection(QGroupBox):
    def __init__(self, strings, system_info):
        super().__init__(strings.get("sys_info", "System"))
        self.system_info = system_info
        layout = QGridLayout(self)
        layout.setVerticalSpacing(2)
        self.lbl_distro = QLabel()
        self.lbl_kernel = QLabel()
        self.lbl_arch = QLabel()
        self.lbl_host = QLabel()
        layout.addWidget(self.lbl_distro, 0, 0)
        layout.addWidget(self.lbl_kernel, 0, 1)
        layout.addWidget(self.lbl_arch, 1, 0)
        layout.addWidget(self.lbl_host, 1, 1)
        self.update_texts(strings)

    def update_texts(self, strings):
        self.setTitle(strings.get("sys_info", "System"))
        self.lbl_distro.setText(f"{strings.get('distro', 'Distro')}: {self.system_info['distro']}")
        self.lbl_kernel.setText(f"{strings.get('kernel', 'Kernel')}: {self.system_info['kernel']}")
        self.lbl_arch.setText(f"{strings.get('arch', 'Arch')}: {self.system_info['arch']}")
        self.lbl_host.setText(f"{strings.get('host', 'Host')}: {self.system_info['host']}")


class CpuSection(QGroupBox):
    def __init__(self, strings, cpu_info):
        super().__init__(strings.get("cpu", "CPU"))
        self.cpu_info = cpu_info
        layout = QVBoxLayout(self)
        layout.setSpacing(1)
        self.lbl_cpu_info = QLabel()
        layout.addWidget(self.lbl_cpu_info)
        self.cpu_panel = QWidget(self)
        self.cpu_panel_layout = QVBoxLayout(self.cpu_panel)
        self.cpu_panel_layout.setContentsMargins(0, 2, 0, 0)
        self.cpu_panel_layout.setSpacing(4)
        self.grid_layout = QGridLayout()
        self.cpu_panel_layout.addLayout(self.grid_layout)
        layout.addWidget(self.cpu_panel)
        self.cpu_usage_bars = []
        self.core_title_labels = []
        logical_cores = int(self.cpu_info["logical_cores"] or 0)
        physical_cores = int(self.cpu_info["physical_cores"] or 0) or logical_cores
        threads_per_core = max(1, logical_cores // physical_cores) if physical_cores else 1
        self._physical_cores = physical_cores
        self._threads_per_core = threads_per_core
        self._apply_grid_spacing()
        core_frame_height = 134 if threads_per_core > 1 else 74
        for core_index in range(physical_cores):
            core_frame = QFrame(self.cpu_panel)
            core_frame.setObjectName("cpuCoreFrame")
            core_frame.setFixedHeight(core_frame_height)
            core_frame.setStyleSheet(
                "QFrame#cpuCoreFrame {"
                "border: 1px solid rgba(255, 255, 255, 0.12);"
                "border-radius: 8px;"
                "background: rgba(255, 255, 255, 0.02);"
                "}"
            )
            core_layout = QVBoxLayout(core_frame)
            core_layout.setContentsMargins(3, 2, 3, 1)
            core_layout.setSpacing(1)
            core_title = QLabel(core_frame)
            core_title.setAlignment(Qt.AlignCenter)
            core_title.setProperty("secondary", True)
            core_layout.addWidget(core_title)
            self.core_title_labels.append({"core_index": core_index, "label": core_title})
            for thread_index in range(threads_per_core):
                logical_index = core_index * threads_per_core + thread_index
                if logical_index >= logical_cores:
                    continue
                wrapper = QWidget(core_frame)
                wrapper_layout = QHBoxLayout(wrapper)
                wrapper_layout.setContentsMargins(0, 0, 0, 0)
                wrapper_layout.setSpacing(3)
                tag = QLabel(wrapper)
                tag.setAlignment(Qt.AlignCenter)
                tag.setProperty("secondary", True)
                tag.setFixedWidth(20)
                gauge = GaugeWidget(wrapper)
                wrapper_layout.addWidget(tag, 0)
                wrapper_layout.addWidget(gauge, 1)
                core_layout.addWidget(wrapper)
                self.cpu_usage_bars.append(
                    {
                        "logical_index": logical_index,
                        "core_index": core_index,
                        "thread_index": thread_index,
                        "label": tag,
                        "gauge": gauge,
                    }
                )
            self.grid_layout.addWidget(core_frame, 0, core_index)
        self.cpu_panel.setFixedHeight(core_frame_height + 10)
        self.update_texts(strings)

    def _apply_grid_spacing(self):
        physical_cores = max(1, int(self._physical_cores or 1))
        spacing = max(1, 8 - max(0, physical_cores - 4))
        self.grid_layout.setHorizontalSpacing(spacing)
        self.grid_layout.setVerticalSpacing(6)

    def update_texts(self, strings):
        self.setTitle(strings.get("cpu", "CPU"))
        self.lbl_cpu_info.setText(
            f"{self.cpu_info['name']} | {strings.get('cores', 'Rdzenie')}: "
            f"{self.cpu_info['physical_cores']}/{self.cpu_info['logical_cores']}"
        )
        for item in self.core_title_labels:
            item["label"].setText(f"{strings.get('core', 'Rdzeń')} {item['core_index'] + 1}")
        for item in self.cpu_usage_bars:
            item["label"].setText(f"T{item['thread_index'] + 1}")
            item["gauge"].setToolTip(
                f"{strings.get('core', 'Rdzeń')} {item['core_index'] + 1} / {strings.get('thread', 'Wątek')} {item['thread_index'] + 1}"
            )

    def update_stats(self, cpu_percents):
        for item in self.cpu_usage_bars:
            logical_index = item["logical_index"]
            if logical_index < len(cpu_percents):
                item["gauge"].setValue(int(cpu_percents[logical_index]))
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
        ram_percent = int(mem_data["ram"]["percent"])
        ram_text = f"%p% ({mem_data['ram']['text']})"
        swap_percent = int(mem_data["swap"]["percent"])
        swap_text = f"%p% ({mem_data['swap']['text']})"
        if self.ram_usage_bar.value() != ram_percent:
            self.ram_usage_bar.setValue(ram_percent)
        if self.ram_usage_bar.format() != ram_text:
            self.ram_usage_bar.setFormat(ram_text)
        if self.swap_usage_bar.value() != swap_percent:
            self.swap_usage_bar.setValue(swap_percent)
        if self.swap_usage_bar.format() != swap_text:
            self.swap_usage_bar.setFormat(swap_text)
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
        percent = int(disk_data["percent"])
        text = f"%p% ({disk_data['text']})"
        if self.disk_usage_bar.value() != percent:
            self.disk_usage_bar.setValue(percent)
        if self.disk_usage_bar.format() != text:
            self.disk_usage_bar.setFormat(text)
class GpuSection(QGroupBox):
    def __init__(self, strings, gpu_names, gpu_mode):
        super().__init__(strings.get("gpu", "GPU"))
        self.gpu_names = gpu_names
        self.gpu_mode = gpu_mode
        self.layout = QFormLayout(self)
        self.layout.setVerticalSpacing(2)
        self.gpu_widgets = []
        if self.gpu_names:
            for name in self.gpu_names:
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
        if not self.gpu_names:
            self.lbl_gpu_not_found.setText(strings.get("gpu_not_found", "Nie wykryto GPU..."))
        else:
            for widget in self.gpu_widgets:
                self.layout.labelForField(widget["vram_bar"]).setText(f"{strings.get('gpu_vram', 'VRAM')}:")

    def update_stats(self, gpu_stats):
        if not gpu_stats:
            return
        for i, stats in enumerate(gpu_stats):
            w = self.gpu_widgets[i]
            if w["gpu_bar"].value() != stats["gpu_util"]:
                w["gpu_bar"].setValue(stats["gpu_util"])
            if w["gpu_bar"].format() != "%p% (GPU)":
                w["gpu_bar"].setFormat("%p% (GPU)")
            if self.gpu_mode == "nvidia":
                vram_text = f"%p% ({stats['mem_used']}MiB / {stats['mem_total']}MiB)"
                if w["vram_bar"].value() != stats["mem_percent"]:
                    w["vram_bar"].setValue(stats["mem_percent"])
                if w["vram_bar"].format() != vram_text:
                    w["vram_bar"].setFormat(vram_text)
            else:
                if w["vram_bar"].value() != 0:
                    w["vram_bar"].setValue(0)
                if w["vram_bar"].format() != "N/A":
                    w["vram_bar"].setFormat("N/A")
class StatusBadgeWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._state = "ok"
        self._text = "OK"
        self.setMinimumSize(110, 36)

    def set_status(self, state: str, text: str):
        self._state = state or "ok"
        self._text = text or "OK"
        self.update()

    def sizeHint(self):
        return self.minimumSize()

    def _state_colors(self):
        if self._state == "missing":
            return QColor("#4B7ABF"), QColor(75, 122, 191, 26), QColor(75, 122, 191, 110)
        if self._state == "warn":
            return QColor("#C96A3A"), QColor(201, 106, 58, 28), QColor(201, 106, 58, 120)
        return QColor("#04E38A"), QColor(4, 227, 138, 24), QColor(4, 227, 138, 105)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        accent, fill, border = self._state_colors()
        rect = self.rect().adjusted(1, 1, -1, -1)
        painter.setPen(QPen(border, 1))
        painter.setBrush(fill)
        painter.drawRoundedRect(rect, 14, 14)

        indicator_rect = rect.adjusted(10, 10, -(rect.width() - 22), -10)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(accent)
        painter.drawRoundedRect(indicator_rect, 6, 6)

        painter.setPen(self.palette().color(self.foregroundRole()))
        font = painter.font()
        font.setPixelSize(12)
        font.setBold(True)
        painter.setFont(font)
        text_rect = rect.adjusted(30, 0, -12, 0)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self._text)


class PillowStatusSection(QGroupBox):
    def __init__(self, strings):
        super().__init__(strings.get("status_pillow", "Status (Pillow)"))
        layout = QHBoxLayout(self)
        layout.setSpacing(10)
        self.status_label = QLabel(strings.get("status_generating", "Generowanie..."))
        self.status_badge = StatusBadgeWidget()
        self.temp_label = QLabel()
        self.temp_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.temp_label.setMinimumWidth(88)
        self.temp_label.setObjectName("fileCountLabel")
        layout.addWidget(self.status_badge)
        layout.addWidget(self.status_label)
        layout.addStretch()
        layout.addWidget(self.temp_label, 0, Qt.AlignRight)
        self._last_strings = strings
        self._set_temperature(None)

    def update_texts(self, strings):
        self._last_strings = strings
        self.setTitle(strings.get("status_pillow", "Status (Pillow)"))
        if not self.status_label.text().strip():
            self.status_label.setText(strings.get("status_generating", "Generowanie..."))
        self._set_temperature(None)

    def _set_temperature(self, temperature):
        strings = self._last_strings or {}
        label = strings.get("cpu_temp", "CPU Temp")
        if temperature is None:
            value = strings.get("temp_unavailable", "N/A")
            color = self.palette().color(self.foregroundRole()).name()
        else:
            value = f"{temperature:.0f}°C"
            if temperature < 70:
                color = "#04E38A"
            elif temperature < 85:
                color = "#FF8A3D"
            else:
                color = "#9B1B30"
        self.temp_label.setText(f"{label}: {value}")
        self.temp_label.setStyleSheet(
            f"font-weight: 700; color: {color}; background: transparent; border: none;"
        )

    def update_stats(self, pillow_status, cpu_temperature=None):
        status_text = pillow_status.text.split(":", 1)[-1].strip() if ":" in pillow_status.text else pillow_status.text
        self.status_badge.set_status(pillow_status.state, status_text)
        if self.status_label.text() != pillow_status.text:
            self.status_label.setText(pillow_status.text)
        self._set_temperature(cpu_temperature)
