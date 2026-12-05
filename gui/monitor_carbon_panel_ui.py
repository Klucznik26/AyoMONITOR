"""Experimental Qt Quick background for the existing SettingsUI widget.

Reuse the material lab's shader and QML component. No texture images and no
changes to the original QWidget buttons or application logic.
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication
from core.monitor_paths import resource_path


MATERIAL_ROOT = Path(resource_path("gui", "qml"))


def background_color(panel):
    color = QColor(getattr(panel, "_carbon_clear_color", panel.palette().color(QPalette.ColorRole.Window)))
    if not color.isValid():
        color = panel.palette().color(QPalette.ColorRole.Window)
    return color


def create_carbon_background(panel):
    """Return a hidden QQuickWidget, or None to retain the original QSS."""
    if (os.environ.get("AYOMONITOR_CARBON", "1") == "0"
            or os.environ.get("AYOMONITOR_QTQUICK", "auto") == "0"
            or QApplication.platformName() in ("offscreen", "minimal")):
        return None
    if os.environ.get("QT_QUICK_BACKEND", "").lower() == "software" or \
       os.environ.get("QSG_RHI_BACKEND", "").lower() == "software":
        return None

    view = None
    temporary = None
    try:
        from PySide6.QtQuickWidgets import QQuickWidget

        shader = MATERIAL_ROOT / "carbon.frag.qsb"
        if not shader.is_file():
            qsb = shutil.which("pyside6-qsb") or shutil.which("qsb")
            if not qsb:
                qsb = next((str(p) for p in (Path("/usr/lib64/qt6/bin/qsb"),
                                            Path("/usr/lib/qt6/bin/qsb"))
                            if p.is_file() and os.access(p, os.X_OK)), None)
            if not qsb:
                raise RuntimeError("pyside6-qsb / qsb not found")
            temporary = tempfile.TemporaryDirectory(prefix="ayomonitor-carbon-")
            shader = Path(temporary.name) / "carbon.frag.qsb"
            subprocess.run(
                [qsb, "--glsl", "300 es,330", "--hlsl", "50",
                 "--msl", "12", "-o", str(shader),
                 str(MATERIAL_ROOT / "carbon.frag")],
                check=True, capture_output=True, text=True, timeout=30,
            )
        view = QQuickWidget(panel)
        view.setObjectName("carbonBackground")
        view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        view.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        view.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        view.setClearColor(background_color(panel))
        view.setInitialProperties({
            "shaderUrl": QUrl.fromLocalFile(str(shader)),
            "materialMode": 12.0,
            "materialColor": QColor("#4f565d"),
            "grainStrength": 0.95,
            "chaos": 0.58,
            "curvature": 0.84,
            "roughness": 0.52,
            "anisotropy": 0.28,
            "lightX": 0.42,
            "lightY": 0.38,
            "lightPower": 0.95,
        })
        view.setSource(QUrl.fromLocalFile(str(MATERIAL_ROOT / "CarbonPanel.qml")))
        if view.status() != QQuickWidget.Status.Ready or view.rootObject() is None:
            raise RuntimeError("; ".join(e.toString() for e in view.errors())
                               or "QML background not ready")
        # Retain the compiled shader for the lifetime of the QQuickWidget.
        view._shader_directory = temporary
        temporary = None
        return view
    except Exception as exc:
        print(f"[AyoMONITOR] Titanium unavailable; using original panel: {exc}")
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            print(exc.stderr)
        if view is not None:
            view.hide()
            view.deleteLater()
        if temporary is not None:
            temporary.cleanup()
        return None
