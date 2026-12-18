"""
Sample of every generic role / state the shared themes are expected to style.

Used by the CSS editor preview ("Roles & States" tab) and by ``examples/theme_demo.py``.
Hover and pressed states are forced (WA_UnderMouse / setDown) so they show in a still screenshot.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QGridLayout, QLabel, QPushButton, QListWidget, QSlider, QVBoxLayout,
    QHBoxLayout, QFrame, QAbstractItemView, QStyle
)

from pyside6helpers.css import set_style_property


STATES = ["Normal", "Hover", "Pressed", "Checked", "Disabled", "Disabled checked"]
VARIANTS = [("Default", None), ("Accent 1", "1"), ("Accent 2", "2")]


class _ForcedHoverButton(QPushButton):
    """Always drawn hovered (for previews)"""
    def initStyleOption(self, option):
        super().initStyleOption(option)
        option.state |= QStyle.State_MouseOver


class _ForcedDownButton(QPushButton):
    """Stays pressed (for previews)"""
    def __init__(self, text):
        super().__init__(text)
        self.setDown(True)

    def mouseReleaseEvent(self, e):
        super().mouseReleaseEvent(e)
        self.setDown(True)


def _make_button(state: str, accent: str | None) -> QPushButton:
    if state == "Hover":
        button = _ForcedHoverButton(state)
    elif state == "Pressed":
        button = _ForcedDownButton(state)
    else:
        button = QPushButton(state)

    if "hecked" in state:
        button.setCheckable(True)
        button.setChecked(True)
    if state.startswith("Disabled"):
        button.setEnabled(False)
    if accent is not None:
        set_style_property(button, "accent", accent)
    return button


class RolesWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        #
        # Buttons
        header = QLabel("Buttons")
        set_style_property(header, "role", "header")
        layout.addWidget(header)

        buttons = QGridLayout()
        for column, state in enumerate(STATES):
            buttons.addWidget(QLabel(state), 0, column + 1, alignment=Qt.AlignCenter)
        for row, (variant_name, accent) in enumerate(VARIANTS):
            buttons.addWidget(QLabel(variant_name), row + 1, 0)
            for column, state in enumerate(STATES):
                buttons.addWidget(_make_button(state, accent), row + 1, column + 1)

        left_aligned = QPushButton("align=\"left\"")
        set_style_property(left_aligned, "align", "left")
        buttons.addWidget(QLabel("Left"), len(VARIANTS) + 1, 0)
        buttons.addWidget(left_aligned, len(VARIANTS) + 1, 1, 1, 3)
        layout.addLayout(buttons)

        #
        # Labels
        header = QLabel("Labels")
        set_style_property(header, "role", "header")
        layout.addWidget(header)

        labels = QGridLayout()
        for column, (role, text) in enumerate([
            (None, "Plain label"),
            ("title", "Title"),
            ("header", "Header"),
            ("value", "120.0"),
            ("icon", "▶"),
            ("warning", "Warning"),
        ]):
            caption = QLabel(f'role="{role}"' if role else "(no role)")
            set_style_property(caption, "role", "header")
            label = QLabel(text)
            if role:
                set_style_property(label, "role", role)
            labels.addWidget(caption, 0, column)
            labels.addWidget(label, 1, column)
        layout.addLayout(labels)

        #
        # List, popup, slider
        header = QLabel("List / Popup / Slider")
        set_style_property(header, "role", "header")
        layout.addWidget(header)

        bottom = QHBoxLayout()

        list_widget = QListWidget()
        set_style_property(list_widget, "separators", "1")
        list_widget.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        list_widget.addItems([f"Item {i + 1}" for i in range(20)])
        list_widget.setCurrentRow(1)
        list_widget.setFixedHeight(220)
        bottom.addWidget(list_widget, 2)

        popup = QFrame()
        set_style_property(popup, "role", "popup")
        popup_layout = QVBoxLayout(popup)
        popup_title = QLabel("Popup")
        set_style_property(popup_title, "role", "title")
        popup_layout.addWidget(popup_title)
        popup_layout.addWidget(QLabel('QFrame role="popup"'))
        popup_ok = QPushButton("OK")
        set_style_property(popup_ok, "accent", "1")
        popup_layout.addWidget(popup_ok)
        bottom.addWidget(popup, 1)

        sliders = QVBoxLayout()
        slider = QSlider(Qt.Horizontal)
        slider.setValue(60)
        sliders.addWidget(slider)
        disabled_slider = QSlider(Qt.Horizontal)
        disabled_slider.setValue(30)
        disabled_slider.setEnabled(False)
        sliders.addWidget(disabled_slider)
        sliders.addStretch()
        bottom.addLayout(sliders, 1)

        layout.addLayout(bottom)
        layout.addStretch()
