# CPU overview — Qt Quick experiment

The main window remains Qt Widgets (PySide6); the CPU panel embeds a Qt Quick
GridView. One tile represents a detected physical core, with one column of
eight chevrons for each logical CPU in its sibling group. On a 14-core / 20-thread
hybrid CPU this gives 14 tiles, not 20. The columns have independent readings.

- Two rows when width permits, with a 58 px minimum target cell width that
  increases for wider SMT groups. Additional rows can scroll.
- The number beneath the chevrons is the arithmetic mean of the logical CPU
  readings, not a measure of physical execution-unit utilization. Hover to
  see every CPU ID and its individual percentage.
- Green covers the first four segments, amber the next two, red the last
  two. Rounded antialiased strokes replace filled polygons; Qt Quick Canvas
  repaints only on reading, theme or geometry changes. The last active segment supports fractional opacity. A missing sample
  is marked with a dash; if any thread is missing, the core average is unknown.
- Unknown topology keeps individual logical CPUs, without invented siblings.
  Sampling uses /proc/stat CPU IDs. Static topology is discovered at startup;
  restart after CPU hotplug.
- Existing theme colors and the Qt Widgets fallback remain supported. The
  fallback renders equivalent chevrons. The first version uses direct updates
  rather than continuous animations, pending real-world performance checks.
- AYOMONITOR_QTQUICK=0 selects the fallback. Offscreen/minimal platforms default
  to fallback; QML load errors also fall back.

## Local validation

Run on Fedora from the repository root:

```bash
python3 -m compileall -q AyoMonitor.py core gui tests
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software AYOMONITOR_QTQUICK=1 python3 -m unittest discover -s tests -v
python3 AyoMonitor.py
```

Check physical-core count, individual thread readings, wrapping, missing samples,
themes and both renderers. Packaged builds and real GPU performance still need
validation.
