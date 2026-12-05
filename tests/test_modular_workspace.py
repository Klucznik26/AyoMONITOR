"""Public API, reattachment and cooperative worker lifecycle smoke tests."""
import os
import unittest
from time import monotonic

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from ayomonitor_api import (MonitorCore, MonitorController, MonitorWorkspace,
                            CpuSection, MemorySection, HistoryUI)
from core.monitor_main_logic import MainLogic
from core.monitor_session_logic import MonitorSessionLogic
from tests.test_monitor_standard import FakeConfig, FakeEngine


class ModularWorkspaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def make_core(self):
        return MonitorCore(session=MonitorSessionLogic(MainLogic(FakeEngine(), FakeConfig())))

    def wait_for(self, condition):
        until = monotonic() + 4
        while not condition() and monotonic() < until:
            QCoreApplication.processEvents()
            QTest.qWait(10)
        self.assertTrue(condition())

    def test_independent_panels_and_reattach(self):
        core = self.make_core()
        cpu = CpuSection(core.strings, core.get_static_view().cpu_info)
        memory = MemorySection(core.strings)
        history = HistoryUI()
        ctl = MonitorController(core, cpu=cpu, memory=memory, history=history)
        try:
            core.refresh()
            self.wait_for(lambda: core.latest is not None)
            self.assertEqual(memory.ram_usage_bar.value(), 20)
            self.assertIs(history.history, core.history)
            count = len(core.history.series["cpu"])
            other = HistoryUI()
            ctl2 = MonitorController(core, history=other)
            self.assertIs(other.history, core.history)
            self.assertEqual(len(core.history.series["cpu"]), count)
            ctl2.deleteLater()
            other.close()
        finally:
            self.assertFalse(core.shutdown())
            self.wait_for(core.can_close)
            ctl.deleteLater()
            cpu.close()
            memory.close()
            history.close()

    def test_host_workspace_without_chrome(self):
        core = self.make_core()
        workspace = MonitorWorkspace(core=core, with_settings=False,
                                     with_clock=False, with_history=False,
                                     signature_factory=None, theme_provider=lambda: {})
        try:
            self.assertIsNone(workspace.settings_ui)
            self.assertIsNone(workspace.preview_ui.clock_widget)
            self.assertIsNone(workspace.preview_ui.history)
            self.assertIsNone(workspace.preview_ui.bottom_glass)
            self.assertIs(workspace.controller.core, core)
            self.assertTrue(core.shutdown())
        finally:
            workspace.close()

    def test_default_workspace_horizontal_geometry(self):
        core = self.make_core()
        workspace = MonitorWorkspace(core=core)
        try:
            layout = workspace.layout()
            margins = layout.contentsMargins()
            self.assertEqual((margins.left(), margins.top(),
                              margins.right(), margins.bottom()), (10, 10, 10, 10))
            self.assertEqual(layout.spacing(), 10)
            self.assertEqual(workspace.settings_ui.width(), 60)
            self.assertEqual(workspace.preview_ui.width(), 270)
            self.assertEqual(workspace.overview_ui.minimumWidth(), 680)
            self.assertEqual(margins.left() + margins.right()
                             + 2 * layout.spacing()
                             + workspace.settings_ui.minimumWidth()
                             + workspace.overview_ui.minimumWidth()
                             + workspace.preview_ui.minimumWidth(), 1050)
        finally:
            core.shutdown()
            workspace.close()
