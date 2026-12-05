# AyoMONITOR v 1.9.0 - Intelligent System Hardware Monitor

## Download

⬇ Download the latest Linux AppImage from:

https://github.com/Klucznik26/AyoMONITOR/releases

AyoMONITOR is a fast and lightweight desktop monitor for Linux hardware and system status.

Built for users who want a clear local overview of CPU, memory, disk, GPU, and core system information in a modern Qt interface with multilingual support and theme-aware presentation.

Part of the Ayo Ecosystem.

## Why AyoMONITOR?

AyoMONITOR focuses on:

- minimal CPU usage
- clear system overview
- multilingual interface
- modern Qt design
- theme-aware desktop experience

## What's new in 1.9.0

- Modular monitoring core and reusable local Python/Qt API for independent panels.
- Physical-core CPU tiles with separate logical-thread activity, using Qt Quick with a QWidget fallback.
- 60-second CPU, GPU, CPU-temperature and RAM history.
- Seven shared Ayo themes and 49-language cabochon selectors.
- Rough titanium sidebar, animated AyoMONITOR signature, silver seven-segment clock and technical system header.
- Semantic resource gradients for RAM, SWAP, disk, GPU and VRAM.

## 📸 Screenshots

The existing gallery shows earlier versions until the new captures are imported.

### Main Interface Themes

| Dark | Light | Creative | Relax | Arctic |
|---|---|---|---|---|
| [![Dark](screenshots/main_view_dark.png)](screenshots/main_view_dark.png) | [![Light](screenshots/main_view_light.png)](screenshots/main_view_light.png) | [![Creative](screenshots/main_view_creative.png)](screenshots/main_view_creative.png) | [![Relax](screenshots/main_view_relax.png)](screenshots/main_view_relax.png) | [![Arctic](screenshots/main_view_arctic.png)](screenshots/main_view_arctic.png) |

### Functional Views

| Language Selection | Theme Selection |
|---|---|
| <a href="screenshots/language_selection_menu.png"><img src="screenshots/language_selection_menu.png" alt="Language Selection" width="350"></a> | <a href="screenshots/selection_theme.png"><img src="screenshots/selection_theme.png" alt="Theme Selection" width="350"></a> |

## 🧩 Icons

| Ayo Ecosystem Icon | AyoMONITOR Icon |
|---|---|
| <a href="assets/AFOLDER.png"><img src="assets/AFOLDER.png" alt="Ayo Ecosystem Icon" width="96"></a> | <a href="assets/ayomonitor.png"><img src="assets/ayomonitor.png" alt="AyoMONITOR Icon" width="96"></a> |
| `AFOLDER.png` - Ayo Ecosystem application icon | `ayomonitor.png` - AyoMONITOR application icon |

## 🚀 Key Features

### 🖥 System Monitoring

- live CPU usage grouped by physical core, with separate logical-thread activity
- 60-second history graphs for CPU, GPU, CPU temperature and RAM
- CPU model, physical core count, and logical core count
- RAM and SWAP usage with percent and absolute values
- root filesystem usage with percent and absolute values
- GPU usage support for NVIDIA and generic Linux fallback mode
- distribution, kernel, architecture, and host information

### 🎨 Theme System

Available themes:

- Dark
- Light
- Creative
- Relax
- Arctic
- System
- Black & Emerald (default)

Features:

- runtime theme switching
- consistent panel and dialog styling
- narrow side panel aligned with the rest of the Ayo family

### 🌍 Internationalization

AyoMONITOR uses JSON-based translations stored in:

`i18n/monitor_<language>.json`

Features:

- localized main window title
- localized dialog titles
- localized info window content
- native language names in the language chooser

### ⚙ Performance Approach

- lightweight update cycle
- throttled GPU and disk refresh
- cached status icon generation
- reduced unnecessary widget repaints

## 🌐 Supported Languages

AyoMONITOR currently supports 49 interface languages:

| | | |
|---|---|---|
| 🇵🇱 Polish | 🇬🇧 English | 🇧🇬 Bulgarian |
| 🇨🇿 Czech | 🇩🇰 Danish | 🇩🇪 German |
| 🇪🇸 Spanish | 🇪🇪 Estonian | 🇫🇮 Finnish |
| 🇫🇷 French | 🇭🇺 Hungarian | 🇮🇸 Icelandic |
| 🇮🇹 Italian | 🇱🇹 Lithuanian | 🇱🇻 Latvian |
| 🇳🇱 Dutch | 🇳🇴 Norwegian | 🇵🇹 Portuguese |
| 🇷🇴 Romanian | 🇸🇰 Slovak | 🇸🇪 Swedish |
| 🇺🇦 Ukrainian | 🇬🇷 Greek | 🇬🇪 Georgian |
| 🇹🇷 Turkish | 🇷🇸 Serbian | 🇸🇮 Slovenian |
| 🇪🇸 Catalan | 🇭🇷 Croatian | 🇦🇱 Albanian |
| 🇲🇹 Maltese | 🇲🇰 Macedonian | 🇧🇦 Bosnian |
| 🇦🇲 Armenian | 🇦🇿 Azerbaijani | 🇱🇺 Luxembourgish |
| 🇮🇪 Irish | 🇰🇿 Kazakh | 🇪🇸 Galician |
| 🇪🇸 Basque | 🇫🇷 Corsican | 🇰🇪 Swahili |

## 🏗 Architecture

Current project structure:

- `AyoMonitor.py` - main launcher
- `ayomonitor_api.py` - local embedding API (version 1)
- `config/` - configuration storage
- `core/` - `monitor_main_logic`, `monitor_engine_logic`, `monitor_settings_logic`, `monitor_theme_selector_logic`, `monitor_view_models`
- `gui/` - `monitor_main_ui`, `monitor_settings_ui`, `monitor_overview_ui`, `monitor_preview_ui`, `monitor_settings_language_ui`, `monitor_settings_info_ui`, `monitor_theme_selector_ui`, monitor widgets
- `themes/` - theme definitions used by the active runtime theme selector
- `i18n/` - JSON translations
- `assets/` - branding assets and active UI images
- `screenshots/` - README preview images
- `scripts/` - packaging helpers

`ayomonitor_api.py` exposes `MonitorCore`, `MonitorController`, `MonitorWorkspace` and independent panels. Multiple views can share one sampling core; Qt Quick panels retain QWidget fallbacks. See [modular workspace documentation](docs/MODULAR_WORKSPACE.md).

## 🛠 Technology

- Python 3.10+
- PySide6 (Qt Widgets and Qt Quick)
- psutil
- Pillow

Optional system tools:

- `nvidia-smi` for NVIDIA GPU stats
- `lspci` for generic GPU detection fallback
- `pyside6-qsb` or `qsb` for the titanium shader (the themed sidebar remains available without it)

## 📋 Requirements

- Python 3.10+
- `PySide6`
- `psutil`
- `Pillow`
- optional: `nvidia-smi`
- optional: `lspci`

## ▶ Run

```bash
pip install -r requirements.txt
python AyoMonitor.py
```

## Tests

```bash
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software AYOMONITOR_QTQUICK=1 python3 -m unittest discover -s tests -v
```

## 🧠 GPU Notes

- NVIDIA cards can expose more complete statistics through `nvidia-smi`
- non-NVIDIA hardware uses a Linux fallback path when available
- visible GPU data may vary depending on drivers, kernel support, and system configuration

## ⚙ Config Location

AyoMONITOR stores user settings here:

`~/.config/AyoMONITOR/config.json`

## 📦 Linux Build

The repository includes a local AppImage build pipeline.

1. Create and populate the virtual environment:
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt pyinstaller
```
2. Download `appimagetool` into `.build-tools/`:
```bash
mkdir -p .build-tools
curl -L https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage \
  -o .build-tools/appimagetool-x86_64.AppImage
chmod +x .build-tools/appimagetool-x86_64.AppImage
```
3. Build the AppImage (requires `pyside6-qsb` or Qt 6 `qsb` at build time; the compiled shader is bundled):
```bash
./scripts/build_appimage.sh
```

Output:

```bash
./AyoMONITOR-x86_64.AppImage
```

## 🌌 Ayo Ecosystem

- [AyoUP](https://github.com/Klucznik26/Ayo-UP) - intelligent image upscaler
- [AyoCONVERT](https://github.com/Klucznik26/AyoCONVERT) - intelligent image converter
- [AyoSORT](https://github.com/Klucznik26/AyoSORT) - intelligent image categorization
- [AyoARCHI](https://github.com/Klucznik26/AyoARCHI) - archive image viewer

More projects:

👉 https://klucznik26.github.io/AyoWWW/

## 📜 License

MIT License
