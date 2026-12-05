#!/usr/bin/env python3
import os
import sys

from PySide6.QtWidgets import QApplication

from core.monitor_settings_logic import APP_NAME, APP_VERSION

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    from gui.monitor_main_ui import MainUI
    window = MainUI()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
