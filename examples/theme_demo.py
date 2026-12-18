"""
Theme demo: every generic role / state, plus a custom painted widget themed through an app layer

    python examples/theme_demo.py [--theme dark-touch.qss] [--screenshot out.png]
"""
import argparse
import sys

from PySide6.QtCore import Property, Qt, QTimer
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel

from pyside6helpers import css
from pyside6helpers.css.editor.preview.ui.roles_widget import RolesWidget


class LevelMeter(QWidget):
    """Custom painted widget: colours are Qt properties, set by the theme with qproperty-"""

    def __init__(self, level: float, parent=None):
        super().__init__(parent)
        self._level = level
        self._fill = QColor("#808080")  # fallback, when no theme sets it
        self._track = QColor("#303030")
        self.setMinimumSize(32, 120)

    def _get_fill(self): return self._fill
    def _set_fill(self, color): self._fill = QColor(color); self.update()
    fillColor = Property(QColor, _get_fill, _set_fill)

    def _get_track(self): return self._track
    def _set_track(self, color): self._track = QColor(color); self.update()
    trackColor = Property(QColor, _get_track, _set_track)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), self._track)
        height = int(self.height() * self._level)
        painter.fillRect(0, self.height() - height, self.width(), height, self._fill)


# App layer: only qproperty- rules, reusing the theme tokens
APP_LAYER = """
LevelMeter { qproperty-trackColor: {{ background_layered }}; qproperty-fillColor: {{ live }}; }
LevelMeter[state="warning"] { qproperty-fillColor: {{ warning }}; }
LevelMeter[state="danger"] { qproperty-fillColor: {{ danger }}; }
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--theme", default="dark-touch.qss")
    parser.add_argument("--no-app-layer", action="store_true")
    parser.add_argument("--screenshot", default="")
    args = parser.parse_args()

    app = QApplication(sys.argv)

    window = QWidget()
    window.setWindowTitle("Theme demo")
    layout = QHBoxLayout(window)
    layout.addWidget(RolesWidget(), 1)

    meters = QVBoxLayout()
    meters_header = QLabel("qproperty-")
    css.set_style_property(meters_header, "role", "header")
    meters.addWidget(meters_header)
    meters_row = QHBoxLayout()
    for level, state in [(0.5, None), (0.8, "warning"), (0.95, "danger")]:
        meter = LevelMeter(level)
        if state:
            css.set_style_property(meter, "state", state)
        meters_row.addWidget(meter)
    meters.addLayout(meters_row)
    meters.addStretch()
    layout.addLayout(meters)

    if args.no_app_layer:
        css.load_theme(app, args.theme)
    else:
        css.load_theme(app, args.theme, APP_LAYER)

    window.resize(1200, 700)
    window.show()

    if args.screenshot:
        def grab():
            window.grab().save(args.screenshot)
            app.quit()
        QTimer.singleShot(300, grab)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
