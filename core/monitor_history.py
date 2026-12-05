"""Bounded in-memory history of existing runtime measurements."""
from collections import deque
from math import isfinite
from time import monotonic


class MonitorHistory:
    WINDOW = 60.0
    MAX_POINTS = 256
    KEYS = ("cpu", "gpu", "temperature", "ram")

    def __init__(self):
        self.series = {key: deque(maxlen=self.MAX_POINTS) for key in self.KEYS}
        self.last_gpu = None

    @staticmethod
    def number(value, lower=0, upper=100):
        try:
            value = float(value)
            return value if isfinite(value) and lower <= value <= upper else None
        except (ValueError, TypeError, OverflowError):
            return None

    def append(self, view, gpu_mode, now=None):
        now = monotonic() if now is None else now
        previous = self.series["cpu"]
        gap = bool(previous and now - previous[-1][0] > 6)
        if gap:
            self.last_gpu = None
        loads = [self.number(v) for v in view.cpu_percents]
        cpu = sum(loads)/len(loads) if loads and all(v is not None for v in loads) else None
        if getattr(view, "cpu_ids", None) == []:
            cpu = None
        # None means polling was skipped; an empty list means no reading.
        if view.gpu_stats is not None:
            readings = [self.number(item.get("gpu_util")) for item in view.gpu_stats
                        if gpu_mode == "nvidia" or item.get("usage_available", False)]
            valid = [v for v in readings if v is not None]
            self.last_gpu = max(valid) if valid else None
        values = (cpu, self.last_gpu, self.number(view.cpu_temperature, -50, 200),
                  self.number(view.memory.get("ram", {}).get("percent")))
        for key, value in zip(self.KEYS, values):
            samples = self.series[key]
            if gap:
                samples.append((now-0.001, None))
            samples.append((now, value))
            while samples and samples[0][0] < now-self.WINDOW:
                samples.popleft()

    def snapshot(self, labels):
        end = max((points[-1][0] for points in self.series.values() if points), default=0)
        result = []
        for key, points in self.series.items():
            temp = key == "temperature"
            lo = min(0, min((v for _, v in points if v is not None), default=0)) if temp else 0
            hi = max(120, max((v for _, v in points if v is not None), default=0)) if temp else 100
            current = points[-1][1] if points else None
            unit = "°C" if temp else "%"
            result.append({"label": labels[key],
                           "value": "—" if current is None else f"{current:.0f}{unit}",
                           "top": f"{hi:.0f}{unit}", "bottom": f"{lo:.0f}{unit}",
                           "points": [{"x": max(0, min(1, (t-end+self.WINDOW)/self.WINDOW)),
                                       "y": -1 if v is None else (v-lo)/(hi-lo)}
                                      for t, v in points]})
        return result
