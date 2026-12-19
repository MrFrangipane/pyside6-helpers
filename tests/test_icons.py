import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QIcon, QImage, Qt
from PySide6.QtWidgets import QApplication

from pyside6helpers import icons


SVG_ICONS = ["plug", "metronome"]


@pytest.fixture(scope="session", autouse=True)
def app():
    return QApplication.instance() or QApplication([])


def _alphas(image: QImage) -> set[int]:
    image = image.convertToFormat(QImage.Format_ARGB32)
    return {image.pixelColor(x, y).alpha() for y in range(image.height()) for x in range(image.width())}


def _colors(image: QImage) -> set[tuple[int, int, int]]:
    image = image.convertToFormat(QImage.Format_ARGB32)
    return {
        image.pixelColor(x, y).getRgb()[:3]
        for y in range(image.height()) for x in range(image.width())
        if image.pixelColor(x, y).alpha() > 0
    }


@pytest.mark.parametrize("name", icons.names())
def test_every_accessor_returns_a_non_null_icon(name):
    icon = getattr(icons, name)()
    assert isinstance(icon, QIcon)
    assert not icon.isNull()
    assert not icon.pixmap(24, 24).isNull()


def test_accessors_are_cached():
    assert icons.plug() is icons.plug()
    assert icons.stop() is icons.stop()
    assert icons.stop(Qt.white) is icons.stop()
    assert icons.stop(color=QColor("white")) is icons.stop()
    assert icons.stop(Qt.red) is not icons.stop()
    assert icons.icon("plug", QColor("#ff8800")) is icons.icon("plug", "#ff8800")


def test_icon_by_name_accepts_dashes_and_underscores():
    assert not icons.icon("play-button").isNull()
    assert not icons.icon("play_button").isNull()
    with pytest.raises(ValueError):
        icons.icon("does-not-exist")


@pytest.mark.parametrize("name", ["play_button", "stop", "warning", *SVG_ICONS])
def test_tint_keeps_partial_alpha_on_edges(name):
    # 128 px is the PNG native size: no downscaling that could smooth a 1-bit mask back
    image = getattr(icons, name)(Qt.white).pixmap(128, 128).toImage()
    alphas = _alphas(image)
    assert 0 in alphas and 255 in alphas
    partial = [alpha for alpha in alphas if 0 < alpha < 255]
    assert len(partial) >= 16, "edges lost their antialiasing (1-bit mask?)"


@pytest.mark.parametrize("name", ["stop", *SVG_ICONS])
def test_tint_uses_the_requested_color(name):
    image = getattr(icons, name)(QColor("#ff8800")).pixmap(64, 64).toImage().convertToFormat(QImage.Format_ARGB32)
    pixels = [image.pixelColor(x, y) for y in range(image.height()) for x in range(image.width())]
    opaque = {p.getRgb()[:3] for p in pixels if p.alpha() == 255}
    assert opaque == {(255, 136, 0)}
    # edge pixels are stored premultiplied, so their colour is only approximately exact
    for p in pixels:
        if 32 <= p.alpha() < 255:  # below that, premultiplied precision is meaningless
            assert p.red() == 255 and abs(p.green() - 136) <= 24 and p.blue() <= 24


@pytest.mark.parametrize("name", SVG_ICONS)
@pytest.mark.parametrize("size", [16, 20, 128, 512])
def test_svg_icons_render_at_small_and_large_sizes(name, size):
    pixmap = getattr(icons, name)().pixmap(size, size)
    assert pixmap.size() == QSize(size, size)
    alphas = _alphas(pixmap.toImage())
    assert 255 in alphas or size <= 20  # fully opaque strokes once big enough
    assert any(alpha > 0 for alpha in alphas)


@pytest.mark.parametrize("name", SVG_ICONS)
def test_svg_icons_render_high_dpi(name):
    pixmap = getattr(icons, name)().pixmap(QSize(20, 20), 2.0)
    assert pixmap.devicePixelRatio() == 2.0
    assert pixmap.size() == QSize(40, 40)


@pytest.mark.parametrize("name", ["plug", "metronome", "stop"])
def test_pixmap_helper(name):
    pixmap = icons.pixmap(name, 20, Qt.white)
    assert pixmap.size() == QSize(20, 20)
    assert _colors(pixmap.toImage()) == {(255, 255, 255)}

    high_dpi = icons.pixmap(name, 20, Qt.white, device_pixel_ratio=2.0)
    assert high_dpi.size() == QSize(40, 40)
    assert high_dpi.devicePixelRatio() == 2.0


@pytest.mark.parametrize("name", SVG_ICONS)
def test_svg_disabled_mode_is_generated_like_png(name):
    # With a QApplication, disabled pixmaps come from the style (greyed), like PNG icons
    pixmap = getattr(icons, name)(Qt.red).pixmap(QSize(32, 32), QIcon.Disabled)
    reference = icons.stop(Qt.red).pixmap(QSize(32, 32), QIcon.Disabled)
    assert not pixmap.isNull()
    assert (255, 0, 0) not in _colors(pixmap.toImage())
    assert {r == g == b for r, g, b in _colors(pixmap.toImage())} == {r == g == b for r, g, b in _colors(reference.toImage())}
