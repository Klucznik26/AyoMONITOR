from PySide6.QtWidgets import QHBoxLayout, QWidget

from gui.monitor_overview_ui import OverviewUI
from gui.monitor_preview_ui import PreviewUI
from gui.monitor_settings_ui import SettingsUI


class WorkspaceUI(QWidget):
    def __init__(self, session_logic, assets_root, parent=None):
        super().__init__(parent)
        self.session_logic = session_logic
        self.assets_root = assets_root
        self.settings_ui = None
        self.overview_ui = None
        self.preview_ui = None
        self._build_ui()

    def _build_ui(self):
        self.setObjectName("main_widget")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        self.settings_ui = SettingsUI(self.assets_root, self)
        self.overview_ui = OverviewUI(self.session_logic, self)
        self.preview_ui = PreviewUI(self.assets_root, self)
        layout.addWidget(self.settings_ui)
        layout.addWidget(self.overview_ui, 1)
        self.preview_ui.setFixedWidth(270)
        layout.addWidget(self.preview_ui, 0)
