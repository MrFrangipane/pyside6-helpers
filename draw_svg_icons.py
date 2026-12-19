"""Draw the original SVG icons of pyside6helpers (plug, metronome)

Shapes are authored as centre lines on a 128 x 128 grid, with the visual weight of the
Freepik PNG set (8 units stroke, round caps and joins, content inside 12..116), then
converted to filled outlines so each SVG is a single path that works as a mask
(one fill colour, no stroke, transparent background).

Run from the repository root, then run generate_icons_module_and_doc.py
"""
import math
import os.path

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainterPath, QPainterPathStroker, QTransform


_GRID = 128
_WEIGHT = 8
_OUTPUT_FOLDER = os.path.join("pyside6helpers", "resources", "icons")


def _stroke(path: QPainterPath) -> QPainterPath:
    stroker = QPainterPathStroker()
    stroker.setWidth(_WEIGHT)
    stroker.setCapStyle(Qt.RoundCap)
    stroker.setJoinStyle(Qt.RoundJoin)
    return stroker.createStroke(path)


def _line(*points) -> QPainterPath:
    path = QPainterPath(QPointF(*points[0]))
    for point in points[1:]:
        path.lineTo(QPointF(*point))
    return path


def _union(*paths: QPainterPath) -> QPainterPath:
    result = QPainterPath()
    result.setFillRule(Qt.WindingFill)
    for path in paths:
        result = result.united(path)
    return result.simplified()


def _to_svg_data(path: QPainterPath) -> str:
    def fmt(value):
        return f"{value:.2f}".rstrip("0").rstrip(".")

    commands = []
    index = 0
    while index < path.elementCount():
        element = path.elementAt(index)
        if element.isMoveTo():
            if commands:
                commands.append("Z")
            commands.append(f"M{fmt(element.x)} {fmt(element.y)}")
            index += 1
        elif element.isLineTo():
            commands.append(f"L{fmt(element.x)} {fmt(element.y)}")
            index += 1
        else:  # CurveTo followed by two CurveToData
            c2 = path.elementAt(index + 1)
            end = path.elementAt(index + 2)
            commands.append(
                f"C{fmt(element.x)} {fmt(element.y)} {fmt(c2.x)} {fmt(c2.y)} {fmt(end.x)} {fmt(end.y)}"
            )
            index += 3
    commands.append("Z")
    return "".join(commands)


def _write(name: str, path: QPainterPath, description: str):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_GRID} {_GRID}" width="{_GRID}" height="{_GRID}">\n'
        f'  <title>{name}</title>\n'
        f'  <desc>{description} Original drawing for pyside6-helpers.</desc>\n'
        f'  <path fill="#000000" fill-rule="nonzero" d="{_to_svg_data(path)}"/>\n'
        f'</svg>\n'
    )
    filepath = os.path.join(_OUTPUT_FOLDER, f"{name}.svg")
    with open(filepath, "w", encoding="utf-8") as svg_file:
        svg_file.write(svg)
    print(f"wrote {os.path.abspath(filepath)}")


def _rotated_rect(center, width, height, angle_degrees, radius) -> QPainterPath:
    rect = QPainterPath()
    rect.addRoundedRect(-width / 2, -height / 2, width, height, radius, radius)
    transform = QTransform()
    transform.translate(*center)
    transform.rotate(angle_degrees)
    return transform.map(rect)


def draw_plug() -> QPainterPath:
    """Electrical plug, prongs up, cable down"""
    prongs = QPainterPath()
    prongs.addRoundedRect(40, 12, 10, 34, 5, 5)
    prongs.addRoundedRect(78, 12, 10, 34, 5, 5)

    body = QPainterPath(QPointF(28, 46))
    body.lineTo(100, 46)
    body.lineTo(100, 62)
    body.cubicTo(100, 82, 84, 94, 64, 94)
    body.cubicTo(44, 94, 28, 82, 28, 62)
    body.closeSubpath()

    cable = _line((64, 94), (64, 112))

    return _union(prongs, _stroke(body), _stroke(cable))


def draw_metronome() -> QPainterPath:
    """Classic pyramid metronome with its pendulum leaning right"""
    body = _line((50, 16), (78, 16), (106, 112), (22, 112))
    body.closeSubpath()

    # Front panel line (left and right edges of the body at y=88 are x=29 and x=99)
    panel = _line((29, 88), (99, 88))

    # Pendulum from the pivot, leaning right, sticking out of the body
    pivot = (64, 88)
    tip = (100, 22)
    pendulum = _line(pivot, tip)

    # Sliding weight on the pendulum, low enough to stay clear of the body edge
    t = 0.36
    weight_center = (pivot[0] + (tip[0] - pivot[0]) * t, pivot[1] + (tip[1] - pivot[1]) * t)
    angle = math.degrees(math.atan2(tip[1] - pivot[1], tip[0] - pivot[0]))
    weight = _rotated_rect(weight_center, 13, 24, angle, 4)

    return _union(_stroke(body), _stroke(panel), _stroke(pendulum), weight)


if __name__ == "__main__":
    _write("plug", draw_plug(), "Electrical plug: audio patch / connection.")
    _write("metronome", draw_metronome(), "Pyramid metronome: tempo.")
