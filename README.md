# AyoMONITOR - System Hardware Monitor
## Download

⬇ Download the latest Linux AppImage from:

https://github.com/Klucznik26/AyoMONITOR/releases

AyoMONITOR is a lightweight and intuitive application for monitoring key hardware components of a Linux operating system, written in Python using the PySide6 (Qt for Python) library. The application provides real-time information about the processor, RAM, disk, graphics card, and basic system data, presenting them in a clear and aesthetically pleasing way.

## Main Features

- **CPU Monitoring:** Displays processor name, physical and logical core count, and current load for each core using dynamic gauges.
- **RAM and SWAP Monitoring:** Shows current RAM and SWAP usage in percentages and absolute values.
- **Disk Monitoring:** Presents the usage of the main filesystem (/) in percentages and absolute values.
- **GPU Monitoring:**
  - **NVIDIA:** If an NVIDIA card is detected and `nvidia-smi` is installed, the app displays the card name, its load, and VRAM usage.
  - **Generic:** For other graphics cards or if `nvidia-smi` is missing, the app attempts to read general GPU load from `/sys/class/drm/`.
- **System Information:** Basic data such as Linux distribution, kernel version, system architecture, and hostname.
- **Dynamic Status Icon:** A small icon in the "Pillow Status" section that changes color depending on the average CPU load (green: low, orange: medium, red: high).
- **Customizable Themes:** Ability to choose from several predefined graphical themes (dark, light, creative, relax, arctic) to customize the application's appearance.
- **Multilingual Support:** Supports multiple user interface languages, with the ability to easily add new translations.
- **Lightweight and Efficient:** Designed for minimal system resource consumption.

## Screenshots

![AyoMONITOR GUI](screenshots/GUI.png)

## Requirements

- Python 3.x
- Python libraries: `PySide6`, `psutil`, `Pillow`
- System tools (optional, for full GPU functionality): `nvidia-smi` (for NVIDIA cards), `lspci` (for generic GPU detection).

## Installation and Usage

It is recommended to use a virtual environment to avoid dependency conflicts with system packages.

1.  **Clone the repository (if available) or download the project files:**
    ```bash
    git clone https://github.com/YourUsername/AyoMONITOR.git
    cd AyoMONITOR
    ```
    (If you don't use Git, just navigate to the project directory.)

2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install required Python libraries:**
    ```bash
    pip install -r requirements.txt
    ```
    (Ensure the `requirements.txt` file contains `Pillow`, `psutil`, `PySide6`.)

4.  **Run the application:**
    ```bash
    python AyoMonitor.py
    ```

## Configuration

The application stores its settings (theme, language) in the `config.json` file. This file is automatically created in the standard user configuration directory:

`~/.config/AyoMONITOR/config.json`

You can edit this file manually or change the settings using the application's interface.

## Adding New Themes

To add a new theme:
1.  Create a new `.py` file in the main project directory (e.g., `my_theme.py`).
2.  Define a `THEME` dictionary inside it containing colors and a name, modeling it after existing theme files (e.g., `dark.py`, `light.py`).
3.  Add the name of your theme to the `themes` list in `settings_dialog.py` to make it available in the user interface.

## Adding New Languages

To add a new translation:
1.  Create a new `.json` file in the `i18n` directory (e.g., `fr.json` for French).
2.  Copy the key-value structure from an existing translation file (e.g., `en.json` or `pl.json`) and translate the values.
3.  Add the language code and its name to the `languages` list in `language_dialog.py` to make it available in the user interface.

## Creating an AppImage (Distribution)

AyoMONITOR is designed to be easily packaged into the AppImage format, which allows distributing the application as a single executable file that runs on most Linux distributions without having to install dependencies. This process typically involves using tools such as `PyInstaller` in combination with `appimagetool` or `linuxdeploy`.

---

**Author:** Marek

**License:** (If you have a license, add it here, e.g., MIT License)

---
