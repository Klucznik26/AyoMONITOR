from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from core.monitor_theme_selector_logic import ThemeSelectorLogic
from core.monitor_theme_selector_preview_logic import THEME_COLORS
from gui.monitor_settings_language_widgets import HoverButton


class SettingsLanguageUI(QDialog):
    def __init__(self, current_theme="dark", strings=None, languages=None, parent=None):
        super().__init__(parent)
        s = strings or {}
        self.parent_strings = s
        self.current_theme = current_theme
        self.setWindowTitle(s.get("select_language_title", s.get("language_title", "Wybierz język")).rstrip(":"))
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setObjectName("TransparentLanguageDialog")
        self.setModal(True)
        self.setFixedSize(670, 620)

        self.selected_language = "pl"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.main_container = QWidget(self)
        self.main_container.setObjectName("languageSelectorRoot")
        layout.addWidget(self.main_container)
        container_layout = QVBoxLayout(self.main_container)
        container_layout.setContentsMargins(20, 20, 20, 20)

        top_bar = QHBoxLayout()
        top_bar.addStretch()
        self.btn_close = QPushButton("✕")
        self.btn_close.setFixedSize(30, 30)
        self.btn_close.clicked.connect(self.reject)
        top_bar.addWidget(self.btn_close)
        container_layout.addLayout(top_bar)

        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(8)

        self.info_label = QLabel(" ")
        self.info_label.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(self.info_label)

        languages = languages or []
        columns = 7
        for i, (code, flag, native_name) in enumerate(languages):
            row = i // columns
            col = i % columns
            btn = HoverButton(flag, native_name, code)
            btn.clicked.connect(lambda checked=False, c=code: self.select_language(c))
            btn.hovered.connect(self.on_hover)
            btn.left.connect(self.on_leave)
            grid_layout.addWidget(btn, row, col)

        container_layout.addWidget(grid_widget)
        self._apply_theme(current_theme)



    def _root_style(self, data: dict) -> str:
        return (
            "QWidget#languageSelectorRoot {"
            f"background-color: {data['window_bg']};"
            "border-radius: 26px;"
            "}"
        )

    def _apply_theme(self, current_theme):
        data = THEME_COLORS.get(current_theme, THEME_COLORS['dark'])
        self.setStyleSheet(
            ThemeSelectorLogic.get_stylesheet(current_theme)
            + "\nQDialog#TransparentLanguageDialog { background: transparent; border: none; }\n"
            + self._root_style(data)
        )
        self.btn_close.setStyleSheet(
            "QPushButton {"
            f"color: {data['text']};"
            "background: transparent;"
            "border: none;"
            "border-radius: 10px;"
            "font-size: 16px;"
            "}"
            "QPushButton:hover {"
            f"background: {data['close_hover']};"
            "color: white;"
            "}"
        )
        self.info_label.setStyleSheet(
            "font-size: 18px; font-weight: normal; "
            f"color: {data['text']}; "
            "padding: 10px 14px; "
            "background-color: rgba(255, 255, 255, 0.18); "
            f"border: 1px solid {data['border']}; "
            "border-radius: 12px;"
        )

    def select_language(self, lang_code):
        self.selected_language = lang_code
        self.accept()

    def on_hover(self, flag, native_name, code):
        localized_name = self.parent_strings.get(f"lang_{code}", native_name)
        if localized_name == native_name:
            self.info_label.setText(native_name)
        else:
            self.info_label.setText(f"{native_name} — {localized_name}")

    def on_leave(self):
        self.info_label.setText(" ")

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.LeftButton and hasattr(self, "_drag_pos"):
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
