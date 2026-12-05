"""Regression coverage for the AyoUP-style language selector."""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QDialog
from core.monitor_settings_logic import SettingsLogic
from gui.monitor_settings_language_ui import SettingsLanguageUI, SettingsLanguageOptionUI


class LanguageCabochonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_flags_selection_and_cancel(self):
        options = SettingsLogic.get_language_options()
        dialog = SettingsLanguageUI("dark", SettingsLogic.load_strings("pl"),
                                    options, current_language="pl")
        try:
            buttons = {b.code: b for b in dialog.findChildren(SettingsLanguageOptionUI)}
            self.assertEqual(len(buttons), len(options))
            self.assertTrue(all(b._flag_renderer.isValid() for b in buttons.values()))
            self.assertTrue(buttons["pl"]._selected)
            self.assertFalse(buttons["en"]._selected)
            self.assertIsNone(dialog.selected_language)
            dialog.on_hover(buttons["en"].flag, buttons["en"].native_name, "en")
            self.assertIn("English", dialog.info_label.text())
            dialog.on_hover(buttons["hi"].flag, buttons["hi"].native_name, "hi")
            self.assertIn("हिंदी", dialog.info_label.text())
            dialog.on_leave()
            self.assertIn("Polski", dialog.info_label.text())
            buttons["en"].click()
            self.assertEqual(dialog.selected_language, "en")
            self.assertEqual(dialog.result(), QDialog.Accepted)
        finally:
            dialog.close()
        cancelled = SettingsLanguageUI("system", {}, options, current_language="en")
        try:
            cancelled.reject()
            self.assertIsNone(cancelled.selected_language)
            self.assertEqual(cancelled.result(), QDialog.Rejected)
        finally:
            cancelled.close()
