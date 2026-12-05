"""Regression coverage for hybrid CPUs and the responsive CPU view."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from core.monitor_cpu_topology import read_cpu_ids, read_cpu_topology
from core.monitor_settings_logic import SettingsLogic
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from gui.monitor_cpu_grid_model import CpuGridModel, grid_columns
from gui.monitor_cpu_grid_ui import CpuGridUI, load_color, theme_colors


class CpuTopologyTests(unittest.TestCase):
    def test_hybrid_14_cores_20_threads(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            stat = root / "stat"
            stat.write_text("cpu 0 0 0 0\n" + "".join(
                f"cpu{i} 1 2 3 4\n" for i in range(20)))
            ids = read_cpu_ids(stat)
            self.assertEqual(ids, tuple(range(20)))
            # Six two-thread cores, eight single-thread cores.
            for i in ids:
                topology = root / f"cpu{i}" / "topology"
                topology.mkdir(parents=True)
                siblings = f"{i % 6},{i % 6 + 6}" if i < 12 else str(i)
                (topology / "thread_siblings_list").write_text(siblings)
            rows = read_cpu_topology(ids, root)
            self.assertEqual(len(rows), 20)
            self.assertEqual(len({r["core"] for r in rows}), 14)
            self.assertEqual(rows[0]["core"], rows[6]["core"])
            self.assertEqual(rows[6]["thread"], 2)
            self.assertEqual(rows[19]["thread"], 1)

    def test_unknown_topology_does_not_invent_siblings(self):
        with TemporaryDirectory() as tmp:
            rows = read_cpu_topology([0, 3, 7], tmp)
            self.assertEqual([r["cpu_id"] for r in rows], [0, 3, 7])
            self.assertTrue(all(r["core"] is None and r["thread"] is None for r in rows))

    def test_grid_columns(self):
        self.assertEqual(grid_columns(20, 640), 10)
        self.assertEqual(grid_columns(8, 640), 4)
        self.assertEqual(grid_columns(4, 640), 2)
        self.assertEqual(grid_columns(1, 640), 1)
        self.assertEqual(grid_columns(20, 290), 5)
        self.assertEqual(grid_columns(128, 640), 11)


class CpuGridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_all_logical_threads_receive_samples(self):
        model = CpuGridModel({"physical_cores": 14, "logical_cores": 20}, {})
        self.assertEqual(model.rowCount(), 20)
        model.update_usage(list(range(20)))
        self.assertEqual([model.data(model.index(i, 0), model.UsageRole)
                          for i in range(20)], list(range(20)))

    @staticmethod
    def hybrid_info():
        return {"physical_cores": 14, "logical_cores": 20, "topology": [
            {"cpu_id": i, "core": i % 6 + 1 if i < 12 else i - 5,
             "thread": 1 if i < 6 or i >= 12 else 2}
            for i in range(20)]}

    def test_hybrid_groups_keep_independent_thread_loads(self):
        model = CpuGridModel(self.hybrid_info(), {})
        self.assertEqual(model.rowCount(), 14)
        model.update_usage([0, 100, 70], [0, 6, 12])
        self.assertEqual(model.data(model.index(0, 0), model.ThreadUsagesRole), [0, 100])
        self.assertEqual(model.data(model.index(0, 0), model.UsageRole), 50)
        self.assertEqual(model.data(model.index(6, 0), model.ThreadUsagesRole), [70])
        self.assertEqual(model.data(model.index(6, 0), model.UsageRole), 70)
        model.update_usage([90, -1], [6, 0])
        self.assertEqual(model.data(model.index(0, 0), model.ThreadUsagesRole), [-1, 90])
        self.assertEqual(model.data(model.index(0, 0), model.UsageRole), -1)

    def test_many_threads_per_core(self):
        model = CpuGridModel({"logical_cores": 8, "topology": [
            {"cpu_id": i, "core": 1, "thread": i+1} for i in range(8)]}, {})
        model.update_usage([10, 20, 30, 40, 50, 60, 70, 80])
        self.assertEqual(model.rowCount(), 1)
        self.assertEqual(model.data(model.index(0, 0), model.ThreadUsagesRole),
                         [10, 20, 30, 40, 50, 60, 70, 80])
        self.assertGreaterEqual(model.minimumCellWidth, 108)

    def test_sparse_ids_and_missing_samples(self):
        model = CpuGridModel({"logical_cores": 3, "topology": [
            {"cpu_id": n, "core": None, "thread": None} for n in (0, 3, 7)]}, {})
        model.update_usage([80, 20], [7, 0])
        self.assertEqual([model.data(model.index(i, 0), model.UsageRole)
                          for i in range(3)], [20, -1, 80])
        model.update_usage([1, 2, 3], [])
        self.assertTrue(all(model.data(model.index(i, 0), model.UsageRole) == -1
                            for i in range(3)))

    def test_load_bands_across_all_themes(self):
        for theme in ThemeSelectorLogic.get_theme_codes():
            colors = theme_colors(ThemeSelectorLogic.get_theme(theme), self.app.palette())
            self.assertEqual(load_color(0, colors), colors["loadLow"])
            self.assertEqual(load_color(49, colors), colors["loadLow"])
            self.assertEqual(load_color(50, colors), colors["loadMedium"])
            self.assertEqual(load_color(84, colors), colors["loadMedium"])
            self.assertEqual(load_color(85, colors), colors["loadHigh"])
            self.assertEqual(load_color(100, colors), colors["loadHigh"])
            self.assertEqual(len({colors[k].name() for k in
                                 ("loadLow", "loadMedium", "loadHigh")}), 3)

    def test_widget_fallback_and_theme_updates(self):
        with patch.dict(os.environ, {"AYOMONITOR_QTQUICK": "0"}):
            widget = CpuGridUI(self.hybrid_info(),
                               SettingsLogic.load_strings("pl"))
            try:
                self.assertEqual(widget.backend, "widgets")
                widget.resize(640, 170)
                widget.show()
                self.app.processEvents()
                widget.update_stats(([0, 49, 50, 84, 85, 100, -1] * 3)[:20])
                for theme in ThemeSelectorLogic.get_theme_codes():
                    widget.apply_theme(ThemeSelectorLogic.get_theme(theme))
                self.assertEqual(widget.model.rowCount(), 14)
                self.assertGreaterEqual(widget.fallback.gridSize().width(), 58)
                self.assertFalse(widget.grab().isNull())
            finally:
                widget.close()

    @unittest.skipUnless(os.environ.get("AYOMONITOR_QTQUICK") == "1",
                         "explicit Qt Quick integration run")
    def test_qtquick_grid_loads_and_displays_all_cores(self):
        widget = CpuGridUI(self.hybrid_info(),
                           SettingsLogic.load_strings("pl"))
        try:
            self.assertEqual(widget.backend, "qtquick")
            widget.resize(640, 170)
            widget.show()
            self.app.processEvents()
            widget.update_stats(([0, 49, 50, 84, 85, 100, 25] * 3)[:20])
            for theme in ThemeSelectorLogic.get_theme_codes():
                widget.apply_theme(ThemeSelectorLogic.get_theme(theme))
            self.app.processEvents()
            root = widget.quick.rootObject()
            from PySide6.QtCore import QObject
            grid = root.findChild(QObject, "cpuGrid")
            self.assertIsNotNone(grid)
            self.assertEqual(grid.property("count"), 14)
            self.assertEqual(grid.property("columns"), 7)
            self.assertFalse(widget.quick.grabFramebuffer().isNull())
            # Simulate the context model becoming unavailable during teardown.
            widget.quick.rootContext().setContextProperty("cpuModel", None)
            self.app.processEvents()
            self.assertEqual(grid.property("columns"), 1)
            self.assertEqual(grid.property("count"), 0)
            widget.quick.rootContext().setContextProperty("cpuModel", widget.model)
            self.app.processEvents()
            self.assertEqual(grid.property("count"), 14)
            self.assertEqual(grid.property("columns"), 7)
        finally:
            widget.close()


if __name__ == "__main__":
    unittest.main()
