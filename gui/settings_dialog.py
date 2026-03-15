from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QWidget, QGridLayout
from PySide6.QtCore import Qt
from gui.hover_button import HoverButton
from themes.manager import ThemeManager


class SettingsDialog(QDialog):
    def __init__(self, current_theme="dark", strings=None, parent=None):
        super().__init__(parent)
        s = strings or {}
        self.setWindowTitle(s.get("select_theme_title", s.get("settings_title", "Wybierz motyw")).rstrip(":"))
        self.setModal(True)
        self.setFixedSize(350, 320)

        self.selected_theme = current_theme

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(15)
        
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
        
        themes = [
            ("dark", s.get("theme_dark", "Ciemny"), "🌙"),
            ("light", s.get("theme_light", "Jasny"), "☀️"),
            ("creative", s.get("theme_creative", "Kreatywny"), "🎨"),
            ("relax", s.get("theme_relax", "Relaksacyjny"), "🌿"),
            ("arctic", s.get("theme_arctic", "Arktyczny"), "❄️"),
            ("system", s.get("theme_system", "Systemowy"), "🖥️")
        ]
        
        columns = 3
        for i, (code, name, icon) in enumerate(themes):
            row = i // columns
            col = i % columns
            
            btn = HoverButton(icon, name, code)
            
            btn.clicked.connect(lambda checked=False, c=code: self.select_theme(c))
            btn.hovered.connect(self.on_hover)
            btn.left.connect(self.on_leave)
            grid_layout.addWidget(btn, row, col)
            
        layout.addWidget(grid_widget)

        self.setStyleSheet(ThemeManager.get_stylesheet(current_theme))

    def select_theme(self, theme_id):
        self.selected_theme = theme_id
        self.accept()
        
    def on_hover(self, flag, native_name, code):
        self.info_label.setText(native_name)
        
    def on_leave(self):
        self.info_label.setText(" ")
