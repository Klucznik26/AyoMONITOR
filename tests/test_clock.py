"""Silver clock geometry and contrast across shared palettes."""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from gui.monitor_clock_widgets import SevenSegmentClock


class SilverClockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_silver_clock_across_themes(self):
        clock = SevenSegmentClock()
        try:
            clock.resize(210, 96)
            clock._time_text = "14:44"
            for code in ThemeSelectorLogic.get_theme_codes():
                theme = ThemeSelectorLogic.get_theme(code)
                clock.apply_theme(theme)
                top, middle, bottom, inactive, glow = clock._segment_colors()
                self.assertGreater(QColor(top).lightnessF(), QColor(bottom).lightnessF())
                self.assertLess(inactive.alpha(), 30)
                self.assertLess(glow.alpha(), 35)
                image = clock.grab().toImage()
                self.assertFalse(image.isNull())
            clock.apply_theme(ThemeSelectorLogic.get_theme("light"))
            self.assertLess(QColor(clock._segment_colors()[1]).lightnessF(), 0.5)
            clock.apply_theme(ThemeSelectorLogic.get_theme("emerald"))
            self.assertGreater(QColor(clock._segment_colors()[1]).lightnessF(), 0.7)
        finally:
            clock.close()

    def test_smaller_separated_segments(self):
        clock = SevenSegmentClock()
        try:
            paths = clock._segment_paths(0, 0, 32, 70, 3.7)
            self.assertEqual(len(paths), 7)
            for i, path in enumerate(paths):
                self.assertFalse(path.isEmpty())
                for other in paths[i+1:]:
                    self.assertFalse(path.intersects(other))
        finally:
            clock.close()
