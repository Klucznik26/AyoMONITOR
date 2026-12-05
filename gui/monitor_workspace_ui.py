"""Optional assembly of independent AyoMONITOR panels."""
from PySide6.QtWidgets import QHBoxLayout, QWidget
from core.monitor_paths import resource_path
from gui.monitor_overview_ui import OverviewUI
from gui.monitor_preview_ui import PreviewUI
from gui.monitor_settings_ui import SettingsUI
from gui.monitor_signature_ui import SignatureUI
from gui.monitor_controller import MonitorController


class WorkspaceUI(QWidget):
    def __init__(self, session_logic=None, assets_root=None, parent=None, *,
                 core=None, with_settings=True, theme_provider=None,
                 signature_factory=SignatureUI, with_clock=True,
                 with_history=True, preview_width=270):
        super().__init__(parent)
        if core is None and session_logic is None:
            raise ValueError("A MonitorCore or passive session is required")
        self.core = core
        self.session_logic = core.session if core is not None else session_logic
        self.assets_root = assets_root or resource_path("assets")
        self.theme_provider = theme_provider
        self.setObjectName("main_widget")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        self.settings_ui = SettingsUI(self.assets_root, self) if with_settings else None
        self.overview_ui = OverviewUI(self.session_logic, self)
        self.preview_ui = PreviewUI(self.assets_root, self, signature_factory=signature_factory,
                                    with_clock=with_clock, with_history=with_history)
        if self.settings_ui is not None:
            layout.addWidget(self.settings_ui)
        layout.addWidget(self.overview_ui, 1)
        if with_clock or with_history or signature_factory is not None:
            self.preview_ui.setFixedWidth(max(260, int(preview_width)))
            layout.addWidget(self.preview_ui, 0)
        else:
            self.preview_ui.hide()
        self.controller = None
        if core is not None:
            self.controller = MonitorController(core, self, overview=self.overview_ui,
                                                history=self.preview_ui.history,
                                                clock=self.preview_ui.clock_widget,
                                                theme_provider=theme_provider)

    def refresh_style(self):
        if self.controller is not None:
            self.controller.refresh_style()
            if self.settings_ui is not None:
                from core.monitor_theme_selector_logic import ThemeSelectorLogic
                theme = (self.theme_provider() if self.theme_provider is not None
                         else ThemeSelectorLogic.get_theme(self.core.current_theme))
                self.settings_ui.apply_theme(theme)
