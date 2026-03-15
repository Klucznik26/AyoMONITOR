import platform
import psutil
import shutil
import subprocess
import os
import time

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
        self._memory_cache = None
        self._memory_cache_at = 0.0
        self._disk_cache = {}
        self._gpu_cache = None
        self._gpu_cache_at = 0.0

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

        return {
            "name": cpu_name,
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True)
        }

    def get_cpu_usage(self):
        percents = psutil.cpu_percent(percpu=True)
        avg = sum(percents) / len(percents) if percents else 0
        return percents, avg

    def get_memory_usage(self):
        now = time.monotonic()
        if self._memory_cache is not None and now - self._memory_cache_at < 1.0:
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
        if cached and now - cached["at"] < 5.0:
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
        now = time.monotonic()
        if self._gpu_cache is not None and now - self._gpu_cache_at < 2.0:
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
                path = f"/sys/class/drm/card{i}/device/gpu_busy_percent"
                if os.path.exists(path):
                    try:
                        with open(path, 'r') as f:
                            usage = int(f.read().strip())
                    except Exception:
                        pass
                results.append({"gpu_util": usage, "mem_percent": 0, "mem_used": 0, "mem_total": 0})
        self._gpu_cache = results
        self._gpu_cache_at = now
        return results

    def generate_status_icon_data(self, cpu_percent: float):
        if not self.pillow_available:
            return None, None

        size = (32, 32)
        img = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        color = (0, 255, 0, 255) if cpu_percent < 50 else (255, 165, 0, 255) if cpu_percent < 80 else (255, 0, 0, 255)
        draw.ellipse([0, 0, 32, 32], fill=color)
        return img.tobytes("raw", "RGBA"), size

    def _get_size_str(self, bytes_val: int) -> str:
        mb, gb = 1024 ** 2, 1024 ** 3
        return f"{bytes_val/gb:.2f} GB" if bytes_val >= gb else f"{bytes_val/mb:.2f} MB" if bytes_val >= mb else f"{bytes_val} B"
