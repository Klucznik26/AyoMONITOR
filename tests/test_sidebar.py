"""Sidebar geometry, SVG icons and fallback smoke test."""
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from core.monitor_paths import resource_path
from gui.monitor_settings_ui import SettingsUI
from gui.monitor_silver_orbit_ui import SilverOrbitController


class SidebarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_sidebar_fallback(self):
        with patch.dict(os.environ, {"AYOMONITOR_CARBON": "0"}):
            widget = SettingsUI(resource_path("assets"))
            try:
                widget.apply_theme({"bg_main": "#111111"})
                self.assertIsNone(widget._carbon_background)
                self.assertEqual(widget.width(), 60)
                for button in (widget.btn_lang, widget.btn_theme, widget.btn_close):
                    self.assertFalse(button.icon().isNull())
                    self.assertEqual(button.width(), 44)
                    self.assertTrue(SilverOrbitController._eligible(button))
                self.assertFalse(widget.grab().isNull())
            finally:
                widget.close()
