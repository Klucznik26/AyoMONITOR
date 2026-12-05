import os

from PySide6.QtCore import QEvent, Qt, Signal
from PySide6.QtGui import QColor, QMouseEvent
from PySide6.QtWidgets import QDialog, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from core.monitor_settings_logic import SettingsLogic
from core.monitor_theme_selector_dialog_logic import THEME_FILENAMES, THEME_GLOWS
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from core.monitor_theme_selector_preview_logic import THEME_COLORS
from gui.monitor_theme_selector_widgets import HoverButton


class ThemeSelectorUI(QDialog):
    theme_selected = Signal(str)

    def __init__(self, _translator=None, parent=None):
        super().__init__(parent)
        self.current_theme = getattr(parent, "current_theme_name", "dark") if parent else "dark"
        self.preview_theme = self.current_theme

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setObjectName("TransparentThemeDialog")
        self.setModal(True)
        self.setMinimumSize(510, 486)
        self._build_ui()
        self.apply_preview_theme()
        self._update_selected_button()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.main_container = QWidget(self)
        self.main_container.setObjectName("MainContainer")
        self.main_container.setStyleSheet("QDialog#TransparentThemeDialog { background: transparent; border: none; } QWidget#MainContainer { background: transparent; border: none; }")
        layout.addWidget(self.main_container)

        container_layout = QVBoxLayout(self.main_container)
        container_layout.setContentsMargins(5, 5, 5, 5)
        self.glass_panel = QFrame(self.main_container)
        self.glass_panel.setObjectName("GlassPanel")
        glass_layout = QVBoxLayout(self.glass_panel)
        glass_layout.setContentsMargins(6, 6, 6, 6)
        glass_layout.setSpacing(5)
        container_layout.addWidget(self.glass_panel)

        self.title_label = QLabel(SettingsLogic.tr("select_theme_title", "Wybierz motyw").rstrip(":"))
        self.title_label.setAlignment(Qt.AlignCenter)
        title_font = self.title_label.font()
        title_font.setPointSize(16)
        title_font.setBold(True)
        self.title_label.setFont(title_font)

        self.btn_close = QPushButton("✕")
        self.btn_close.setFixedSize(30, 30)
        self.btn_close.setCursor(Qt.PointingHandCursor)
        self.btn_close.clicked.connect(self.reject)

        top_bar = QHBoxLayout()
        left_spacer = QWidget()
        left_spacer.setFixedSize(30, 30)
        top_bar.addWidget(left_spacer)
        top_bar.addStretch()
        top_bar.addWidget(self.title_label)
        top_bar.addStretch()
        top_bar.addWidget(self.btn_close)
        glass_layout.addLayout(top_bar)

        self.info_label = QLabel(" ")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setFixedHeight(32)
        glass_layout.addWidget(self.info_label)
        self._build_grid(glass_layout)

        self.btn_confirm = QPushButton(SettingsLogic.tr("btn_apply", "Apply"))
        self.btn_confirm.setCursor(Qt.PointingHandCursor)
        self.btn_confirm_shadow = QGraphicsDropShadowEffect(self.btn_confirm)
        self.btn_confirm_shadow.setBlurRadius(15)
        self.btn_confirm_shadow.setOffset(0, 0)
        self.btn_confirm_shadow.setColor(QColor(4, 227, 138, 60))
        self.btn_confirm.setGraphicsEffect(self.btn_confirm_shadow)
        self.btn_confirm.installEventFilter(self)
        self.btn_confirm.clicked.connect(self.confirm_theme)

        bottom_bar = QHBoxLayout()
        bottom_bar.addStretch()
        bottom_bar.addWidget(self.btn_confirm)
        bottom_bar.addStretch()
        glass_layout.addLayout(bottom_bar)



    def _root_style(self, data: dict) -> str:
        return (
            "QWidget#MainContainer {"
            f"background-color: {data['window_bg']};"
            "border-radius: 26px;"
            "}"
        )

    def _build_grid(self, layout):
        names = {code: SettingsLogic.tr(f"theme_{code}", code.title()) for code in ThemeSelectorLogic.get_theme_codes()}
        assets_dir = os.path.join(os.path.dirname(__file__), "..", "assets", "themes_logo")
        fallback_path = os.path.join(os.path.dirname(__file__), "..", "assets", "ayomonitor.png")
        grid_widget = QWidget()
        pyramid_layout = QVBoxLayout(grid_widget)
        pyramid_layout.setSpacing(-30)
        index = 0
        codes = ThemeSelectorLogic.get_theme_codes()
        for row_idx, count in enumerate([1, 2, 3]):
            row_layout = QHBoxLayout()
            row_layout.addStretch()
            for _ in range(count):
                if index >= len(codes):
                    break
                code = codes[index]
                icon_path = os.path.join(assets_dir, THEME_FILENAMES[code])
                if not os.path.exists(icon_path):
                    icon_path = fallback_path
                button = HoverButton(icon_path, names[code], code, is_top=row_idx == 0, glow_color=THEME_GLOWS[code])
                button.clicked.connect(lambda _checked=False, value=code: self.on_theme_clicked(value))
                button.hovered.connect(self.on_hover)
                button.left.connect(self.on_leave)
                row_layout.addWidget(button)
                index += 1
            row_layout.addStretch()
            pyramid_layout.addLayout(row_layout)
        layout.addWidget(grid_widget)

    def eventFilter(self, obj, event):
        if obj == self.btn_confirm:
            if event.type() == QEvent.Enter:
                self.btn_confirm_shadow.setColor(QColor(4, 227, 138, 110))
                self.btn_confirm_shadow.setBlurRadius(20)
            elif event.type() == QEvent.Leave:
                self.btn_confirm_shadow.setColor(QColor(4, 227, 138, 60))
                self.btn_confirm_shadow.setBlurRadius(15)
        return super().eventFilter(obj, event)

    def on_theme_clicked(self, theme_code):
        self.preview_theme = theme_code
        self.apply_preview_theme()
        self._update_selected_button()

    def _update_selected_button(self):
        for button in self.findChildren(HoverButton):
            button.set_selected(button.code == self.preview_theme)

    def confirm_theme(self):
        self.current_theme = self.preview_theme
        self.theme_selected.emit(self.current_theme)
        self.accept()

    def apply_preview_theme(self):
        data = THEME_COLORS.get(self.preview_theme, THEME_COLORS['dark'])
        self.main_container.setStyleSheet(
            "QDialog#TransparentThemeDialog { background: transparent; border: none; } "
            + self._root_style(data)
        )
        self.title_label.setStyleSheet(f"color: {data['text']}; background: transparent; border: none;")
        self.info_label.setStyleSheet(
            "font-size: 18px; font-weight: normal; "
            f"color: {data['text']}; "
            "padding: 10px 14px; "
            "border-radius: 12px; "
            "background-color: transparent; "
            "border: none;"
        )
        self.glass_panel.setStyleSheet(
            "QFrame#GlassPanel {"
            f"background-color: {data['panel_bg']};"
            "border-radius: 20px;"
            f"border: 1px solid {data['border']};"
            "}"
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
        runtime_theme = ThemeSelectorLogic.get_theme(self.preview_theme)
        self.btn_confirm.setStyleSheet(
            f"QPushButton {{ background-color: {runtime_theme['button_bg']}; border-radius: 18px; border: 1px solid {runtime_theme['border']}; padding: 10px 30px; font-size: 14px; font-weight: bold; color: {runtime_theme['text']}; }}"
            f" QPushButton:hover {{ background-color: {runtime_theme['button_hover']}; border: 1px solid {runtime_theme['accent']}; }}"
            f" QPushButton:pressed {{ background-color: {runtime_theme['button_pressed']}; color: {runtime_theme['selection_text']}; }}"
        )
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 5)
        glow_color = QColor(data['glow'])
        glow_color.setAlpha(60)
        shadow.setColor(glow_color)
        self.glass_panel.setGraphicsEffect(shadow)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.LeftButton and hasattr(self, "_drag_pos"):
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def on_hover(self, theme_name, _code):
        self.info_label.setText(theme_name)

    def on_leave(self):
        self.info_label.setText(" ")
