"""Semantic gradient rendering and integration checks."""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from gui.monitor_usage_bar_ui import UsageBarUI
from gui.monitor_main_sections_ui import MemorySection, DiskSection, GpuSection


class UsageBarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_fixed_scale_gradient_and_all_themes(self):
        bar = UsageBarUI()
        try:
            bar.resize(320, 14)
            bar.setTextVisible(False)
            for code in ThemeSelectorLogic.get_theme_codes():
                bar.apply_theme(ThemeSelectorLogic.get_theme(code))
                bar.setValue(40)
                image = bar.grab().toImage()
                low = image.pixelColor(30, 7)
                high = image.pixelColor(110, 7)
                self.assertGreater(low.green(), low.red())
                self.assertGreater(high.green(), high.red())
                self.assertNotEqual(low.name(), high.name())
                bar.setValue(100)
                image = bar.grab().toImage()
                self.assertEqual(image.pixelColor(30, 7).name(), low.name())
                end = image.pixelColor(305, 7)
                self.assertGreater(end.red(), end.green())
                bar.setValue(0)
                self.assertEqual(bar.value(), 0)
                self.assertNotEqual(bar.grab().toImage().pixelColor(30, 7).name(), low.name())
        finally:
            bar.close()

    def test_all_resource_sections_use_usage_bars(self):
        memory = MemorySection({})
        disk = DiskSection({})
        gpu = GpuSection({}, ["GPU"], "nvidia")
        try:
            for panel in (memory, disk, gpu):
                panel.apply_theme(ThemeSelectorLogic.get_theme("creative"))
            memory.update_stats({"ram": {"percent": 52, "text": "8 / 16 GB"},
                                 "swap": {"percent": 12, "text": "1 / 8 GB"}})
            disk.update_stats({"percent": 40, "text": "400 / 1000 GB"})
            gpu.update_stats([{"gpu_util": 25, "mem_percent": 60,
                               "mem_used": 600, "mem_total": 1000}])
            bars = memory.findChildren(UsageBarUI) + disk.findChildren(UsageBarUI) + gpu.findChildren(UsageBarUI)
            self.assertEqual(len(bars), 5)
            self.assertEqual([b.value() for b in bars], [52, 12, 40, 25, 60])
            self.assertTrue(all(b._theme["name"] == "creative" for b in bars))
            self.assertIn("52%", memory.ram_usage_bar.text())
        finally:
            for panel in (memory, disk, gpu):
                panel.close()
