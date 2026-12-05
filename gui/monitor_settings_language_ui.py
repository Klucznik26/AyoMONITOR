import json
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication, QDialog, QGridLayout, QLabel, QVBoxLayout, QWidget

from config.settings import ConfigManager
from core.monitor_paths import resource_path
from core.monitor_theme_selector_logic import ThemeSelectorLogic
from core.monitor_settings_logic import SettingsLogic
from gui.monitor_dialog_title_ui import FileDialogTitleBar, _color
from gui.monitor_cabochon_ui import CabochonOptionUI
from gui.monitor_silver_orbit_ui import install_silver_orbit

SAFE_NATIVE_LABELS = {
    "hi": "Hindi",
}


def _load_flag_svgs():
    """Load bundled vector art, never a system font or a network resource."""
    directory = Path(resource_path("assets", "icons"))
    flags = {}
    for path in sorted(directory.glob("language_flags_[0-9]*.json")):
        try:
            flags.update(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:
            print(f"[AyoMONITOR] Cannot load flags {path.name}: {exc}")
    return flags


def _flag_country(symbol):
    # Preserve the existing country assignments without rendering emoji.
    return "".join(chr(ord(c) - 0x1F1E6 + ord("a"))
                   for c in symbol if 0x1F1E6 <= ord(c) <= 0x1F1FF)


_GLOBE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
<circle cx="24" cy="24" r="20" fill="#2879a5" stroke="#d2ecec" stroke-width="2"/>
<path d="M5 24h38M9 14h30M9 34h30" fill="none" stroke="#d2ecec" stroke-width="1.5"/>
<ellipse cx="24" cy="24" rx="9" ry="20" fill="none" stroke="#d2ecec" stroke-width="1.5"/>
</svg>"""


class SettingsLanguageOptionUI(CabochonOptionUI):
    def __init__(self, flag, native_name, code, parent=None, flag_svg=None,
                 accent=None, selected=False):
        super().__init__(flag, native_name, code, parent, flag_svg, accent, selected,
                         art_aspect=1.0 if code == "isv" else 4.0/3.0)


class SettingsLanguageUI(QDialog):
    language_selected = Signal(str)

    def __init__(self, current_theme='dark', strings=None, languages=None, parent=None, *, current_language=None):
        super().__init__(parent)
        self.parent_strings = strings or {}
        self.selected_language = None
        options = list(SettingsLogic.get_language_options() if languages is None else languages)
        tr = lambda key: self.parent_strings.get(key, key)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setWindowTitle(self.parent_strings.get('select_language_title', self.parent_strings.get('language_title', 'Select language')).rstrip(':'))
        self.setModal(True)
        self.setMinimumSize(645, 650)
        self.setObjectName("ayoLanguageDialog")

        theme = ThemeSelectorLogic.get_theme(current_theme)
        palette = self.palette()
        normal = _color(theme['icon_color'], palette, QPalette.ColorRole.WindowText)
        active = _color(theme['title'], palette, QPalette.ColorRole.WindowText)
        selected = _color(theme['selection_text'], palette, QPalette.ColorRole.HighlightedText)
        disabled = _color(theme['text_muted'], palette, QPalette.ColorRole.Mid)
        accent = _color(theme['accent'], palette, QPalette.ColorRole.Highlight)

        self.setStyleSheet(
            f"QDialog#ayoLanguageDialog {{ background: {theme['bg_main']};"
            f" border: 1px solid {theme['border']}; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 1)
        layout.setSpacing(0)
        layout.addWidget(FileDialogTitleBar(
            self, theme, normal, active, selected, disabled,
            translate=lambda key: self.parent_strings.get(key, self.parent_strings.get('btn_close', 'Close')),
            emblem_shape='<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
        ))

        self.main_container = QWidget(self)
        self.main_container.setObjectName('languageSelectorRoot')
        self.main_container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.main_container.setStyleSheet(
            f"QWidget#languageSelectorRoot {{ background: {theme['bg_main']}; border: none; }}"
        )
        layout.addWidget(self.main_container)
        container_layout = QVBoxLayout(self.main_container)
        container_layout.setContentsMargins(16, 12, 16, 16)
        container_layout.setSpacing(8)

        self.info_label = QLabel(" ")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setMinimumHeight(44)
        self.info_label.setStyleSheet(
            f"font-size: 16px; font-weight: 500; color: {theme['text']}; "
            f"background: {theme['field_alt_bg']}; border: 1px solid {theme['border']}; "
            "border-radius: 9px; padding: 6px 12px;"
        )
        container_layout.addWidget(self.info_label)
        self._current_code = current_language or ConfigManager().get('language')
        self._current_label = next(
            ((flag, native_name, code) for code, flag, native_name in options
             if code == self._current_code), None
        )

        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(8)

        flag_svgs = _load_flag_svgs()
        columns = 7
        for i, (code, flag, native_name) in enumerate(options):
            row = i // columns
            col = i % columns
            svg = _GLOBE_SVG if code == 'isv' else flag_svgs.get(_flag_country(flag))
            btn = SettingsLanguageOptionUI(flag, native_name, code, flag_svg=svg,
                                           accent=accent, selected=(code == self._current_code))
            btn.setProperty('monitorLanguageOrbit', True)
            btn.clicked.connect(lambda _checked=False, c=code: self.select_language(c))
            btn.hovered.connect(self.on_hover)
            btn.left.connect(self.on_leave)
            grid_layout.addWidget(btn, row, col)

        container_layout.addWidget(grid_widget)
        self.on_leave()
        install_silver_orbit(QApplication.instance())

    def select_language(self, code):
        self.selected_language = code
        self.language_selected.emit(code)
        self.accept()

    def on_hover(self, _flag, native_name, _code):
        code = _code
        key = f"lang_{code}"
        localized_name = self.parent_strings.get(key, key)
        safe_native_name = SAFE_NATIVE_LABELS.get(code, native_name)

        if localized_name == key:
            localized_name = safe_native_name

        if localized_name == safe_native_name:
            self.info_label.setText(safe_native_name)
        else:
            self.info_label.setText(f"{safe_native_name} — {localized_name}")

    def on_leave(self):
        if self._current_label:
            self.on_hover(*self._current_label)
        else:
            self.info_label.setText(" ")
