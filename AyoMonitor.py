import sys
import os
import json
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel, 
                               QHBoxLayout)
from PySide6.QtCore import QTimer, Qt

from monitor_engine import MonitorEngine
from theme_manager import ThemeManager
from settings_dialog import SettingsDialog
from narrow_panel import NarrowPanel
from language_dialog import LanguageDialog
from config_manager import ConfigManager
from sections import (SystemInfoSection, CpuSection, MemorySection,
                      DiskSection, GpuSection, PillowStatusSection)

class SystemMonitor(QWidget):
    def __init__(self):
        super().__init__()

        self.resize(520, 680)
        self.setObjectName("main_widget")

        self._init_core_components()
        self._init_ui()
        self._connect_signals()
        self._start_update_timer()

        self.update_stats()

    def _init_core_components(self):
        """Inicjalizuje silnik, konfigurację i dane językowe."""
        self.engine = MonitorEngine()
        self.config = ConfigManager()
        self.current_theme = self.config.get("theme")
        self.current_language = self.config.get("language")
        self.strings = {}
        self._load_string_data(self.current_language)

    def _init_ui(self):
        """Tworzy i układa wszystkie widgety interfejsu użytkownika."""
        self.top_layout = QHBoxLayout(self)
        self.top_layout.setSpacing(10)
        self.top_layout.setContentsMargins(15, 15, 15, 15)

        self.narrow_panel = NarrowPanel()
        self.top_layout.addWidget(self.narrow_panel)

        self.main_layout = QVBoxLayout()
        self.main_layout.setSpacing(10)
        self.top_layout.addLayout(self.main_layout)

        self.sys_section = SystemInfoSection(self.engine, self.strings)
        self.cpu_section = CpuSection(self.engine, self.strings)
        self.mem_section = MemorySection(self.strings)
        self.disk_section = DiskSection(self.strings)
        self.gpu_section = GpuSection(self.engine, self.strings)
        self.pillow_section = PillowStatusSection(self.strings)

        self.main_layout.addWidget(self.sys_section)
        self.main_layout.addWidget(self.cpu_section)
        self.main_layout.addWidget(self.mem_section)
        self.main_layout.addWidget(self.disk_section)
        self.main_layout.addWidget(self.gpu_section)
        self.main_layout.addWidget(self.pillow_section)

        self.update_texts()
        self.apply_theme()

    def _connect_signals(self):
        """Łączy sygnały z odpowiednimi slotami."""
        self.narrow_panel.btn_close.clicked.connect(self.close)
        self.narrow_panel.btn_theme.clicked.connect(self.open_settings)
        self.narrow_panel.btn_lang.clicked.connect(self.open_language)

    def _start_update_timer(self):
        """Uruchamia timer do cyklicznego odświeżania statystyk."""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(1000)

    def _load_string_data(self, lang_code):
        self.strings = {}
        try:
            i18n_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "i18n", f"{lang_code}.json")
            if not os.path.exists(i18n_path):
                i18n_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "i18n", "en.json")
            if os.path.exists(i18n_path):
                with open(i18n_path, "r", encoding="utf-8") as f:
                    self.strings = json.load(f)
        except Exception as e:
            print(f"Błąd ładowania języka {lang_code}: {e}")

    def load_language(self, lang_code):
        self._load_string_data(lang_code)
        self.update_texts()

    def get_string(self, key, default):
        return self.strings.get(key, default)

    def update_texts(self):
        self.setWindowTitle(self.get_string("app_title", "AyoMONITOR - Monitor Podzespołów"))

        if hasattr(self, 'narrow_panel'):
            self.narrow_panel.btn_logo.setToolTip(self.get_string("narrow_logo_tooltip", "AyoMONITOR Info"))
            self.narrow_panel.btn_lang.setToolTip(self.get_string("narrow_lang_tooltip", "Język / Language"))
            self.narrow_panel.btn_theme.setToolTip(self.get_string("narrow_theme_tooltip", "Motyw / Theme"))
            self.narrow_panel.btn_close.setToolTip(self.get_string("narrow_close_tooltip", "Zamknij program"))

        if hasattr(self, 'sys_section'):
            self.sys_section.update_texts(self.strings)
            self.cpu_section.update_texts(self.strings)
            self.mem_section.update_texts(self.strings)
            self.disk_section.update_texts(self.strings)
            self.gpu_section.update_texts(self.strings)
            self.pillow_section.update_texts(self.strings)

    def apply_theme(self):
        self.setStyleSheet(ThemeManager.get_stylesheet(self.current_theme))

    def _open_config_dialog(self, dialog_class, current_value_attr, config_key, result_attr, apply_callback):
        """Generyczna metoda do otwierania dialogów konfiguracyjnych."""
        dialog = dialog_class(self.current_theme, self)
        if dialog.exec():
            new_value = getattr(dialog, result_attr)
            current_value = getattr(self, current_value_attr)
            if new_value and new_value != current_value:
                setattr(self, current_value_attr, new_value)
                self.config.set(config_key, new_value)
                apply_callback(new_value)

    def open_settings(self):
        self._open_config_dialog(
            dialog_class=SettingsDialog,
            current_value_attr='current_theme',
            config_key='theme',
            result_attr='selected_theme',
            apply_callback=lambda _: self.apply_theme()
        )

    def open_language(self):
        self._open_config_dialog(
            dialog_class=LanguageDialog,
            current_value_attr='current_language',
            config_key='language',
            result_attr='selected_language',
            apply_callback=self.load_language
        )

    def update_stats(self):
        cpu_percents, avg_cpu = self.engine.get_cpu_usage()
        self.cpu_section.update_stats(cpu_percents)
        self.mem_section.update_stats(self.engine.get_memory_usage())
        self.disk_section.update_stats(self.engine.get_disk_usage())
        self.gpu_section.update_stats(self.engine.get_gpu_usage(len(self.gpu_section.gpu_widgets)))
        self.pillow_section.update_stats(avg_cpu, self.engine, self.strings)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SystemMonitor()
    window.show()
    sys.exit(app.exec())
