# CPU overview — Qt Quick experiment

The main window remains Qt Widgets (PySide6); the CPU panel embeds a Qt Quick
GridView. A thread-safe existing runtime worker collects usage. The shared Qt
list model changes only affected usage roles. No extra virtual environment is
required.

- Every logical CPU gets a tile (20 on a 14-core / 20-thread hybrid CPU).
- Two rows when width permits, with 58 px minimum target cell width; additional
  rows can be scrolled on smaller windows or high-core-count machines.
- CPU number, actual core/thread grouping (Linux sysfs sibling list), usage
  percentage inside an animated 270-degree telemetry dial. Load is green
  below 50%, amber at 50–84%, red from 85% with a restrained halo.
  Color variants suit light and dark themes. No perpetual animation or blur.
  Qt Widgets draws the same dial without animation. Core numbers are display group numbers, not
  processor performance classes. Unavailable topology stays unknown.
- Sampling follows /proc/stat CPU order and passes actual sample CPU IDs to the
  model. Missing/mismatched samples show a dash rather than a false zero.
  Static topology is discovered at startup; restart after CPU hotplug.
- Existing six themes are applied to the new CPU panel.
- AYOMONITOR_QTQUICK=0 selects the equivalent QWidget fallback.
  Offscreen/minimal platforms default to fallback; a QML load error also falls
  back. No performance guarantee until measured on real hardware.

## Local validation

Run on Fedora from the repository root using the normal Python:

```bash
python3 -m compileall -q AyoMonitor.py core gui tests
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software AYOMONITOR_QTQUICK=1 python3 -m unittest discover -s tests -v
python3 AyoMonitor.py
```

Check the 20 live readings, row wrapping, colors, theme switching and both
renderers. AppImage data includes the new QML directory; a fresh packaged
build and actual GPU rendering remain to be tested.
