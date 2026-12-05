"""Regression coverage for AyoUP-style theme picker."""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QDialog
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from gui.monitor_theme_selector_ui import ThemeSelectorUI
from gui.monitor_silver_orbit_ui import SilverOrbitController


class ThemeCabochonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_hover_select_and_apply(self):
        dialog = ThemeSelectorUI({"btn_apply": "Zastosuj", "theme_light": "Jasny"})
        selected = []
        dialog.theme_selected.connect(selected.append)
        try:
            self.assertEqual(list(dialog.options), ThemeSelectorLogic.get_theme_codes())
            self.assertTrue(all(b._flag_renderer.isValid() for b in dialog.options.values()))
            self.assertTrue(all(SilverOrbitController._eligible(b) for b in dialog.options.values()))
            self.assertEqual(dialog.btn_confirm.text(), "Zastosuj")
            self.assertTrue(dialog.options["dark"]._selected)
            dialog.on_hover("light", "Jasny", "light")
            self.assertEqual(dialog.info_label.text(), "Jasny")
            self.assertEqual(dialog.preview_theme, "dark")
            self.assertEqual(selected, [])
            dialog.on_leave()
            self.assertEqual(dialog.info_label.text(), dialog.names["dark"])
            for code in dialog.options:
                dialog.on_theme_clicked(code)
                self.assertEqual(dialog.preview_theme, code)
                self.assertEqual([k for k, b in dialog.options.items() if b._selected], [code])
            dialog.options["light"].click()
            self.assertEqual(selected, [])
            dialog.btn_confirm.click()
            self.assertEqual(selected, ["light"])
            self.assertEqual(dialog.result(), QDialog.Accepted)
        finally:
            dialog.close()

    def test_cancel_does_not_apply(self):
        dialog = ThemeSelectorUI()
        selected = []
        dialog.theme_selected.connect(selected.append)
        try:
            dialog.on_theme_clicked("arctic")
            dialog.reject()
            self.assertEqual(selected, [])
            self.assertEqual(dialog.current_theme, "dark")
            self.assertEqual(dialog.result(), QDialog.Rejected)
        finally:
            dialog.close()
