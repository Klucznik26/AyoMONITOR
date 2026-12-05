from themes.arctic import THEME as ARCTIC_THEME
from themes.creative import THEME as CREATIVE_THEME
from themes.dark import THEME as DARK_THEME
from themes.light import THEME as LIGHT_THEME
from themes.relax import THEME as RELAX_THEME
from themes.system import THEME as SYSTEM_THEME


_THEME_MAP = {
    'dark': DARK_THEME,
    'light': LIGHT_THEME,
    'creative': CREATIVE_THEME,
    'relax': RELAX_THEME,
    'arctic': ARCTIC_THEME,
    'system': SYSTEM_THEME,
}


class ThemeSelectorLogic:
    @staticmethod
    def get_theme_codes():
        return list(_THEME_MAP.keys())

    @staticmethod
    def get_theme(theme_name: str | None = None) -> dict:
        return _THEME_MAP.get(theme_name or 'dark', DARK_THEME)

    @staticmethod
    def _panel_background(theme: dict) -> str:
        if theme['name'] == 'creative':
            return (
                'qlineargradient(x1:0, y1:0, x2:0, y2:1, '
                'stop:0 #2A1418, stop:1 #4A2A30)'
            )
        return theme['bg_panel']

    @staticmethod
    def get_stylesheet(theme_name: str | None = None) -> str:
        theme = ThemeSelectorLogic.get_theme(theme_name)
        panel_background = ThemeSelectorLogic._panel_background(theme)
        return f"""
        QMainWindow, QWidget#main_widget {{
            background-color: {theme['bg_main']};
            color: {theme['text']};
            font-size: 11px;
        }}
        QFrame#narrowPanel {{
            background: {theme['narrow_bg']};
            border-radius: 14px;
            border: 1px solid {theme['narrow_border']};
        }}
        QFrame#leftPanel,
        QFrame#rightPanel,
        QFrame#glassPanel {{
            background: {panel_background};
            border-radius: 14px;
            border: 1px solid {theme['border']};
        }}
        QLabel {{
            color: {theme['text']};
        }}
        QLabel[secondary="true"] {{
            color: {theme['text_muted']};
        }}
        QLabel#heroDistro {{
            font-size: 28px;
            font-weight: 800;
            color: {theme['title']};
            letter-spacing: 1px;
        }}
        QFrame#heroPanel {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 {theme['bg_panel']},
                stop:1 {theme['bg_panel_alt']});
            border-radius: 16px;
            border: 1px solid {theme['border']};
        }}
        QFrame#narrowPanel QPushButton#iconButton {{
            background-color: transparent;
            border: none;
            border-radius: 10px;
            font-size: 20px;
            color: {theme['icon_color']};
            padding: 0;
        }}
        QFrame#narrowPanel QPushButton#iconButton:hover {{
            background-color: {theme['icon_hover']};
            color: {theme['title']};
        }}
        QFrame#narrowPanel QPushButton#iconButton[danger="true"] {{
            color: {theme['danger']};
        }}
        QFrame#narrowPanel QPushButton#iconButton[danger="true"]:hover {{
            background-color: {theme['danger_hover']};
            color: white;
        }}
        QPushButton {{
            background-color: {theme['button_bg']};
            color: {theme['text']};
            border: 1px solid {theme['border']};
            border-radius: 8px;
            padding: 8px 12px;
        }}
        QPushButton:hover {{
            background-color: {theme['button_hover']};
            border: 1px solid {theme['accent']};
            color: {theme['selection_text'] if theme['name'] in {'dark', 'arctic'} else theme['text']};
        }}
        QPushButton:pressed {{
            background-color: {theme['button_pressed']};
            color: {theme['selection_text']};
        }}
        QPushButton:disabled {{
            background-color: {theme['button_disabled_bg']};
            color: {theme['button_disabled_text']};
            border-color: {theme['border']};
        }}
        QGroupBox {{
            margin-top: 8px;
            padding-top: 8px;
            border-radius: 12px;
            border: 1px solid {theme['border']};
            background-color: {theme['bg_panel_alt']};
            font-weight: 700;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 6px;
            color: {theme['title']};
        }}
        QProgressBar {{
            border-radius: 6px;
            background: {theme['progress_bg']};
            border: 1px solid {theme['border']};
            text-align: center;
            color: {theme['text']};
        }}
        QProgressBar::chunk {{
            border-radius: 5px;
            background-color: {theme['accent']};
        }}
        QComboBox,
        QLineEdit,
        QListView,
        QTreeView,
        QTableWidget {{
            background-color: {theme['field_alt_bg']};
            color: {theme['text']};
            border: 1px solid {theme['border']};
            border-radius: 6px;
        }}
        QComboBox {{
            padding: 4px 6px;
        }}
        QComboBox::drop-down {{
            border: none;
        }}
        QListView::item:selected,
        QTreeView::item:selected,
        QTableWidget::item:selected,
        QComboBox QAbstractItemView {{
            selection-background-color: {theme['selection_bg']};
            selection-color: {theme['selection_text']};
        }}
        QHeaderView::section {{
            background-color: {theme['bg_panel_alt']};
            color: {theme['text']};
            border: none;
            padding: 4px;
        }}
        QScrollBar:vertical {{
            background: {theme['field_bg']};
            width: 12px;
            margin: 2px;
            border-radius: 6px;
        }}
        QScrollBar::handle:vertical {{
            background: {theme['accent_hover']};
            min-height: 24px;
            border-radius: 6px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {theme['accent']};
        }}
        QScrollBar:horizontal {{
            background: {theme['field_bg']};
            height: 12px;
            margin: 2px;
            border-radius: 6px;
        }}
        QScrollBar::handle:horizontal {{
            background: {theme['accent_hover']};
            min-width: 24px;
            border-radius: 6px;
        }}
        QScrollBar::handle:horizontal:hover {{
            background: {theme['accent']};
        }}
        QScrollBar::add-line, QScrollBar::sub-line,
        QScrollBar::add-page, QScrollBar::sub-page {{
            background: transparent;
            border: none;
        }}
        """
