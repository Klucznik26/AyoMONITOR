import unittest
from core.monitor_settings_logic import APP_VERSION, SettingsLogic

class ReleaseVersionTests(unittest.TestCase):
    def test_localized_titles_follow_app_version(self):
        for code, _, _ in SettingsLogic.get_language_options():
            with self.subTest(language=code):
                self.assertIn(APP_VERSION, SettingsLogic.load_strings(code)["app_title"])
