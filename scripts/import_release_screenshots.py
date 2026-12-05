#!/usr/bin/env python3
"""Import the nine original 2026-12-05 screenshots into the README gallery."""
import argparse
import os
from pathlib import Path
import shutil
import sys

CAPTURES = {
    "145204": "main_view_creative.webp",
    "145232": "main_view_dark.webp",
    "145240": "main_view_light.webp",
    "145249": "main_view_relax.webp",
    "145256": "main_view_arctic.webp",
    "145304": "main_view_system.webp",
    "145311": "main_view_emerald.webp",
    "145315": "language_selection_menu.webp",
    "145321": "selection_theme.webp",
}
GALLERY = """## 📸 Screenshots

These captures show the final interface before the version bump. The System theme capture predates the native-palette header contrast fix included in 1.9.0.

### Main interface

![Black & Emerald](screenshots/main_view_emerald.webp)

| Dark | Light | Creative |
|---|---|---|
| [![Dark](screenshots/main_view_dark.webp)](screenshots/main_view_dark.webp) | [![Light](screenshots/main_view_light.webp)](screenshots/main_view_light.webp) | [![Creative](screenshots/main_view_creative.webp)](screenshots/main_view_creative.webp) |

| Relax | Arctic | System |
|---|---|---|
| [![Relax](screenshots/main_view_relax.webp)](screenshots/main_view_relax.webp) | [![Arctic](screenshots/main_view_arctic.webp)](screenshots/main_view_arctic.webp) | [![System](screenshots/main_view_system.webp)](screenshots/main_view_system.webp) |

### Language and theme selectors

| 49 languages | 7 themes |
|---|---|
| <a href="screenshots/language_selection_menu.webp"><img src="screenshots/language_selection_menu.webp" alt="Language selection" width="350"></a> | <a href="screenshots/selection_theme.webp"><img src="screenshots/selection_theme.webp" alt="Theme selection" width="300"></a> |

"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path.home(),
                        help="Directory to search recursively (default: home)")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    readme = root / "README.md"
    original = readme.read_text(encoding="utf-8")
    start = original.index("## 📸 Screenshots")
    end = original.index("## 🧩 Icons", start)
    found = {}
    for directory, dirs, filenames in os.walk(args.source.expanduser()):
        dirs[:] = [d for d in dirs if not d.startswith(".") and
                   d not in ("node_modules", "__pycache__", "build", "dist", "AppDir")]
        for filename in filenames:
            for stamp in CAPTURES:
                if filename.lower().endswith("20261205_" + stamp + ".webp"):
                    found.setdefault(stamp, []).append(Path(directory) / filename)
        if len(found) == len(CAPTURES):
            # Finish searching to detect differing duplicate captures.
            pass
    missing = set(CAPTURES) - set(found)
    if missing:
        sys.exit("Missing captures (no changes made): " + ", ".join(sorted(missing)))
    selected = {}
    for stamp, paths in found.items():
        first = paths[0]
        if any(p.read_bytes() != first.read_bytes() for p in paths[1:]):
            sys.exit("Different captures with same timestamp; use --source: " +
                     ", ".join(str(p) for p in paths))
        if first.read_bytes()[:4] != b"RIFF" or first.read_bytes()[8:12] != b"WEBP":
            sys.exit("Invalid WebP: " + str(first))
        selected[stamp] = first
    destination = root / "screenshots"
    destination.mkdir(exist_ok=True)
    for stamp, name in CAPTURES.items():
        shutil.copyfile(selected[stamp], destination / name)
        print(f"{selected[stamp]} -> screenshots/{name}")
    readme.write_text(original[:start] + GALLERY + original[end:], encoding="utf-8")
    print("Imported all nine original images; README updated. Review and commit.")


if __name__ == "__main__":
    main()
