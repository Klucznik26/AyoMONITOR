from PySide6.QtWidgets import (
    QApplication,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtGui import QColor, QPainter, QPalette, QPen
from PySide6.QtCore import Qt
from gui.monitor_cpu_grid_ui import CpuGridUI, _color
from gui.monitor_usage_bar_ui import UsageBarUI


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
        layout.setSpacing(4)
        self.lbl_cpu_info = QLabel()
        self.lbl_cpu_info.setWordWrap(True)
        layout.addWidget(self.lbl_cpu_info)
        self.cpu_panel = CpuGridUI(cpu_info, strings, self)
        layout.addWidget(self.cpu_panel, 1)
        self.update_texts(strings)

    def update_texts(self, strings):
        self.setTitle(strings.get("cpu", "CPU"))
        physical = self.cpu_info.get("physical_cores") or "—"
        self.lbl_cpu_info.setText(
            f"{self.cpu_info['name']} | {strings.get('cores', 'Cores')}: "
            f"{physical}/{self.cpu_info['logical_cores']}"
        )
        self.cpu_panel.update_texts(strings)

    def update_stats(self, cpu_percents, cpu_ids=None):
        self.cpu_panel.update_stats(cpu_percents, cpu_ids)

    def apply_theme(self, theme):
        self.cpu_panel.apply_theme(theme)


class MemorySection(QGroupBox):
    def __init__(self, strings):
        super().__init__(strings.get("ram_swap", "RAM / SWAP"))
        self.layout = QFormLayout(self)
        self.layout.setVerticalSpacing(2)
        self.ram_usage_bar = UsageBarUI()
        self.ram_usage_bar.setRange(0, 100)
        self.ram_usage_bar.setTextVisible(True)
        self.ram_usage_bar.setFixedHeight(14)
        self.swap_usage_bar = UsageBarUI()
        self.swap_usage_bar.setRange(0, 100)
        self.swap_usage_bar.setTextVisible(True)
        self.swap_usage_bar.setFixedHeight(14)
        self.layout.addRow(f"{strings.get('ram', 'RAM')}:", self.ram_usage_bar)
        self.layout.addRow(f"{strings.get('swap', 'SWAP')}:", self.swap_usage_bar)

    def apply_theme(self, theme):
        self.ram_usage_bar.apply_theme(theme)
        self.swap_usage_bar.apply_theme(theme)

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
        self.disk_usage_bar = UsageBarUI()
        self.disk_usage_bar.setRange(0, 100)
        self.disk_usage_bar.setTextVisible(True)
        self.disk_usage_bar.setFixedHeight(14)
        self.layout.addRow(f"{strings.get('disk_used', 'Zajęte')}:", self.disk_usage_bar)

    def apply_theme(self, theme):
        self.disk_usage_bar.apply_theme(theme)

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
        gpu_bar = UsageBarUI()
        gpu_bar.setRange(0, 100)
        gpu_bar.setTextVisible(True)
        gpu_bar.setFixedHeight(14)
        vram_bar = UsageBarUI()
        vram_bar.setRange(0, 100)
        vram_bar.setTextVisible(True)
        vram_bar.setFixedHeight(14)
        self.layout.addRow(name, gpu_bar)
        self.layout.addRow(f"{strings.get('gpu_vram', 'VRAM')}:", vram_bar)
        self.gpu_widgets.append({"gpu_bar": gpu_bar, "vram_bar": vram_bar})

    def apply_theme(self, theme):
        for widget in self.gpu_widgets:
            widget['gpu_bar'].apply_theme(theme)
            widget['vram_bar'].apply_theme(theme)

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
        self._theme = {}
        self.setMinimumSize(110, 36)

    def apply_theme(self, theme):
        self._theme = dict(theme or {})
        self.update()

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

        painter.setPen(_color(self._theme.get('text', ''), QApplication.palette(),
                              QPalette.ColorRole.Text))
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

    def apply_theme(self, theme):
        self.status_badge.apply_theme(theme)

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
