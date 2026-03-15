import importlib

class ThemeManager:
    @staticmethod
    def get_stylesheet(theme_name="dark"):
        try:
            module_name = f"{__package__}.{theme_name}" if __package__ else theme_name
            module = importlib.import_module(module_name)
            theme_data = module.THEME
        except (ModuleNotFoundError, AttributeError):
            # Jeśli motyw nie istnieje lub plik nie zawiera stałej THEME, wracamy do motywu 'dark'
            try:
                if __package__:
                    fallback_theme = importlib.import_module(f"{__package__}.dark").THEME
                else:
                    from themes.dark import THEME as fallback_theme
                theme_data = fallback_theme
            except (ModuleNotFoundError, ImportError):
                # Ostateczny fallback, jeśli nawet dark.py zniknął
                return "" # Zwróć pusty arkusz stylów
        return ThemeManager._build_css(theme_data)

    @staticmethod
    def _build_css(t):
        narrow_bg = t.get("narrow_bg", t["bg_panel"])
        narrow_border = t.get("narrow_border", t["border"])
        return f"""
            QWidget {{ color: {t['text']}; font-size: 11px; font-family: 'Segoe UI', 'Noto Sans', 'Ubuntu', 'DejaVu Sans', sans-serif; }}
            QWidget#main_widget {{ background-color: {t['bg_main']}; }}
            QFrame#rightPanel {{
                background-color: {t['bg_panel']};
                border: 1px solid {t['border']};
                border-radius: 10px;
            }}
            QGroupBox {{
                font-weight: bold;
                border: 1px solid {t['border']};
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 16px;
                background-color: {t['bg_panel_alt']};
            }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 5px; color: {t['title']}; background-color: transparent; }}
            QProgressBar {{
                border: 1px solid {t['border']};
                background-color: {t['progress_bg']};
                border-radius: 4px;
                text-align: center;
                color: {t['selection_text']};
                font-weight: bold;
            }}
            QProgressBar::chunk {{ background-color: {t['accent']}; border-radius: 4px; }}
            QProgressBar#cpu_bar::chunk {{ background-color: {t['accent']}; width: 8px; margin: 1px; border-radius: 2px; }}
            QLabel {{ color: {t['text']}; }}
            QLabel[secondary="true"] {{ color: {t['text_muted']}; }}
            QLabel#cornerLogo {{
                min-width: 150px;
                min-height: 150px;
                padding: 0;
                background-color: {t['corner_bg']};
                border: 1px solid {t['border']};
                border-radius: 10px;
            }}
            QFrame#narrowPanel {{
                background: {narrow_bg};
                border: 1px solid {narrow_border};
                border-radius: 10px;
            }}
            QPushButton#iconButton {{
                background-color: transparent;
                border: none;
                color: {t['text']};
                font-size: 20px;
                border-radius: 6px;
            }}
            QPushButton#iconButton:hover {{ background-color: {t['hover']}; color: {t['title']}; }}
            QPushButton#iconButton[danger="true"]:hover {{ background-color: {t['danger_hover']}; color: {t['danger']}; }}
            QDialog {{ background-color: {t['bg_main']}; color: {t['text']}; font-family: 'Segoe UI', sans-serif; }}
            QPushButton {{
                background-color: {t['button_bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 6px;
                padding: 6px 10px;
            }}
            QPushButton:hover {{
                background-color: {t['button_hover']};
                color: {t['text']};
                border: 1px solid {t['border']};
            }}
            QPushButton:pressed {{
                background-color: {t['button_pressed']};
            }}
            QPushButton:disabled {{
                background-color: {t['button_disabled_bg']};
                color: {t['button_disabled_text']};
                border-color: {t['border']};
            }}
            QComboBox {{
                background-color: {t['field_bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 4px;
                padding: 4px 6px;
            }}
            QComboBox::drop-down {{ border: none; }}
            QComboBox QAbstractItemView {{
                background-color: {t['field_alt_bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                selection-background-color: {t['selection_bg']};
                selection-color: {t['selection_text']};
            }}
        """
