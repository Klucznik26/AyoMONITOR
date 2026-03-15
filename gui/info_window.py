import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout, QWidget
from core.paths import resource_path


class InfoWindow(QDialog):
    def __init__(self, strings=None, base_style="", parent=None):
        super().__init__(parent)
        strings = strings or {}

        info_title = strings.get("info_title", "O programie AyoMONITOR")
        self.setWindowTitle(f"{info_title} v 1.1.0")
        self.setFixedSize(450, 680)
        self.setStyleSheet(
            base_style
            + """
            QLabel#Section { font-size: 15px; font-weight: bold; margin-top: 15px; }
            QLabel#Text { font-size: 12px; }
            QPushButton { padding: 10px; font-weight: bold; }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 20)
        layout.setSpacing(10)

        self.banner = QLabel()
        self._load_banner()
        layout.addWidget(self.banner)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(25, 10, 25, 10)

        title = QLabel("AyoMONITOR v 1.1.0")
        title.setObjectName("Section")
        title.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(title)

        description = QLabel(
            strings.get(
                "info_desc_main",
                "AyoMONITOR is a lightweight desktop monitor for CPU, memory, disk, GPU and core system information.",
            )
        )
        description.setObjectName("Text")
        description.setWordWrap(True)
        content_layout.addWidget(description)

        layout.addWidget(content)
        layout.addStretch()

        btn_close = QPushButton(strings.get("btn_close", "Close"))
        btn_close.clicked.connect(self.accept)

        btn_container = QVBoxLayout()
        btn_container.setContentsMargins(25, 0, 25, 0)
        btn_container.addWidget(btn_close)
        layout.addLayout(btn_container)

    def _load_banner(self):
        banner_path = resource_path("assets", "Ayo.png")
        if not os.path.exists(banner_path):
            return

        pix = QPixmap(banner_path)
        if pix.isNull():
            return

        self.banner.setPixmap(
            pix.scaled(
                450,
                250,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
