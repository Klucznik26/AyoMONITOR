# AyoMONITOR modular workspace — local host API v1

Same architecture as AyoUP's modular workspace. Public facade:
`ayomonitor_api`. Importing it creates no QApplication, window, thread or
monitoring session. This is a local Python/Qt interface, not AyoHUB IPC.

| Component | Responsibility |
| --- | --- |
| MonitorCore | Single monitoring engine, runtime sampling lifecycle, latest snapshot, history, settings |
| MonitorController | Connect any chosen independent views to one core; no window or timer |
| SystemInfoSection | Static OS and host information |
| CpuSection | Physical cores and per-thread readings |
| MemorySection | RAM and swap |
| DiskSection | Disk usage |
| GpuSection | GPU/VRAM |
| PillowStatusSection | Status and CPU temperature |
| HistoryUI | Shared 60-second history (Qt Quick or fallback) |
| SevenSegmentClock | Independent clock |
| SignatureUI | Optional application signature |
| MonitorWorkspace | Optional complete composition |
| MainUI | Standalone shell, dialogs, start/stop on visibility |

Host usage with a QApplication already created:

```python
from ayomonitor_api import MonitorCore, MonitorWorkspace

core = MonitorCore()
workspace = MonitorWorkspace(core=core, with_settings=False,
                             signature_factory=None,
                             theme_provider=lambda: {})
# Add workspace to the host layout, and call:
core.start()
# Before destruction:
# core.shutdown() returns False while the worker is finishing.
# Wait for core.closed without blocking the GUI thread.
```

For separate placement construct e.g. CpuSection(core.strings,
core.get_static_view().cpu_info), MemorySection(core.strings), and HistoryUI().
Attach MonitorController(core, cpu=cpu, memory=memory, history=history,
theme_provider=lambda: {}, parent=host). Retain the controller and core.
Do not attach multiple controllers to the same widgets. Views can share one
core without additional polling or duplicate history samples. New controllers
receive the latest available disk/GPU values and the existing history.
A host can omit the sidebar, clock, history or signature. If the host keeps
SettingsUI it must bind its buttons to host actions; the standalone MainUI
provides the application-specific dialogs and close action. Palette injection
affects custom painting; the host supplies its own QSS. Settings still use
the existing AyoMONITOR configuration unless a custom session is passed.

Core works with QCoreApplication alone via core.monitor_core. start() begins
periodic asynchronous sampling; stop() pauses scheduling, refresh() requests
one asynchronous sample. A pending sample is not duplicated. shutdown() is
terminal and cooperative; never destroy the core or quit the process while
its QThread remains active. Connect closed to deferred shutdown. No forced
thread termination. Static discovery still happens during construction.
Hardware sampling remains Linux-specific. No new IPC or cross-process
plugin discovery is included; generic core/gui packages in Ayo projects
still require namespace isolation for same-process multi-app use.

Regression commands:
```bash
python3 -m compileall -q ayomonitor_api.py core gui tests
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software AYOMONITOR_QTQUICK=1 python3 -m unittest discover -s tests -v
python3 AyoMonitor.py
```
