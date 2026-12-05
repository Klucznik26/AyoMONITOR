"""CPU tile model shared by Qt Quick and the widget fallback."""
from PySide6.QtCore import QAbstractListModel, QModelIndex, Qt
from math import ceil, isfinite


def grid_columns(count, width):
    return max(1, min(ceil(max(1, count) / 2), max(1, int(width) // 58)))


class CpuGridModel(QAbstractListModel):
    CpuRole = int(Qt.ItemDataRole.UserRole) + 1
    CoreRole = CpuRole + 1
    UsageRole = CpuRole + 2
    TipRole = CpuRole + 3

    def __init__(self, cpu_info, strings, parent=None):
        super().__init__(parent)
        count = int(cpu_info.get("logical_cores") or 0)
        topology = cpu_info.get("topology") or [
            {"cpu_id": n, "core": None, "thread": None} for n in range(count)
        ]
        self.rows = [dict(row, usage=-1) for row in topology]
        self.ids = [row["cpu_id"] for row in self.rows]
        self.strings = strings

    def roleNames(self):
        return {self.CpuRole: b"cpuLabel", self.CoreRole: b"coreLabel",
                self.UsageRole: b"usage", self.TipRole: b"tooltipText"}

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self.rows):
            return None
        row = self.rows[index.row()]
        cpu = f"CPU {row['cpu_id']}"
        core = f"C{row['core']}·T{row['thread']}" if row["core"] is not None else ""
        if role in (self.CpuRole, Qt.ItemDataRole.DisplayRole):
            return cpu
        if role == self.CoreRole:
            return core
        if role == self.UsageRole:
            return row["usage"]
        if role in (self.TipRole, Qt.ItemDataRole.ToolTipRole):
            tip = cpu
            if row["core"] is not None:
                tip += (f" — {self.strings.get('core', 'Core')} {row['core']}"
                        f" / {self.strings.get('thread', 'Thread')} {row['thread']}")
            return tip
        return None

    def update_texts(self, strings):
        self.strings = strings
        if self.rows:
            self.dataChanged.emit(self.index(0, 0), self.index(len(self.rows) - 1, 0),
                                  [self.TipRole, int(Qt.ItemDataRole.ToolTipRole)])

    def update_usage(self, percents, cpu_ids=None):
        if cpu_ids is None:
            cpu_ids = self.ids if len(percents) == len(self.ids) else []
        samples = dict(zip(cpu_ids, percents)) if len(cpu_ids) == len(percents) else {}
        for i, row in enumerate(self.rows):
            raw = samples.get(row["cpu_id"])
            try:
                value = max(0, min(100, round(float(raw)))) if isfinite(float(raw)) else -1
            except (TypeError, ValueError, OverflowError):
                value = -1
            if value != row["usage"]:
                row["usage"] = value
                index = self.index(i, 0)
                self.dataChanged.emit(index, index, [self.UsageRole])
