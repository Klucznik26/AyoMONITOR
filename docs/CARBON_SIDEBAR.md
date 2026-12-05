# Rough titanium sidebar

Adapted from AyoUP's material lab. The sidebar shader uses rough titanium,
with irregular mineral pits, multiscale noise and derivative-based surface
relief. The original carbon filenames and environment switch are retained
for compatibility. GLSL 330 / ES 300 targets support fragment derivatives.
The surface is static and independent of theme; only the outer clear
color follows the theme. The original theme is the fallback.

The four 44 px controls match AyoUP geometry in a 60 px rail. The original
AyoMONITOR logo and actions are retained. The other three icons reuse AyoUP
SVGs. The silver orbit is scoped to the four sidebar buttons and only runs
during hover.

At startup the Qt Quick backend requires a compatible qsb / pyside6-qsb
compiler in PATH or the usual Linux Qt 6 bin directory. The shader bundle
is temporary and the source is packaged with gui/qml. If compilation or
rendering fails, the original themed sidebar remains usable.
Software/offscreen backends skip the shader. AYOMONITOR_CARBON=0 disables
only the material background; AYOMONITOR_QTQUICK=0 disables Quick panels.
The standalone texture lab disables the production shader before launch.

Run python3 AyoMonitor.py and inspect icons, hover, theme switching and
clicks. Real GPU rendering, packaging and overhead remain to be tested.
