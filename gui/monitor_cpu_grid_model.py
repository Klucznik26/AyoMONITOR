"""Physical-core tile model shared by Qt Quick and the widget fallback."""
from math import ceil, isfinite
from PySide6.QtCore import QAbstractListModel, QModelIndex, Qt, Property


def grid_columns(count, width, minimum=58):
    return max(1, min(ceil(max(1, count) / 2), max(1, int(width) // minimum)))


class CpuGridModel(QAbstractListModel):
    CpuRole = int(Qt.ItemDataRole.UserRole) + 1
    CoreRole = CpuRole + 1
    UsageRole = CpuRole + 2
    TipRole = CpuRole + 3
    ThreadUsagesRole = CpuRole + 4

    def __init__(self, cpu_info, strings, parent=None):
        super().__init__(parent)
        count = int(cpu_info.get("logical_cores") or 0)
        topology = cpu_info.get("topology") or [
            {"cpu_id": n, "core": None, "thread": None} for n in range(count)
        ]
        groups = {}
        self.ids = [row["cpu_id"] for row in topology]
        for row in topology:
            core = row["core"]
            key = ("core", core) if core is not None else ("cpu", row["cpu_id"])
            group = groups.setdefault(key, {"core": core, "members": [], "usage": -1})
            group["members"].append(row["cpu_id"])
        self.rows = list(groups.values())
        for row in self.rows:
            row["loads"] = [-1] * len(row["members"])
        self.strings = strings

    @Property(int, constant=True)
    def minimumCellWidth(self):
        return max(58, 12 + 12 * max((len(r["members"]) for r in self.rows), default=1))

    def roleNames(self):
        return {self.CpuRole: b"cpuLabel", self.CoreRole: b"coreLabel",
                self.UsageRole: b"usage", self.TipRole: b"tooltipText",
                self.ThreadUsagesRole: b"threadUsages"}

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self.rows):
            return None
        row = self.rows[index.row()]
        known = row["core"] is not None
        label = f"C{row['core']}" if known else f"CPU {row['members'][0]}"
        if role in (self.CpuRole, Qt.ItemDataRole.DisplayRole):
            return label
        if role == self.CoreRole:
            return f"C{row['core']}" if known else ""
        if role == self.UsageRole:
            return row["usage"]
        if role == self.ThreadUsagesRole:
            return list(row["loads"])
        if role in (self.TipRole, Qt.ItemDataRole.ToolTipRole):
            header = f"{self.strings.get('core', 'Core')} {row['core']}" if known else label
            lines = [header]
            for i, (cpu, load) in enumerate(zip(row["members"], row["loads"]), 1):
                value = f"{load}%" if load >= 0 else "—"
                prefix = f"{self.strings.get('thread', 'Thread')} {i} / " if known else ""
                lines.append(f"{prefix}CPU {cpu}: {value}")
            return "\n".join(lines)
        return None

    def update_texts(self, strings):
        self.strings = strings
        if self.rows:
            self.dataChanged.emit(self.index(0, 0), self.index(len(self.rows) - 1, 0),
                                  [self.TipRole, int(Qt.ItemDataRole.ToolTipRole)])

    @staticmethod
    def _sample(raw):
        try:
            value = float(raw)
            return min(100, round(value)) if isfinite(value) and value >= 0 else -1
        except (TypeError, ValueError, OverflowError):
            return -1

    def update_usage(self, percents, cpu_ids=None):
        if cpu_ids is None:
            cpu_ids = self.ids if len(percents) == len(self.ids) else []
        samples = dict(zip(cpu_ids, percents)) if len(cpu_ids) == len(percents) else {}
        for i, row in enumerate(self.rows):
            loads = [self._sample(samples.get(cpu)) for cpu in row["members"]]
            if loads != row["loads"]:
                row["loads"] = loads
                row["usage"] = round(sum(loads) / len(loads)) if all(v >= 0 for v in loads) else -1
                index = self.index(i, 0)
                self.dataChanged.emit(index, index, [self.UsageRole, self.ThreadUsagesRole,
                                                      self.TipRole, int(Qt.ItemDataRole.ToolTipRole)])
