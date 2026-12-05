#!/usr/bin/env python3
"""Independent AyoMONITOR sidebar material lab, adapted from AyoUP.

Run from the repository with python3 ayomonitor_texture_lab.py.
This changes only the live test window, never saved application settings.
"""
import math
import os
import random
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QImage, QPainter, QPainterPath, QKeySequence, QShortcut
from PySide6.QtWidgets import QApplication

from core.monitor_settings_logic import APP_NAME, APP_VERSION
from gui.monitor_main_ui import MainUI

MATERIALS = [
    ('Oryginalny motyw', None),
    ('Jasne szczotkowane aluminium', ('metal', (170, 174, 178))),
    ('Ciemny szczotkowany tytan', ('metal', (77, 83, 91))),
    ('Szczotkowana miedź', ('metal', (145, 98, 76))),
    ('Włókno węglowe', ('carbon', (43, 46, 50))),
    ('Matowa ceramika', ('matte', (193, 195, 190))),
    ('Czarny kamień', ('stone', (37, 39, 43))),
]


def texture(path, material, width=120, height=1320):
    kind, rgb = material
    rng = random.Random(391)
    raw = bytearray(width * height * 3)
    # Irregular longitudinal grain: random spacing, gently wandering
    # scratches and local changes in intensity along the panel.
    def grain_profile():
        knots = [(0, rng.uniform(-27, 27))]
        while knots[-1][0] < width:
            knots.append((knots[-1][0] + rng.randint(2, 6), rng.uniform(-27, 27)))
        profile = []
        j = 0
        for x in range(width):
            while x > knots[j+1][0]:
                j += 1
            x0, g0 = knots[j]
            x1, g1 = knots[j+1]
            f = (x-x0)/(x1-x0)
            profile.append(g0*(1-f) + g1*f + rng.uniform(-4, 4))
        return profile

    def sample(profile, x):
        x = max(0.0, min(width-1.0, x))
        i = int(x)
        f = x-i
        return profile[i]*(1-f) + profile[min(i+1, width-1)]*f

    permanent_grain = grain_profile()
    grain_layers = [(0, grain_profile())]
    while grain_layers[-1][0] < height-1:
        grain_layers.append((grain_layers[-1][0] + rng.randint(85, 230), grain_profile()))
    metal_profile = []
    for x in range(width):
        u = x / max(1, width - 1)
        t = 2*u-1
        cylinder = 26*(1-t*t)-7*abs(t)**1.7
        specular = 8*math.exp(-((u-.34)/.11)**2)
        bevel = -5 if x < 2 or x > width-3 else 0
        metal_profile.append(cylinder + specular + bevel)

    layer = 0
    pos = 0
    for y in range(height):
        v = y / max(1, height - 1)
        while layer+1 < len(grain_layers)-1 and y > grain_layers[layer+1][0]:
            layer += 1
        y0, g0 = grain_layers[layer]
        y1, g1 = grain_layers[layer+1]
        f = (y-y0)/(y1-y0)
        f = f*f*(3-2*f)
        for x in range(width):
            u = x / max(1, width - 1)
            if kind == 'metal':
                # Slow, sub-pixel-scale lateral wandering; not a sine stripe pattern.
                shift = 1.5*math.sin(y*.012+x*.065) + .8*math.sin(y*.029-x*.13)
                sx = x+shift
                local = sample(g0, sx)*(1-f) + sample(g1, sx)*f
                grain = .43*sample(permanent_grain, sx) + .88*local
                delta = metal_profile[x] + grain + rng.gauss(0, 1.3)
                delta -= 2*abs(v-.5)**1.35
            elif kind == 'carbon':
                cell = 12
                weave = (x//cell + y//cell) % 2
                frac = (x % cell if weave else y % cell) / cell
                delta = (10 if weave else -7) + 6*math.sin(math.pi*frac) + rng.gauss(0, .9)
            elif kind == 'matte':
                delta = rng.gauss(0, 2.2) + 3*math.sin(math.pi*u) - 1
            else:
                delta = rng.gauss(0, 3) + 4*math.sin(x*.15+y*.013) + 3*math.sin(y*.08-x*.04)
            for base in rgb:
                raw[pos] = max(0, min(255, round(base+delta)))
                pos += 1
    source = QImage(bytes(raw), width, height, width*3, QImage.Format.Format_RGB888).copy()
    result = QImage(width, height, QImage.Format.Format_ARGB32_Premultiplied)
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(0, 0, width, height), 27, 27)
    painter.setClipPath(clip)
    painter.drawImage(0, 0, source)
    painter.end()
    if not result.save(str(path), 'PNG'):
        raise RuntimeError(f'Nie można zapisać tekstury {path}')



class TextureLab:
    def __init__(self, window, directory):
        self.window = window
        self.directory = Path(directory)
        self.panel = window.settings_ui
        self.original_style = self.panel.styleSheet()
        self.index = 0
        self.shortcuts = []
        for key, action in (
            ("F6", lambda: self.select(self.index + 1)),
            ("Shift+F6", lambda: self.select(self.index - 1)),
            ("F7", lambda: self.select(0)),
        ):
            shortcut = QShortcut(QKeySequence(key), window)
            shortcut.activated.connect(action)
            self.shortcuts.append(shortcut)

    def select(self, index):
        index %= len(MATERIALS)
        name, material = MATERIALS[index]
        if material is None:
            self.panel.setStyleSheet(self.original_style)
        else:
            file = self.directory / f"material-{index}.png"
            if not file.exists():
                texture(file, material)
            self.panel.setStyleSheet(self.original_style + "\n" + (
                "QFrame#narrowPanel {"
                "background: transparent; border: 0px; border-radius: 0px; "
                f'border-image: url("{file.as_posix()}") 0 0 0 0 stretch stretch;'
                "}"
            ))
        self.index = index
        print(f"Tekstura {index}/{len(MATERIALS)-1}: {name}", flush=True)


def main():
    os.environ['AYOMONITOR_CARBON'] = '0'
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    with tempfile.TemporaryDirectory(prefix="ayomonitor-textures-") as directory:
        window = MainUI()
        lab = TextureLab(window, directory)
        window.show()
        lab.select(1)
        print("F6: następna | Shift+F6: poprzednia | F7: oryginalny motyw", flush=True)
        try:
            return app.exec()
        finally:
            window.close()


if __name__ == "__main__":
    sys.exit(main())
