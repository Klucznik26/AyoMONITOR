import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QColor, QPalette
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from gui.monitor_system_header_ui import SystemHeaderUI, split_distro_name


class SystemHeaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_explicit_edition_only(self):
        self.assertEqual(split_distro_name("Fedora Linux 44 (KDE Plasma Desktop Edition)"),
                         ("Fedora Linux 44", "KDE Plasma Desktop Edition"))
        self.assertEqual(split_distro_name("Debian GNU/Linux 13"), ("Debian GNU/Linux 13", ""))
        self.assertEqual(split_distro_name(""), ("", ""))

    def test_header_across_palettes(self):
        header = SystemHeaderUI()
        try:
            header.resize(650, 78)
            header.set_distro("Fedora Linux 44 (KDE Plasma Desktop Edition)")
            header.show()
            self.app.processEvents()
            self.assertEqual(header.title.text(), "FEDORA LINUX 44")
            self.assertEqual(header.subtitle.text(), "KDE PLASMA DESKTOP EDITION")
            self.assertEqual(header.title.font().pixelSize(), 24)
            self.assertEqual(header.subtitle.font().pixelSize(), 13)
            for code in ThemeSelectorLogic.get_theme_codes():
                header.apply_theme(ThemeSelectorLogic.get_theme(code))
                self.app.processEvents()
                self.assertIn("qlineargradient", header.styleSheet())
                self.assertEqual(header.height(), 78)
                self.assertFalse(header.grab().isNull())
            header.set_distro("Debian GNU/Linux 13")
            self.assertTrue(header.subtitle.isHidden())
            self.assertEqual(header.title.text(), "DEBIAN GNU/LINUX 13")
            header.set_distro("Very long distribution name " * 20)
            self.assertLess(len(header.title.text()), len(header.title.full_text))
            self.assertTrue(header.title.toolTip().startswith("Very long"))
        finally:
            header.close()

    def test_system_header_uses_native_palette_not_transparent_widget_base(self):
        original = QApplication.palette()
        header = SystemHeaderUI()
        try:
            native = QPalette(original)
            native.setColor(QPalette.ColorRole.Base, QColor("#ffffff"))
            native.setColor(QPalette.ColorRole.Text, QColor("#222222"))
            QApplication.setPalette(native)
            local = header.palette()
            local.setColor(QPalette.ColorRole.Base, QColor(0, 0, 0, 0))
            header.setPalette(local)
            header.apply_theme(ThemeSelectorLogic.get_theme("system"))
            self.assertIn("stop:0.55 #ffffff", header.styleSheet())
            self.assertIn("color: #222222", header.styleSheet())
        finally:
            header.close()
            QApplication.setPalette(original)
