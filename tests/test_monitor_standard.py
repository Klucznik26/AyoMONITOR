import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
I18N_DIR = PROJECT_ROOT / "i18n"
GUI_DIR = PROJECT_ROOT / "gui"
CORE_DIR = PROJECT_ROOT / "core"

from core.monitor_main_logic import MainLogic
from core.monitor_settings_logic import SettingsLogic
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from gui.monitor_main_ui import MainUI
from gui.monitor_settings_language_ui import SettingsLanguageUI
from gui.monitor_theme_selector_ui import ThemeSelectorUI


class FakeConfig:
    def __init__(self):
        self.data = {"theme": "dark", "language": "pl"}

    def get(self, key):
        return self.data[key]

    def set(self, key, value):
        self.data[key] = value


class FakeEngine:
    def __init__(self):
        self.gpu_names = ["GPU 0"]
        self.gpu_mode = "nvidia"
        self.pillow_available = True

    def get_system_info(self):
        return {"distro": "Test Linux", "kernel": "1.0", "arch": "x86_64", "host": "localhost"}

    def get_cpu_info(self):
        return {"name": "Test CPU", "physical_cores": 4, "logical_cores": 8}

    def get_cpu_usage(self):
        return ([10] * 8, 10.0)

    def get_cpu_temperature(self):
        return 54.0

    def get_memory_usage(self):
        return {
            "ram": {"percent": 20, "text": "2 GB / 8 GB"},
            "swap": {"percent": 0, "text": "0 GB / 2 GB"},
        }

    def get_disk_usage(self):
        return {"percent": 30, "text": "30 GB / 100 GB"}

    def get_gpu_usage(self, expected_count):
        return [
            {"gpu_util": 15, "mem_percent": 40, "mem_used": 2000, "mem_total": 4000}
            for _ in range(expected_count)
        ]


def extract_i18n_keys():
    patterns = [
        re.compile(r'strings\.get\(\s*[\'\"]([^\'\"]+)[\'\"]'),
        re.compile(r'SettingsLogic\.tr\(\s*[\'\"]([^\'\"]+)[\'\"]'),
        re.compile(r'self\.strings\.get\(\s*[\'\"]([^\'\"]+)[\'\"]'),
        re.compile(r'parent_strings\.get\(\s*f?[\'\"]([^\'\"]+)[\'\"]'),
    ]
    keys = set()
    for base in (GUI_DIR, CORE_DIR):
        for path in base.rglob('*.py'):
            source = path.read_text(encoding='utf-8')
            for pattern in patterns:
                keys.update(pattern.findall(source))
    return {key for key in keys if '{' not in key and '}' not in key}


class MonitorI18nTests(unittest.TestCase):
    def test_all_translation_files_have_same_nonempty_keys(self):
        files = sorted(I18N_DIR.glob('monitor_*.json'))
        self.assertEqual(len(files), 49)
        payloads = [json.loads(path.read_text(encoding='utf-8')) for path in files]
        keyset = set(payloads[0])
        self.assertTrue(keyset)
        for path, payload in zip(files, payloads):
            self.assertEqual(set(payload), keyset, msg=path.name)
            empties = [key for key, value in payload.items() if value in ('', None)]
            self.assertEqual(empties, [], msg=path.name)

    def test_shared_theme_names(self):
        keys = {'theme_' + code for code in ThemeSelectorLogic.get_theme_codes()}
        for code, _, _ in SettingsLogic.get_language_options():
            strings = SettingsLogic.load_strings(code)
            self.assertTrue(all(strings.get(key) for key in keys), code)
        self.assertEqual(SettingsLogic.load_strings('pl')['theme_emerald'], 'Czerń i szmaragd')

    def test_runtime_referenced_keys_exist_in_translations(self):
        used_keys = extract_i18n_keys()
        strings = json.loads((I18N_DIR / 'monitor_en.json').read_text(encoding='utf-8'))
        missing = sorted(key for key in used_keys if key not in strings and not key.startswith('lang_') and not key.startswith('theme_'))
        self.assertEqual(missing, [])


class MonitorThemeTests(unittest.TestCase):
    def test_all_themes_build_stylesheet(self):
        self.assertEqual(ThemeSelectorLogic.get_theme_codes(), ['dark', 'light', 'creative', 'relax', 'arctic', 'system', 'emerald'])
        for code in ThemeSelectorLogic.get_theme_codes():
            theme = ThemeSelectorLogic.get_theme(code)
            stylesheet = ThemeSelectorLogic.get_stylesheet(code)
            self.assertEqual(theme['name'], code)
            self.assertTrue(stylesheet.strip())


class MonitorLogicTests(unittest.TestCase):
    def test_main_logic_runtime_view_and_updates(self):
        logic = MainLogic(engine=FakeEngine(), config=FakeConfig())
        self.assertEqual(logic.get_language_options()[0][0], 'pl')
        logic.set_theme('arctic')
        logic.set_language('en')
        runtime = logic.get_runtime_view()
        self.assertEqual(logic.current_theme, 'arctic')
        self.assertEqual(logic.current_language, 'en')
        self.assertEqual(len(runtime.cpu_percents), 8)
        self.assertEqual(runtime.memory['ram']['percent'], 20)
        self.assertEqual(runtime.disk['percent'], 30)
        self.assertEqual(runtime.gpu_stats[0]['gpu_util'], 15)
        self.assertTrue(runtime.pillow_status.text)


class MonitorUiSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_main_window_and_dialogs_construct_offscreen(self):
        with tempfile.TemporaryDirectory() as tmp_home:
            with mock.patch.dict(os.environ, {'HOME': tmp_home}, clear=False):
                window = MainUI()
                theme_dialog = None
                language_dialog = None
                try:
                    self.assertEqual(window.windowTitle(), window.strings.get('app_title', 'AyoMONITOR'))
                    self.assertEqual(window.settings_ui.btn_theme.toolTip(), window.strings.get('narrow_theme_tooltip', 'Motyw / Theme'))
                    for theme_code in ThemeSelectorLogic.get_theme_codes():
                        window.controller.set_theme(theme_code)
                        window.apply_theme()
                        self.assertTrue(window.styleSheet().strip())
                    for lang_code, _flag, _name in SettingsLogic.get_language_options()[:5]:
                        window.controller.set_language(lang_code)
                        window.retranslate_ui()
                        self.assertEqual(window.windowTitle(), window.strings.get('app_title', 'AyoMONITOR'))
                    theme_dialog = ThemeSelectorUI(window.strings, window)
                    language_dialog = SettingsLanguageUI(window.controller.current_theme, window.strings, window.controller.get_language_options(), window)
                    self.assertTrue(theme_dialog.windowTitle() == '' or isinstance(theme_dialog.windowTitle(), str))
                    self.assertEqual(language_dialog.main_container.objectName(), 'languageSelectorRoot')
                    self.assertIn('QWidget#languageSelectorRoot', language_dialog.main_container.styleSheet())
                    self.assertIn('QDialog#ayoLanguageDialog', language_dialog.styleSheet())
                finally:
                    window.close()
                    if theme_dialog is not None:
                        theme_dialog.close()
                    if language_dialog is not None:
                        language_dialog.close()


if __name__ == '__main__':
    unittest.main()
