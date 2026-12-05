"""Smoke coverage for the AyoMONITOR signature footer."""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from gui.monitor_signature_ui import SignatureUI
from gui.monitor_preview_ui import PreviewUI
from core.monitor_paths import resource_path


class SignatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_signature_asset_and_fixed_height(self):
        widget = SignatureUI()
        try:
            self.assertTrue(widget._renderer.isValid())
            self.assertEqual(widget.minimumHeight(), 68)
            self.assertEqual(widget.maximumHeight(), 68)
            widget.resize(250, 68)
            widget.show()
            self.app.processEvents()
            self.assertTrue(widget._idle.isActive())
            self.assertFalse(widget.grab().isNull())
            widget.hide()
            self.assertFalse(widget._idle.isActive())
            self.assertFalse(widget._frames.isActive())
        finally:
            widget.close()

    def test_preview_uses_signature_and_keeps_middle_panel(self):
        widget = PreviewUI(resource_path("assets"))
        try:
            self.assertIsInstance(widget.bottom_glass, SignatureUI)
            self.assertIsNotNone(widget.mid_glass)
            self.assertIsNotNone(widget.clock_widget)
        finally:
            widget.close()
