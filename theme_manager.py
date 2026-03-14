import importlib

class ThemeManager:
    @staticmethod
    def get_stylesheet(theme_name="dark"):
        try:
            # Motywy są plikami .py w głównym katalogu, więc importujemy je bezpośrednio po nazwie
            module = importlib.import_module(theme_name)
            theme_data = module.THEME
        except (ModuleNotFoundError, AttributeError):
            # Jeśli motyw nie istnieje lub plik nie zawiera stałej THEME, wracamy do motywu 'dark'
            try:
                from dark import THEME as fallback_theme
                theme_data = fallback_theme
            except (ModuleNotFoundError, ImportError):
                # Ostateczny fallback, jeśli nawet dark.py zniknął
                return "" # Zwróć pusty arkusz stylów
        return ThemeManager._build_css(theme_data)

    @staticmethod
    def _build_css(t):
        return f"""
            QWidget {{ color: {t['text']}; font-size: 11px; font-family: 'Segoe UI', 'Noto Sans', 'Ubuntu', 'DejaVu Sans', sans-serif; }}
            QWidget#main_widget {{ background-color: {t['bg_main']}; }}
            QGroupBox {{ font-weight: bold; border: 1px solid {t['border']}; border-radius: 6px; margin-top: 10px; padding-top: 16px; background-color: {t['bg_panel']}; }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 5px; color: {t['accent']}; background-color: transparent; }}
            QProgressBar {{ border: none; background-color: {t['progress_bg']}; border-radius: 4px; text-align: center; color: #ffffff; font-weight: bold; }}
            QProgressBar::chunk {{ background-color: {t['accent']}; border-radius: 4px; }}
            QProgressBar#cpu_bar::chunk {{ background-color: {t['accent']}; width: 8px; margin: 1px; border-radius: 2px; }}
            QLabel {{ color: {t['text_muted']}; }}
            QFrame#narrowPanel {{ background-color: {t['bg_panel']}; border: 1px solid {t['border']}; border-radius: 6px; }}
            QPushButton#iconButton {{ background-color: transparent; border: none; color: {t['text_muted']}; font-size: 20px; border-radius: 6px; }}
            QPushButton#iconButton:hover {{ background-color: {t['hover']}; color: {t['accent']}; }}
            QPushButton#iconButton[danger="true"]:hover {{ background-color: {t['danger_hover']}; color: {t['danger']}; }}
            QDialog {{ background-color: {t['bg_main']}; color: {t['text']}; font-family: 'Segoe UI', sans-serif; }}
            QComboBox, QPushButton {{ background-color: {t['bg_panel']}; color: {t['text']}; border: 1px solid {t['border']}; border-radius: 4px; padding: 6px; }}
            QComboBox::drop-down {{ border: none; }}
            QPushButton:hover {{ background-color: {t['hover']}; color: {t['accent']}; border: 1px solid {t['accent']}; }}
            QComboBox QAbstractItemView {{ background-color: {t['bg_panel']}; color: {t['text']}; border: 1px solid {t['border']}; selection-background-color: {t['hover']}; }}
        """