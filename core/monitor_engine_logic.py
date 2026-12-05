import platform
import psutil
import shutil
import subprocess
import os
import time

from core.monitor_cpu_topology import read_cpu_ids, read_cpu_topology

try:
    from PIL import Image, ImageDraw
except ModuleNotFoundError:
    Image = None
    ImageDraw = None

class MonitorEngine:
    def __init__(self):
        self.nvidia_smi_path = shutil.which('nvidia-smi')
        self.gpu_mode, self.gpu_names = self._detect_gpus()
        self.pillow_available = Image is not None and ImageDraw is not None
        self._cpu_cache = None
        self.cpu_sample_ids = None
        self._cpu_cache_at = 0.0
        self._memory_cache = None
        self._memory_cache_at = 0.0
        self._disk_cache = {}
        self._gpu_cache = None
        self._gpu_cache_at = 0.0
        self._cpu_temp_cache = None
        self._cpu_temp_cache_at = 0.0

    def get_system_info(self):
        uname = platform.uname()
        distro_name = "Linux"
        try:
            with open("/etc/os-release") as f:
                for line in f:
                    if line.startswith("PRETTY_NAME="):
                        distro_name = line.split("=", 1)[1].strip().strip('"')
                        break
        except FileNotFoundError:
            pass

        return {
            "distro": distro_name,
            "kernel": uname.release,
            "arch": uname.machine,
            "host": uname.node
        }

    def get_cpu_info(self):
        cpu_name = platform.processor()
        if not cpu_name:
            try:
                with open("/proc/cpuinfo", "r") as f:
                    for line in f:
                        if "model name" in line:
                            cpu_name = line.split(":")[1].strip()
                            break
            except FileNotFoundError:
                cpu_name = "Nieznany"

        ids = read_cpu_ids()
        logical = len(ids) if ids is not None else (psutil.cpu_count(logical=True) or 0)
        rows = read_cpu_topology(ids) if ids is not None else [
            {"cpu_id": n, "core": None, "thread": None} for n in range(logical)
        ]
        return {
            "name": cpu_name,
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": logical,
            "topology": rows,
        }

    def get_cpu_usage(self):
        now = time.monotonic()
        if self._cpu_cache is not None and now - self._cpu_cache_at < 1.5:
            return self._cpu_cache
        before = read_cpu_ids()
        percents = psutil.cpu_percent(percpu=True)
        after = read_cpu_ids()
        if before is None and after is None:
            self.cpu_sample_ids = None
        elif before == after and after is not None and len(after) == len(percents):
            self.cpu_sample_ids = list(after)
        else:
            self.cpu_sample_ids = []  # topology changed; do not mislabel this sample
        avg = sum(percents) / len(percents) if percents else 0
        self._cpu_cache = (percents, avg)
        self._cpu_cache_at = now
        return self._cpu_cache

    def get_cpu_temperature(self):
        now = time.monotonic()
        if self._cpu_temp_cache_at and now - self._cpu_temp_cache_at < 3.0:
            return self._cpu_temp_cache

        temperature = self._read_cpu_temperature()
        self._cpu_temp_cache = temperature
        self._cpu_temp_cache_at = now
        return temperature

    def _read_cpu_temperature(self):
        try:
            sensors = psutil.sensors_temperatures(fahrenheit=False) or {}
        except Exception:
            sensors = {}

        preferred_labels = ("package", "tctl", "tdie", "cpu", "soc", "physical")
        fallback_values = []
        for name, entries in sensors.items():
            lower_name = name.lower()
            for entry in entries:
                current = getattr(entry, "current", None)
                if current is None:
                    continue
                label = (getattr(entry, "label", "") or "").lower()
                if any(token in label for token in preferred_labels) or any(token in lower_name for token in ("coretemp", "k10temp", "cpu", "zenpower")):
                    return float(current)
                fallback_values.append(float(current))
        if fallback_values:
            return max(fallback_values)

        for zone in sorted(path for path in os.listdir("/sys/class/thermal") if path.startswith("thermal_zone")) if os.path.isdir("/sys/class/thermal") else []:
            temp_path = os.path.join("/sys/class/thermal", zone, "temp")
            type_path = os.path.join("/sys/class/thermal", zone, "type")
            try:
                zone_type = open(type_path, "r", encoding="utf-8").read().strip().lower()
                if not any(token in zone_type for token in ("cpu", "pkg", "x86_pkg_temp", "soc")):
                    continue
                raw = open(temp_path, "r", encoding="utf-8").read().strip()
                value = float(raw)
                return value / 1000.0 if value > 1000 else value
            except Exception:
                continue
        return None

    def get_memory_usage(self):
        now = time.monotonic()
        if self._memory_cache is not None and now - self._memory_cache_at < 2.0:
            return self._memory_cache

        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        self._memory_cache = {
            "ram": {
                "percent": mem.percent,
                "text": f"{self._get_size_str(mem.used)} / {self._get_size_str(mem.total)}"
            },
            "swap": {
                "percent": swap.percent,
                "text": f"{self._get_size_str(swap.used)} / {self._get_size_str(swap.total)}"
            }
        }
        self._memory_cache_at = now
        return self._memory_cache

    def get_disk_usage(self, path='/'):
        now = time.monotonic()
        cached = self._disk_cache.get(path)
        if cached and now - cached["at"] < 10.0:
            return cached["data"]

        disk = psutil.disk_usage(path)
        data = {
            "percent": disk.percent,
            "text": f"{self._get_size_str(disk.used)} / {self._get_size_str(disk.total)}"
        }
        self._disk_cache[path] = {"data": data, "at": now}
        return data

    def _detect_gpus(self):
        if self.nvidia_smi_path:
            try:
                result = subprocess.run(
                    [self.nvidia_smi_path, '--query-gpu=name', '--format=csv,noheader'],
                    capture_output=True, text=True, check=True, encoding='utf-8'
                )
                names = [n for n in result.stdout.strip().split('\n') if n]
                if names:
                    return "nvidia", names
            except Exception:
                pass
        
        # Fallback (Generic - lspci)
        gpus = []
        lspci = shutil.which('lspci')
        if lspci:
            try:
                out = subprocess.check_output([lspci], encoding='utf-8')
                for line in out.splitlines():
                    if "VGA" in line or "3D controller" in line:
                        parts = line.split(':', 2)
                        if len(parts) == 3:
                            gpus.append(parts[2].strip())
            except Exception:
                pass
        return "generic", gpus

    def get_gpu_usage(self, expected_count):
        if expected_count <= 0:
            return []
        now = time.monotonic()
        if self._gpu_cache is not None and now - self._gpu_cache_at < 5.0:
            return self._gpu_cache[:expected_count]

        results = []
        if self.gpu_mode == "nvidia" and self.nvidia_smi_path:
            try:
                res = subprocess.run(
                    [self.nvidia_smi_path, '--query-gpu=utilization.gpu,memory.used,memory.total', '--format=csv,noheader,nounits'],
                    capture_output=True, text=True, check=True, encoding='utf-8'
                )
                for i, line in enumerate(res.stdout.strip().split('\n')):
                    if i >= expected_count or not line: break
                    parts = line.split(', ')
                    if len(parts) == 3:
                        gpu_util, mem_used, mem_total = int(parts[0]), int(parts[1]), int(parts[2])
                        results.append({
                            "gpu_util": gpu_util,
                            "mem_percent": int((mem_used / mem_total) * 100) if mem_total > 0 else 0,
                            "mem_used": mem_used,
                            "mem_total": mem_total
                        })
            except Exception:
                pass
        elif self.gpu_mode == "generic":
            for i in range(expected_count):
                usage = 0
                usage_available = False
                path = f"/sys/class/drm/card{i}/device/gpu_busy_percent"
                if os.path.exists(path):
                    try:
                        with open(path, 'r') as f:
                            usage = int(f.read().strip())
                            usage_available = True
                    except Exception:
                        pass
                results.append({"gpu_util": usage, "usage_available": usage_available,
                                "mem_percent": 0, "mem_used": 0, "mem_total": 0})
        self._gpu_cache = results
        self._gpu_cache_at = now
        return results

    def _get_size_str(self, bytes_val: int) -> str:
        mb, gb = 1024 ** 2, 1024 ** 3
        return f"{bytes_val/gb:.2f} GB" if bytes_val >= gb else f"{bytes_val/mb:.2f} MB" if bytes_val >= mb else f"{bytes_val} B"
