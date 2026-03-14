from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QWidget, QGridLayout
from PySide6.QtCore import Qt
from hover_button import HoverButton
from theme_manager import ThemeManager

class LanguageDialog(QDialog):
    def __init__(self, current_theme="dark", parent=None):
        super().__init__(parent)
        s = getattr(parent, 'strings', {}) if parent else {}
        self.setWindowTitle(s.get("language_title", "Wybierz język"))
        self.setModal(True)

        self.selected_language = "pl"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(8)
        
        self.info_label = QLabel(" ")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet(
            "font-size: 18px; font-weight: normal; color: palette(text); "
            "padding: 10px 14px; "
            "background-color: rgba(255, 255, 255, 0.32); "
            "border: 1px solid rgba(255, 255, 255, 0.58); "
            "border-radius: 12px;"
        )
        layout.addWidget(self.info_label)
        
        languages = [
            ("pl", "🇵🇱 Polski"), ("en", "🇬🇧 English"), ("bg", "🇧🇬 Български"),
            ("cs", "🇨🇿 Čeština"), ("da", "🇩🇰 Dansk"), ("de", "🇩🇪 Deutsch"),
            ("es", "🇪🇸 Español"), ("et", "🇪🇪 Eesti"), ("fi", "🇫🇮 Suomi"),
            ("fr", "🇫🇷 Français"), ("hu", "🇭🇺 Magyar"), ("is", "🇮🇸 Íslenska"),
            ("it", "🇮🇹 Italiano"), ("lt", "🇱🇹 Lietuvių"), ("lv", "🇱🇻 Latviešu"),
            ("nl", "🇳🇱 Nederlands"), ("no", "🇳🇴 Norsk"), ("pt", "🇵🇹 Português"),
            ("ro", "🇷🇴 Română"), ("sk", "🇸🇰 Slovenčina"), ("sv", "🇸🇪 Svenska"),
            ("uk", "🇺🇦 Українська"), ("el", "🇬🇷 Ελληνικά"), ("ka", "🇬🇪 ქართული"),
            ("tr", "🇹🇷 Türkçe"), ("sr", "🇷🇸 Српски"), ("sl", "🇸🇮 Slovenščina"),
            ("ca", "🇪🇸 Català"), ("hr", "🇭🇷 Hrvatski"), ("sq", "🇦🇱 Shqip"),
            ("mt", "🇲🇹 Malti")
        ]
        
        columns = 6
        for i, (code, name) in enumerate(languages):
            row = i // columns
            col = i % columns
            
            flag = name.split(' ')[0]
            native_name = name.split(' ', 1)[1] if ' ' in name else name
            
            btn = HoverButton(flag, native_name, code)
            btn.clicked.connect(lambda checked=False, c=code: self.select_language(c))
            btn.hovered.connect(self.on_hover)
            btn.left.connect(self.on_leave)
            grid_layout.addWidget(btn, row, col)
            
        layout.addWidget(grid_widget)
        self.setStyleSheet(ThemeManager.get_stylesheet(current_theme))

    def select_language(self, lang_code):
        self.selected_language = lang_code
        self.accept()
        
    def on_hover(self, flag, native_name, code):
        localized_name = native_name
        parent = self.parent()
        if parent and hasattr(parent, "strings"):
            localized_name = parent.strings.get(f"lang_{code}", native_name)

        if localized_name == native_name:
            self.info_label.setText(native_name)
        else:
            self.info_label.setText(f"{native_name} — {localized_name}")
        
    def on_leave(self):
        self.info_label.setText(" ")