"""Linux CPU IDs and physical-core topology without assuming uniform SMT."""
from pathlib import Path
import re


def read_cpu_ids(stat_path="/proc/stat"):
    try:
        lines = Path(stat_path).read_text(encoding="ascii").splitlines()
        ids = tuple(int(m.group(1)) for line in lines
                    if (m := re.match(r"^cpu([0-9]+)\s", line)))
        return ids if ids and len(set(ids)) == len(ids) else None
    except (OSError, ValueError):
        return None


def read_cpu_topology(cpu_ids, sys_root="/sys/devices/system/cpu"):
    """Return one entry per logical CPU, in /proc/stat order.

    Sibling lists distinguish SMT groups even on hybrid/multi-socket CPUs.
    Unknown topology stays unknown; no guessed equal threads per core.
    """
    groups = {}
    rows = []
    for cpu_id in cpu_ids:
        path = Path(sys_root) / f"cpu{cpu_id}" / "topology"
        key = None
        try:
            siblings = (path / "thread_siblings_list").read_text().strip()
            if siblings and re.fullmatch(r"[0-9,\-]+", siblings):
                key = ("siblings", siblings)
        except OSError:
            pass
        # Do not infer siblings from logical CPU numbering.
        if key is not None:
            if key not in groups:
                groups[key] = [len(groups) + 1, 0]
            group = groups[key]
            group[1] += 1
            core, thread = group
        else:
            core = thread = None
        rows.append({"cpu_id": cpu_id, "core": core, "thread": thread})
    return rows
