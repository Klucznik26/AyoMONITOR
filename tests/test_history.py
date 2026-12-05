"""History retention, missing data and Qt integration."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from core.monitor_history import MonitorHistory
from PySide6.QtWidgets import QApplication
from gui.monitor_history_ui import HistoryUI
from gui.monitor_preview_ui import PreviewUI
from core.monitor_paths import resource_path


def view(cpu=(10, 30), gpu=None, temp=89, ram=48, ids=None):
    return SimpleNamespace(cpu_percents=cpu, gpu_stats=gpu, cpu_temperature=temp,
                           memory={"ram": {"percent": ram}}, cpu_ids=ids)


class HistoryTests(unittest.TestCase):
    def test_retention_and_gap(self):
        h = MonitorHistory()
        h.append(view(gpu=[{"gpu_util": 40}]), "nvidia", 0)
        h.append(view(), "nvidia", 1.5)
        self.assertEqual(h.series["gpu"][-1][1], 40)
        h.append(view(cpu=(), temp=None, ram=None), "nvidia", 80)
        self.assertEqual(h.series["cpu"][-1][1], None)
        self.assertEqual(h.series["gpu"][-1][1], None)
        self.assertTrue(all(t >= 20 for points in h.series.values() for t, _ in points))
        self.assertEqual(len(h.snapshot(dict(zip(h.KEYS, h.KEYS)))), 4)

    def test_generic_and_multi_gpu(self):
        h = MonitorHistory()
        h.append(view(gpu=[{"gpu_util": 0}]), "generic", 0)
        self.assertIsNone(h.series["gpu"][-1][1])
        h.append(view(gpu=[{"gpu_util": 12, "usage_available": True}]), "generic", 1)
        self.assertEqual(h.series["gpu"][-1][1], 12)
        h.append(view(gpu=[{"gpu_util": 35}, {"gpu_util": 65}]), "nvidia", 2)
        self.assertEqual(h.series["gpu"][-1][1], 65)
        h.append(view(ids=[]), "nvidia", 3)
        self.assertIsNone(h.series["cpu"][-1][1])


class HistoryUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_fallback_and_layout(self):
        with patch.dict(os.environ, {"AYOMONITOR_QTQUICK": "0"}):
            widget = PreviewUI(resource_path("assets"))
            try:
                widget.resize(270, 650)
                widget.show()
                self.app.processEvents()
                self.assertEqual(widget.top_glass.minimumHeight(), 155)
                self.assertEqual(widget.top_glass.maximumHeight(), 205)
                self.assertEqual(widget.bottom_glass.height(), 68)
                self.assertEqual(widget.history.backend, "widgets")
                widget.history.update_stats(view(), "nvidia")
                self.assertFalse(widget.history.grab().isNull())
            finally:
                widget.close()

    @unittest.skipUnless(os.environ.get("AYOMONITOR_QTQUICK") == "1",
                         "explicit Qt Quick integration run")
    def test_quick(self):
        widget = HistoryUI()
        try:
            self.assertEqual(widget.backend, "qtquick")
            widget.resize(230, 350)
            widget.show()
            widget.update_stats(view(gpu=[{"gpu_util": 30}]), "nvidia")
            self.app.processEvents()
            self.assertFalse(widget.quick.grabFramebuffer().isNull())
        finally:
            widget.close()
