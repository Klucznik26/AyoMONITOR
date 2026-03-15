import sys

from PySide6.QtWidgets import QApplication

from gui.main_window import SystemMonitor


def main():
    app = QApplication(sys.argv)
    window = SystemMonitor()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
