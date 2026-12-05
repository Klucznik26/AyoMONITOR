# Right-column history panel

The right column follows AyoUP's layout contract: fixed 270 px width, 10 px
outer margins and spacing, top panel 155–205 px with stretch 0, centre panel
stretch 1, and fixed 68 px signature with stretch 0. The contents of the top
panel differ, so Qt's final size within that range may differ from AyoUP.

Four history charts (CPU, GPU, CPU temperature, RAM) use existing runtime
samples and monotonic timestamps over the last 60 seconds. CPU is the mean
of logical CPU usage; GPU is the highest valid GPU reading on multi-GPU
machines. Skipped GPU polls retain the last reading. Missing data and pauses
break lines; no artificial history is generated. Generic GPU readings without
a supported sensor are not plotted. History is session-local and bounded.

Qt Quick Canvas uses antialiased strokes and translucent fills; the QWidget
fallback is selected by AYOMONITOR_QTQUICK=0 or when Quick cannot load.
No additional sampling timer or process is created. Existing themes are
applied, with contrasting chart colors for light backgrounds.

Run the existing unittest commands in CPU_QTQUICK.md, including the explicit
Qt Quick integration run. Real hardware rendering and overhead need verification.
