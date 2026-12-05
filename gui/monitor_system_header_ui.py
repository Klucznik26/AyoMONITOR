"""Compact technical system heading, independent of the monitoring engine."""
import re

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QFontMetrics, QPalette
from PySide6.QtWidgets import QApplication, QFrame, QLabel, QSizePolicy, QVBoxLayout

from gui.monitor_cpu_grid_ui import _color


def split_distro_name(name):
    """Split only an explicit final parenthesized edition; never guess one."""
    name = str(name or "").strip()
    match = re.fullmatch(r"(.+?)\s+\(([^()]+)\)", name)
    if match:
        return match.group(1).strip(), match.group(2).strip()
    return name, ""


def _mix(a, b, amount):
    return QColor.fromRgbF(
        a.redF() + (b.redF() - a.redF()) * amount,
        a.greenF() + (b.greenF() - a.greenF()) * amount,
        a.blueF() + (b.blueF() - a.blueF()) * amount,
    )


class HeaderLabel(QLabel):
    """Keep long distro names inside the panel, with the original in a tooltip."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.full_text = ""
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)

    def set_heading(self, value):
        self.full_text = value.upper()
        self.setToolTip(value)
        self._elide()

    def _elide(self):
        if not hasattr(self, "full_text"):
            return
        width = self.contentsRect().width()
        text = (QFontMetrics(self.font()).elidedText(
            self.full_text, Qt.TextElideMode.ElideRight, width)
            if width > 0 else self.full_text)
        self.setText(text)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._elide()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            self._elide()


class SystemHeaderUI(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("heroPanel")
        self.setFixedHeight(78)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 5, 16, 5)
        layout.setSpacing(3)
        layout.addStretch(1)
        self.title = HeaderLabel(self)
        self.title.setObjectName("heroDistro")
        self.subtitle = HeaderLabel(self)
        self.subtitle.setObjectName("heroEdition")
        for label, size, spacing in ((self.title, 24, 1.3),
                                     (self.subtitle, 13, 0.9)):
            font = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
            font.setStyleHint(QFont.StyleHint.Monospace)
            font.setFixedPitch(True)
            font.setPixelSize(size)
            font.setWeight(QFont.Weight.Normal)
            font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, spacing)
            label.setFont(font)
            layout.addWidget(label)
        layout.addStretch(1)
        self.subtitle.hide()
        self.apply_theme({})

    def set_distro(self, name):
        title, subtitle = split_distro_name(name)
        self.setToolTip(name)
        self.title.set_heading(title)
        self.subtitle.set_heading(subtitle)
        self.subtitle.setVisible(bool(subtitle))

    def apply_theme(self, theme):
        # QSS may set the widget's Base brush to transparent. Resolve native
        # system roles from the application palette instead of that brush.
        palette = QApplication.palette()
        base = _color(theme.get("bg_panel", ""), palette, QPalette.ColorRole.Window)
        alt = _color(theme.get("bg_panel_alt", ""), palette, QPalette.ColorRole.Base)
        text = _color(theme.get("title", ""), palette, QPalette.ColorRole.WindowText)
        muted = _color(theme.get("text_muted", ""), palette, QPalette.ColorRole.Mid)
        border = theme.get("border", "palette(mid)")
        if base.alpha() < 255:
            base = _mix(palette.color(QPalette.ColorRole.Window), base, base.alphaF())
        if alt.alpha() < 255:
            alt = _mix(base, alt, alt.alphaF())
        top = _mix(base, text, 0.055).name()
        bottom = _mix(base, alt, 0.65).name()
        self.setStyleSheet(
            f"QFrame#heroPanel {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
            f"stop:0 {top}, stop:0.55 {base.name()}, stop:1 {bottom}); "
            f"border: 1px solid {border}; border-radius: 16px; }}"
            f"QLabel#heroDistro {{ color: {text.name()}; background: transparent; border: none; }}"
            f"QLabel#heroEdition {{ color: {muted.name()}; background: transparent; border: none; }}"
        )
