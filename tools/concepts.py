#!/usr/bin/env python3
"""Logo concepts that combine Y, E and a package, next to the current proposal (v1).

Writes build/concepts/board.svg + board.png. Concept artwork here is drawn for comparison only (painter's
order, overlapping shapes); the chosen concept is rebuilt as clean single-layer paths by build_master.py.
Run in the tools container: python3 tools/concepts.py
"""
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preview as P  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "concepts"

LIGHT = dict(bg="#FFFFFF", P="#0F3460", P2="#1B4F8A", P3="#0B2748", A="#FF7A00", A2="#E06A00", K="#FFFFFF", L="#FFFFFF",
             ink="#6B7280", head="#0F3460", dark=False)
DARK = dict(bg="#0F3460", P="#FFFFFF", P2="#C9D6E8", P3="#9FB4D1", A="#FF7A00", A2="#E06A00", K="#0F3460", L="#0F3460",
            ink="#C9D6E8", head="#FFFFFF", dark=True)

_ids = [0]


def uid():
    _ids[0] += 1
    return f"c{_ids[0]}"


def path(pts, fill):
    return f'<path fill="{fill}" d="M{" L".join(f"{x:.2f} {y:.2f}" for x, y in pts)}Z"/>'


def rect(x, y, w, h, fill, rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'


def hexagon(c, r):
    return [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in (-90, -30, 30, 90, 150, 210)]


# Letter shapes in a unit square (0..1), so they can be placed flat or skewed onto a cube face.
_Y = [(6, 18), (36, 18), (56, 63.6), (76, 18), (106, 18), (70, 100), (70, 182), (42, 182), (42, 100)]
Y_UNIT = [((x - 6) / 100, (y - 18) / 164) for x, y in _Y]
E_UNIT = [
    [(0, 0), (0.28, 0), (0.28, 1), (0, 1)],
    [(0, 0), (1, 0), (1, 0.22), (0, 0.22)],
    [(0, 0.39), (0.86, 0.39), (0.86, 0.61), (0, 0.61)],
    [(0, 0.78), (1, 0.78), (1, 1), (0, 1)],
]


def place(pts, x, y, w, h):
    return [(x + u * w, y + v * h) for u, v in pts]


def sub(pts, u0, u1, v0, v1):
    return [(u0 + u * (u1 - u0), v0 + v * (v1 - v0)) for u, v in pts]


def skew(pts, o, a, b):
    """Unit (u, v) onto the parallelogram o + u*(a-o) + v*(b-o)."""
    U, V = (a[0] - o[0], a[1] - o[1]), (b[0] - o[0], b[1] - o[1])
    return [(o[0] + u * U[0] + v * V[0], o[1] + u * U[1] + v * V[1]) for u, v in pts]


# ---------------------------------------------------------------- concepts
def concept_a(c):
    """Current proposal (v1), from the master files."""
    name = "icon-reversed.svg" if c["dark"] else "icon-colour.svg"
    paths, _ = P.parts(name)
    return "".join(f'<path fill="{f}" d="{d}"/>' for f, d in paths), P.icon_box(name)


def concept_b1(c):
    """Taped parcel: packing tape along the cube's three front edges forms the Y; an E label on the right face."""
    c0, r = (100, 100), 90
    T, UR, LR, B, LL, UL = hexagon(c0, r)
    clip = uid()
    body = path([T, UR, c0, UL], c["P2"]) + path([UL, c0, B, LL], c["P"]) + path([c0, UR, LR, B], c["P3"])
    body += f'<clipPath id="{clip}">{path(hexagon(c0, r), "#000")}</clipPath>'
    body += (f'<path clip-path="url(#{clip})" fill="none" stroke="{c["A"]}" stroke-width="15" '
             f'd="M{c0[0]} {c0[1]}L{UL[0]:.2f} {UL[1]:.2f}M{c0[0]} {c0[1]}L{UR[0]:.2f} {UR[1]:.2f}M{c0[0]} {c0[1]}L{B[0]:.2f} {B[1]:.2f}"/>')
    for r_ in E_UNIT:
        body += path(skew(sub(r_, 0.3, 0.78, 0.24, 0.76), c0, UR, B), c["L"])
    return body, (100 - r * math.cos(math.radians(30)), 10, 2 * r * math.cos(math.radians(30)), 180)


def concept_b2(c):
    """Parcel E: a solid Y beside an E whose three arms are stacked parcels."""
    body = path(place(Y_UNIT, 0, 18, 100, 164), c["P"])
    body += rect(118, 18, 18, 164, c["A2"])
    for y in (18, 79, 140):
        body += rect(134, y, 64, 42, c["A"], 4) + rect(162, y, 8, 42, c["K"])
    return body, (0, 18, 198, 164)


def concept_b3(c):
    """YE parcel: a box seen from the front (lid with tape), Y and E on its side."""
    body = rect(0, 10, 200, 180, c["P2"], 24)
    body += f'<path fill="{c["P"]}" d="M0 58H200V166Q200 190 176 190H24Q0 190 0 166Z"/>'
    body += rect(90, 10, 20, 48, c["A"])
    body += path(place(Y_UNIT, 24, 76, 72, 96), c["L"])
    for r_ in E_UNIT:
        body += path(place(r_, 114, 76, 62, 96), c["A"])
    return body, (0, 10, 200, 180)


def concept_b4(c):
    """Cube + express E: the v1 cube (Y in the gaps) with an E whose arms are dispatch arrows."""
    c0, r = (86, 100), 84
    hx = hexagon(c0, r)
    T, UR, LR, B, LL, UL = hx
    body = path(hx, c["P"])
    body += (f'<path fill="none" stroke="{c["K"]}" stroke-width="9" '
             f'd="M{c0[0]} {c0[1]}L{UL[0]:.2f} {UL[1]:.2f}M{c0[0]} {c0[1]}L{UR[0]:.2f} {UR[1]:.2f}M{c0[0]} {c0[1]}L{B[0]:.2f} {B[1]:.2f}"/>')
    body += rect(172, 48, 15, 104, c["A2"])
    for ym in (55, 100, 145):
        body += rect(187, ym - 7, 30, 14, c["A"]) + path([(214, ym - 17), (240, ym), (214, ym + 17)], c["A"])
    return body, (c0[0] - r * math.cos(math.radians(30)), 16, 240 - (c0[0] - r * math.cos(math.radians(30))), 168)


def concept_b5(c):
    """Lettered box: Y printed on the left face, E on the right face, tape across the lid."""
    c0, r = (100, 100), 90
    T, UR, LR, B, LL, UL = hexagon(c0, r)
    body = path([T, UR, c0, UL], c["P2"]) + path([UL, c0, B, LL], c["P"]) + path([c0, UR, LR, B], c["P3"])
    body += path(skew([(0.4, 0), (0.6, 0), (0.6, 1), (0.4, 1)], T, UR, UL), c["A"])
    body += path(skew(sub(Y_UNIT, 0.2, 0.8, 0.2, 0.8), UL, c0, LL), c["L"])
    for r_ in E_UNIT:
        body += path(skew(sub(r_, 0.26, 0.76, 0.2, 0.8), c0, UR, B), c["A"] if not c["dark"] else c["L"])
    return body, (100 - r * math.cos(math.radians(30)), 10, 2 * r * math.cos(math.radians(30)), 180)


CONCEPTS = [
    ("A", "Current proposal (v1)", "Cube with the Y in the gaps between faces, orange arrow. Approved as fine.", concept_a),
    ("B1", "Taped parcel", "Orange packing tape on the box's front edges forms the Y; an E label on the side.", concept_b1),
    ("B2", "Parcel E", "Solid Y beside an E whose three arms are stacked parcels. Clearest at small sizes.", concept_b2),
    ("B3", "YE parcel", "A box from the front: taped lid on top, Y and E on its side, like an app icon.", concept_b3),
    ("B4", "Cube + express E", "The v1 cube, with an E whose three arms are dispatch arrows.", concept_b4),
    ("B5", "Lettered box", "Isometric box: Y printed on the left face, E on the right, tape across the lid.", concept_b5),
]


# ---------------------------------------------------------------- second round
def _y_lines(c0, r, stroke, width):
    T, UR, LR, B, LL, UL = hexagon(c0, r)
    return (f'<path fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" '
            f'd="M{c0[0]} {c0[1]}L{UL[0]:.2f} {UL[1]:.2f}M{c0[0]} {c0[1]}L{UR[0]:.2f} {UR[1]:.2f}M{c0[0]} {c0[1]}L{B[0]:.2f} {B[1]:.2f}"/>')


def concept_c1(c):
    """YE ligature: the Y's right arm runs into the E's spine; the E's middle arm is a parcel."""
    body = path(place(Y_UNIT, 0, 18, 100, 164), c["P"])
    body += rect(94, 18, 20, 164, c["A2"])
    body += rect(94, 18, 66, 34, c["A"]) + rect(94, 148, 66, 34, c["A"])
    body += rect(120, 80, 40, 40, c["A"], 4) + rect(136, 80, 8, 40, c["K"])
    return body, (0, 18, 160, 164)


def concept_c2(c):
    """Merge: two inbound lanes meet at a parcel and leave as one shipment - the Y is the flow."""
    body = (f'<path fill="none" stroke="{c["P"]}" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" '
            f'd="M18 22L100 104M182 22L100 104M100 104V160"/>')
    body += path([(72, 160), (128, 160), (100, 196)], c["A"])
    body += path(hexagon((100, 104), 32), c["A"]) + _y_lines((100, 104), 32, c["bg"], 4)
    return body, (5, 9, 190, 187)


def concept_c3(c):
    """Location pin holding the cube: the network (pin) and the stock (cube with its Y)."""
    body = f'<path fill="{c["P"]}" d="M100 196L43.6 124.7A72 72 0 1 1 156.4 124.7Z"/>'
    body += path(hexagon((100, 80), 42), c["bg"]) + _y_lines((100, 80), 42, c["P"], 6)
    T, UR, LR, B, LL, UL = hexagon((100, 80), 42)
    body += path(skew([(0.38, 0), (0.62, 0), (0.62, 1), (0.38, 1)], T, UR, UL), c["A"])
    return body, (28, 8, 144, 188)


def concept_c4(c):
    """Cube badge: the cube's silhouette as a solid hexagon, with a YE monogram inside."""
    body = path(hexagon((100, 100), 90), c["P"])
    body += path(place(Y_UNIT, 36, 58, 56, 84), c["bg"])
    for r_ in E_UNIT:
        body += path(place(r_, 104, 58, 52, 84), c["A"])
    return body, (22.06, 10, 155.88, 180)


def concept_c5(c):
    """Box from above: tape across the lid makes a Y, a shipping label carries the E."""
    clip = uid()
    body = rect(10, 10, 180, 180, c["P"], 22)
    body += f'<clipPath id="{clip}">{rect(10, 10, 180, 180, "#000", 22)}</clipPath>'
    body += (f'<path clip-path="url(#{clip})" fill="none" stroke="{c["A"]}" stroke-width="20" '
             f'd="M100 100L0 0M100 100L200 0M100 100V200"/>')
    body += rect(116, 118, 62, 56, c["bg"], 5)
    for r_ in E_UNIT:
        body += path(place(r_, 132, 128, 30, 36), c["P"])
    return body, (10, 10, 180, 180)


def concept_c6(c):
    """Hub and routes: three delivery routes leave a central parcel in a Y (ties to the India network map)."""
    body = (f'<path fill="none" stroke="{c["P"]}" stroke-width="14" stroke-linecap="round" stroke-dasharray="20 16" '
            f'd="M100 100L25 30M100 100L175 30M100 100L100 185"/>')
    for x, y in ((25, 30), (175, 30), (100, 185)):
        body += f'<circle cx="{x}" cy="{y}" r="18" fill="{c["A"]}"/><circle cx="{x}" cy="{y}" r="7" fill="{c["bg"]}"/>'
    body += rect(74, 74, 52, 52, c["A"], 6) + rect(96, 74, 8, 52, c["bg"])
    return body, (7, 12, 186, 191)


CONCEPTS_2 = [
    ("C1", "YE ligature", "The Y's right arm runs into the E's spine; the E's middle arm is a parcel.", concept_c1),
    ("C2", "Merge", "Two inbound lanes meet at a parcel and leave as one shipment: the Y is the flow.", concept_c2),
    ("C3", "Pin + cube", "A location pin holding the cube (with its Y gaps): network and stock in one mark.", concept_c3),
    ("C4", "Cube badge", "The cube silhouette as a solid hexagon with a YE monogram inside.", concept_c4),
    ("C5", "Box from above", "Tape across the lid makes a Y; a shipping label carries the E.", concept_c5),
    ("C6", "Hub and routes", "Three delivery routes leave a central parcel in a Y, like the India network map.", concept_c6),
]
SETS = {"1": (CONCEPTS, "board.png", "Y + E + package, round 1"), "2": (CONCEPTS_2, "board-2.png", "Y + E + package, round 2")}


# ---------------------------------------------------------------- third round: principles from well-known marks
def _box(cx, cy, s, angle, fill, tape, rx=8):
    """A parcel: rounded square with a tape stripe, rotated about its centre."""
    h = s / 2
    return (f'<g transform="rotate({angle} {cx} {cy})">{rect(cx - h, cy - h, s, s, fill, rx)}'
            f'{rect(cx - s * 0.08, cy - h, s * 0.16, s, tape)}</g>')


def concept_d1(c):
    """Cradle (hidden-meaning principle, like FedEx's arrow): the Y holds a parcel in its arms."""
    body = path(place(Y_UNIT, 0, 30, 200, 170), c["P"])
    hx = hexagon((100, 40), 36)
    body += f'<path fill="{c["A"]}" stroke="{c["bg"]}" stroke-width="10" stroke-linejoin="round" d="M{" L".join(f"{x:.2f} {y:.2f}" for x, y in hx)}Z"/>'
    body += _y_lines((100, 40), 36, c["bg"], 5)
    return body, (0, 0, 200, 200)


def concept_d2(c):
    """Box in motion (one action shape on a tile, like a play button): a parcel that is also a forward arrow."""
    body = rect(0, 20, 220, 160, c["P"], 44)
    body += rect(52, 72, 78, 56, c["A"], 6) + rect(85, 72, 12, 56, c["P"])
    body += path([(130, 56), (176, 100), (130, 144)], c["A"])
    for y, w in ((80, 22), (96, 30), (112, 22)):
        body += rect(48 - w - 6, y, w, 8, c["P2"] if not c["dark"] else c["P3"], 4)
    return body, (0, 20, 220, 160)


def concept_d3(c):
    """Monogram in a circle (one letter in a shape, like Facebook's f): a y whose tail delivers."""
    body = f'<circle cx="100" cy="100" r="100" fill="{c["P"]}"/>'
    body += (f'<text x="96" y="124" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="170" '
             f'fill="{c["K"] if not c["dark"] else "#0F3460"}">y</text>')
    body += (f'<path fill="none" stroke="{c["A"]}" stroke-width="13" stroke-linecap="round" '
             f'd="M44 166Q104 196 150 150"/>')
    body += path([(134, 142), (164, 134), (158, 166)], c["A"])
    return body, (0, 0, 200, 200)


def concept_d4(c):
    """Open box (one symbol that tells the story): the lid flaps open into the arms of a Y."""
    body = path([(62, 92), (94, 92), (48, 22), (16, 38)], c["A"])
    body += path([(106, 92), (138, 92), (184, 38), (152, 22)], c["A2"])
    body += rect(60, 90, 80, 104, c["P"], 6)
    body += rect(60, 90, 80, 14, c["P3"] if not c["dark"] else c["P2"])
    body += rect(80, 128, 40, 30, c["K"] if not c["dark"] else "#0F3460", 4)
    return body, (16, 22, 168, 172)


def concept_d5(c):
    """Ex arrow (a wordmark with a built-in arrow, like FedEx / Amazon): the x's second stroke ships out."""
    body = (f'<text x="0" y="178" font-family="Montserrat" font-weight="700" font-size="200" fill="{c["P"]}">E</text>')
    body += f'<path stroke="{c["P"]}" stroke-width="30" stroke-linecap="butt" d="M146 60L232 178"/>'
    body += f'<path stroke="{c["A"]}" stroke-width="30" stroke-linecap="butt" d="M146 178L222 72"/>'
    body += path([(198, 52), (246, 34), (240, 86)], c["A"])
    return body, (0, 30, 250, 150)


def concept_d6(c):
    """Stacked Y (a simple, friendly shape built from the product): four parcels stacked into a Y."""
    body = _box(54, 52, 60, -22, c["P"], c["K"] if not c["dark"] else "#0F3460")
    body += _box(146, 52, 60, 22, c["P"], c["K"] if not c["dark"] else "#0F3460")
    body += _box(100, 118, 60, 0, c["P"], c["K"] if not c["dark"] else "#0F3460")
    body += _box(100, 182, 60, 0, c["A"], c["K"] if not c["dark"] else "#0F3460")
    return body, (14, 10, 172, 202)


CONCEPTS_3 = [
    ("D1", "Cradle", "Hidden meaning (FedEx principle): the Y holds a parcel between its arms. YaanEx takes care of your stock.", concept_d1),
    ("D2", "Box in motion", "One action shape on a tile (YouTube principle): a parcel that is also a forward arrow.", concept_d2),
    ("D3", "y monogram", "One letter in a circle (Facebook principle): a y whose tail delivers, ending in an arrow.", concept_d3),
    ("D4", "Open box", "One symbol telling the story (Airbnb principle): the open lid flaps form the arms of a Y.", concept_d4),
    ("D5", "Ex arrow", "Arrow built into the letters (FedEx / Amazon principle): the x's second stroke ships out.", concept_d5),
    ("D6", "Stacked Y", "Built from the product: four parcels stacked into a Y; the last one, in orange, is on its way.", concept_d6),
]
SETS["3"] = (CONCEPTS_3, "board-3.png", "round 3, principles from well-known marks")


# ---------------------------------------------------------------- fourth round: out of the box
def concept_e1(c):
    """Orbit: 'Yaan' means a vehicle or craft (as in Chandrayaan); a parcel cube with an orange orbit around it."""
    T, UR, LR, B, LL, UL = hx = hexagon((100, 100), 62)
    ring = 'transform="rotate(-18 100 100)" fill="none" stroke="{}" stroke-width="10" stroke-linecap="round"'
    body = f'<path {ring.format(c["A2"])} d="M2 100A98 34 0 0 1 198 100"/>'
    body += path(hx, c["P"]) + _y_lines((100, 100), 62, c["bg"], 7)
    body += f'<path {ring.format(c["A"])} d="M198 100A98 34 0 0 1 2 100"/>'
    body += f'<circle cx="168" cy="140" r="11" fill="{c["A"]}" stroke="{c["bg"]}" stroke-width="5"/>'
    return body, (-6, 24, 212, 152)


def concept_e2(c):
    """Shard Y: the brand's diagonal navy and orange shards assembled into a Y."""
    s = f'stroke="{c["bg"]}" stroke-width="8" stroke-linejoin="round"'
    body = f'<path fill="{c["P"]}" {s} d="M8 14H58L120 112H70Z"/>'
    body += f'<path fill="{c["A"]}" {s} d="M192 14H142L80 112H130Z"/>'
    body += f'<path fill="{c["P"]}" {s} d="M76 108H124L118 192H70Z"/>'
    return body, (4, 10, 192, 186)


def concept_e3(c):
    """Dot-grid Y: the dotted India network map, with the Y picked out in dots and one orange parcel."""
    body = ""
    for j in range(9):
        for i in range(9):
            inside = (j <= 4 and (abs(i - j) <= 1 or abs(i - (8 - j)) <= 1)) or (j >= 4 and abs(i - 4) <= 1)
            x, y = 12 + i * 22, 12 + j * 22
            if (i, j) == (4, 8):
                body += f'<circle cx="{x}" cy="{y}" r="10" fill="{c["A"]}"/>'
            elif inside:
                body += f'<circle cx="{x}" cy="{y}" r="8" fill="{c["P"]}"/>'
            else:
                body += f'<circle cx="{x}" cy="{y}" r="4" fill="{c["P"]}" fill-opacity=".2"/>'
    return body, (0, 0, 200, 200)


def concept_e4(c):
    """Scan: barcode bars cut into a Y, with an orange scanner line crossing it (every item tracked)."""
    clip = uid()
    body = f'<clipPath id="{clip}">{path(place(Y_UNIT, 10, 10, 180, 186), "#000")}</clipPath><g clip-path="url(#{clip})">'
    x = 10
    for i, w in enumerate((7, 3, 11, 4, 6, 3, 9, 4, 12, 3, 6, 4, 9, 3, 7, 11, 4, 6, 3, 8)):
        body += rect(x, 0, w, 200, c["P"])
        x += w + (3 if i % 3 else 5)
    body += "</g>"
    body += rect(0, 104, 200, 8, c["A"], 4)
    return body, (0, 10, 200, 186)


def concept_e5(c):
    """Fork in the road: a road that splits into a Y, with a parcel on its way (from here to wherever)."""
    body = path([(40, 200), (160, 200), (128, 112), (196, 22), (154, 22), (100, 90), (46, 22), (4, 22), (72, 112)], c["P"])
    body += (f'<path fill="none" stroke="{c["bg"]}" stroke-width="5" stroke-dasharray="12 10" '
             f'd="M100 196V104L172 26M100 104L28 26"/>')
    body += rect(84, 140, 32, 28, c["A"], 3) + rect(97, 140, 6, 28, c["P"])
    return body, (4, 22, 192, 178)


def concept_e6(c):
    """Out of the box: the box as a flat dieline (unfolded carton), fold lines dashed, the lid flap in orange."""
    s = 46
    cells = [(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2), (1, 3)]
    body = "".join(rect(i * s, j * s, s, s, c["A"] if (i, j) == (1, 0) else c["P"]) for i, j in cells)
    folds = f"M{s} {s}H{4 * s}M{s} {2 * s}H{2 * s}M{s} {3 * s}H{2 * s}M{s} {s}V{2 * s}M{2 * s} {s}V{2 * s}M{3 * s} {s}V{2 * s}"
    body += f'<path fill="none" stroke="{c["bg"]}" stroke-width="3" stroke-dasharray="6 5" d="{folds}"/>'
    body += path(place(Y_UNIT, s + 11, s + 9, s - 22, s - 18), c["bg"])
    return body, (0, 0, 4 * s, 4 * s)


CONCEPTS_4 = [
    ("E1", "Orbit", "'Yaan' means a craft or vehicle (as in Chandrayaan): the parcel cube with an orange orbit around it.", concept_e1),
    ("E2", "Shard Y", "The brand's own diagonal navy and orange shards, assembled into a Y.", concept_e2),
    ("E3", "Dot-grid Y", "The dotted India network map, with a Y picked out in dots and one orange parcel.", concept_e3),
    ("E4", "Scan", "Barcode bars cut into a Y, an orange scanner line across it: every item tracked.", concept_e4),
    ("E5", "Fork in the road", "A road splitting into a Y, a parcel on its way: from here to wherever you're headed.", concept_e5),
    ("E6", "Out of the box", "The carton unfolded flat (a dieline): fold lines dashed, lid flap orange, Y on the top.", concept_e6),
]
SETS["4"] = (CONCEPTS_4, "board-4.png", "round 4, out of the box")


# ---------------------------------------------------------------- fifth round: creative takes on the v1 cube
def _inset(pts, d):
    """Convex polygon moved inward by d on every edge."""
    n = len(pts)
    cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        if nx * (cx - (x1 + x2) / 2) + ny * (cy - (y1 + y2) / 2) < 0:
            nx, ny = -nx, -ny
        lines.append(((x1 + nx * d, y1 + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p, r), (q, s) = lines[i - 1], lines[i]
        cr = r[0] * s[1] - r[1] * s[0]
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / cr
        out.append((p[0] + t * r[0], p[1] + t * r[1]))
    return out


def _face(pts, fill, c):
    """A cube face with the v1 look: gaps between faces, softly rounded corners; outline when reversed."""
    if c["dark"] and fill == c["P"]:
        return f'<path fill="none" stroke="{c["P"]}" stroke-width="7" stroke-linejoin="round" d="M{" L".join(f"{x:.2f} {y:.2f}" for x, y in _inset(pts, 4))}Z"/>'
    q = _inset(pts, 8)
    return (f'<path fill="{fill}" stroke="{fill}" stroke-width="6" stroke-linejoin="round" '
            f'd="M{" L".join(f"{x:.2f} {y:.2f}" for x, y in q)}Z"/>')


def _faces(c0=(100, 100), r=90):
    T, UR, LR, B, LL, UL = hexagon(c0, r)
    return [T, UR, c0, UL], [UL, c0, B, LL], [c0, UR, LR, B]


def _v1_arrow(c, dx=0, dy=0):
    a = {"tip": (236.0, 72.0), "top": (178.0, 38.0), "bottom": (174.0, 130.0), "notch": (134.0, 96.0)}
    m = {k: (x + dx, y + dy) for k, (x, y) in a.items()}
    return path([m["notch"], m["top"], m["tip"]], c["A"]) + path([m["notch"], m["tip"], m["bottom"]], c["A2"])


def concept_f1(c):
    """Lid lift: the cube's top face, in orange, lifts off like an opening lid (out of the box)."""
    top, left, right = _faces()
    body = _face(left, c["P"], c) + _face(right, c["P"], c)
    body += f'<g transform="translate(14 -30) rotate(-12 178 55)">{_face(top, c["A"], c)}</g>'
    return body, (18, -30, 168, 220)


def concept_f2(c):
    """Orange lid: same cube, the top face in orange. The Y gaps stay; the simplest change to v1."""
    top, left, right = _faces()
    return _face(top, c["A"], c) + _face(left, c["P"], c) + _face(right, c["P"], c), (22, 10, 156, 180)


def concept_f3(c):
    """On the move: the cube with three orange speed lines trailing it, the v1 arrow kept."""
    top, left, right = _faces()
    body = _face(top, c["P"], c) + _face(left, c["P"], c) + _face(right, c["P"], c) + _v1_arrow(c)
    for y, x0, col in ((72, -30, c["A2"]), (100, -58, c["A"]), (128, -30, c["A2"])):
        body += rect(x0, y - 7, 8 - x0, 14, col, 7)
    return body, (-58, 4, 296, 192)


def concept_f4(c):
    """Drawer: the cube's right face slides out in orange like a storage drawer (inventory, put-away)."""
    top, left, right = _faces()
    body = _face(top, c["P"], c) + _face(left, c["P"], c)
    if not c["dark"]:
        body += _face(right, c["P3"], c)
    body += f'<g transform="translate(24 14)">{_face(right, c["A"], c)}</g>'
    return body, (22, 10, 182, 194)


def concept_f5(c):
    """Put-away: the v1 arrow becomes a small orange parcel being placed next to the big one."""
    top, left, right = _faces()
    body = _face(top, c["P"], c) + _face(left, c["P"], c) + _face(right, c["P"], c)
    t2, l2, r2 = _faces((196, 64), 40)
    body += _face(t2, c["A"], c) + _face(l2, c["A2"], c) + _face(r2, c["A2"], c)
    return body, (22, 10, 210, 180)


def concept_f6(c):
    """Shard slice: one of the brand's diagonal orange shards cuts through the cube."""
    top, left, right = _faces()
    body = _face(top, c["P"], c) + _face(left, c["P"], c) + _face(right, c["P"], c)
    band = "M-4 176L212 52"
    body += f'<path fill="none" stroke="{c["bg"]}" stroke-width="44" stroke-linecap="butt" d="{band}"/>'
    body += f'<path fill="none" stroke="{c["A"]}" stroke-width="26" stroke-linecap="butt" d="{band}"/>'
    return body, (-14, 10, 236, 180)


def concept_f7(c):
    """Shipping face: the cube's right face turns into an orange arrow pointing out (the box is on its way)."""
    top, left, right = _faces()
    C0, UR, LR, B = right
    arrow = [C0, UR, (214, 100), LR, B]
    return _face(top, c["P"], c) + _face(left, c["P"], c) + _face(arrow, c["A"], c), (22, 10, 192, 180)


def concept_f8(c):
    """Three movements: each face is one step (store, pick, dispatch); dispatch is orange and pointed."""
    top, left, right = _faces()
    body = _face(top, c["P2"] if not c["dark"] else c["P"], c) + _face(left, c["P"], c) + _face(right, c["A"], c)
    body += _v1_arrow(c, 6, 2)
    return body, (22, 10, 220, 180)


CONCEPTS_5 = [
    ("A", "Current proposal (v1)", "For reference: cube with the Y in the gaps, orange arrow.", concept_a),
    ("F1", "Lid lift", "The top face, in orange, lifts off like an opening lid: the moment of unpacking.", concept_f1),
    ("F2", "Orange lid", "Same cube with the top face in orange; the Y gaps stay. The smallest change to v1.", concept_f2),
    ("F3", "On the move", "The v1 cube and arrow with three orange speed lines: dispatch in progress.", concept_f3),
    ("F4", "Drawer", "The right face slides out in orange like a storage drawer: inventory and put-away.", concept_f4),
    ("F5", "Put-away", "The arrow becomes a small orange parcel being placed beside the big one.", concept_f5),
    ("F6", "Shard slice", "One of the brand's diagonal orange shards cuts through the cube.", concept_f6),
    ("F7", "Shipping face", "The right face turns into an orange arrow pointing out: the box is on its way.", concept_f7),
]
SETS["5"] = (CONCEPTS_5, "board-5.png", "round 5, creative takes on the v1 cube")


# ---------------------------------------------------------------- sixth round: Yaan (Sanskrit: vehicle, vessel, journey) + Ex (express)
def _cube(c, c0=(100, 100), r=90, top=None):
    t, l, rr = _faces(c0, r)
    return _face(t, top or c["P"], c) + _face(l, c["P"], c) + _face(rr, c["P"], c)


def _chevron(x, y, h, w, col, sw):
    return (f'<path fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" '
            f'd="M{x} {y - h / 2}L{x + w} {y}L{x} {y + h / 2}"/>')


def concept_g1(c):
    """Cube on wheels: the parcel is the yaan (vehicle) itself, with express speed lines."""
    body = ""
    for y, x0 in ((76, -26), (104, -50), (132, -26)):
        body += rect(x0, y - 6, 10 - x0, 12, c["A2"] if y != 104 else c["A"], 6)
    body += _cube(c, (100, 96), 84)
    for x in (54, 146):
        body += f'<circle cx="{x}" cy="190" r="17" fill="{c["A"]}" stroke="{c["bg"]}" stroke-width="7"/>'
        body += f'<circle cx="{x}" cy="190" r="6" fill="{c["bg"]}"/>'
    return body, (-50, 12, 250, 198)


def concept_g2(c):
    """Chakra: the cube as the hub of a chariot wheel (ratha chakra); the rim spins with an orange arc."""
    body = f'<circle cx="100" cy="100" r="92" fill="none" stroke="{c["P"]}" stroke-width="11"/>'
    for a in (-90, -30, 30, 90, 150, 210):
        x1, y1 = 100 + 64 * math.cos(math.radians(a)), 100 + 64 * math.sin(math.radians(a))
        x2, y2 = 100 + 88 * math.cos(math.radians(a)), 100 + 88 * math.sin(math.radians(a))
        body += f'<path stroke="{c["P"]}" stroke-width="9" stroke-linecap="round" d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"/>'
    body += (f'<path fill="none" stroke="{c["A"]}" stroke-width="11" stroke-linecap="round" '
             f'd="M100 8A92 92 0 0 1 192 100"/>')
    body += _cube(c, (100, 100), 62)
    return body, (2, 2, 196, 196)


def concept_g3(c):
    """Launch (Chandrayaan): the cube lifts off on an orange flame - a yaan heading out."""
    flame = (f'<path fill="{c["A"]}" d="M64 168Q100 286 136 168Z"/>'
             f'<path fill="{c["A2"]}" d="M82 168Q100 240 118 168Z"/>')
    body = f'<g transform="rotate(32 100 120)">{flame}{_cube(c, (100, 96), 80)}</g>'
    return body, (-12, 6, 236, 236)


def concept_g4(c):
    """Express chevrons: the cube followed by a double chevron (the fast-forward sign) - Ex = express."""
    body = _cube(c)
    body += _chevron(166, 100, 92, 32, c["A"], 18) + _chevron(206, 100, 92, 32, c["A2"], 18)
    return body, (22, 10, 228, 180)


def concept_g5(c):
    """Vessel: yaan also means boat. The cube rides an orange hull over a wave."""
    body = _cube(c, (100, 92), 72)
    body += f'<path fill="{c["A"]}" d="M8 168H192L168 204H32Z"/>'
    body += (f'<path fill="none" stroke="{c["P"]}" stroke-width="7" stroke-linecap="round" '
             f'd="M6 222Q31 208 56 222T106 222T156 222T206 222"/>')
    return body, (2, 14, 208, 216)


def concept_g6(c):
    """Winged parcel: an orange wing on the cube (vimana, the flying vehicle; express delivery)."""
    body = _cube(c)
    for i, (L, col) in enumerate(((84, c["A"]), (66, c["A2"]), (48, c["A"]))):
        y = 54 + i * 28
        body += (f'<rect x="166" y="{y}" width="{L}" height="20" rx="10" fill="{col}" '
                 f'transform="rotate(-24 166 {y + 10})"/>')
    return body, (22, 10, 236, 180)


def concept_g7(c):
    """Express trail: the cube leaves two fading copies behind it - a parcel in a hurry."""
    body = ""
    for dx, op in ((-56, 0.22), (-28, 0.5)):
        body += f'<g opacity="{op}" transform="translate({dx} 0)">{_cube(c)}</g>'
    body += _cube(c) + _v1_arrow(c)
    return body, (-34, 4, 274, 192)


CONCEPTS_6 = [
    ("A", "Current proposal (v1)", "For reference. Yaan (Sanskrit): vehicle, vessel, journey. Ex: express.", concept_a),
    ("G1", "Cube on wheels", "The parcel is the yaan (vehicle) itself, with express speed lines behind it.", concept_g1),
    ("G2", "Chakra", "The cube is the hub of a chariot wheel (ratha chakra); an orange arc shows it turning.", concept_g2),
    ("G3", "Launch", "Like Chandrayaan: the cube lifts off on an orange flame, a yaan heading out.", concept_g3),
    ("G4", "Express chevrons", "The cube followed by the fast-forward double chevron: Ex = express.", concept_g4),
    ("G5", "Vessel", "Yaan also means boat: the cube rides an orange hull over a wave.", concept_g5),
    ("G6", "Winged parcel", "An orange wing on the cube: vimana (the flying vehicle) and express delivery.", concept_g6),
    ("G7", "Express trail", "The v1 cube and arrow leave two fading copies behind: a parcel in a hurry.", concept_g7),
]
SETS["6"] = (CONCEPTS_6, "board-6.png", "round 6, Yaan (vehicle, Sanskrit) + Ex (express)")


# ---------------------------------------------------------------- seventh round: the name meaning + the services
def _pt(cx, cy, R, a):
    return (cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a)))


def _arc(cx, cy, R, a0, a1, col, sw, arrow=False):
    """Clockwise arc from angle a0 to a1 (degrees, SVG y-down), optionally ending in an arrowhead."""
    p0, p1 = _pt(cx, cy, R, a0), _pt(cx, cy, R, a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    body = (f'<path fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="{"butt" if arrow else "round"}" '
            f'd="M{p0[0]:.2f} {p0[1]:.2f}A{R} {R} 0 {large} 1 {p1[0]:.2f} {p1[1]:.2f}"/>')
    if arrow:
        t = math.radians(a1)
        d, n = (-math.sin(t), math.cos(t)), (math.cos(t), math.sin(t))
        tip = (p1[0] + d[0] * sw * 1.7, p1[1] + d[1] * sw * 1.7)
        b1 = (p1[0] + n[0] * sw * 1.15, p1[1] + n[1] * sw * 1.15)
        b2 = (p1[0] - n[0] * sw * 1.15, p1[1] - n[1] * sw * 1.15)
        body += path([b1, tip, b2], col)
    return body


def _tri(end, direction, size, col):
    L = math.hypot(*direction)
    d = (direction[0] / L, direction[1] / L)
    n = (-d[1], d[0])
    tip = (end[0] + d[0] * size, end[1] + d[1] * size)
    return path([(end[0] + n[0] * size * 0.8, end[1] + n[1] * size * 0.8), tip,
                 (end[0] - n[0] * size * 0.8, end[1] - n[1] * size * 0.8)], col)


def concept_h1(c):
    """Yaan truck: the parcel cube is the cargo of a vehicle (yaan) with an orange cab: vehicle + express."""
    body = ""
    for y, x0, col in ((80, -4, c["A2"]), (104, -14, c["A"]), (128, -4, c["A2"])):
        body += rect(x0, y - 6, 22 - x0, 12, col, 6)
    body += _cube(c, (90, 100), 70)
    body += path([(158, 104), (196, 104), (220, 136), (220, 172), (158, 172)], c["A"])
    body += path([(170, 114), (192, 114), (208, 136), (170, 136)], c["bg"])
    for x in (62, 194):
        body += f'<circle cx="{x}" cy="176" r="16" fill="{c["P"]}" stroke="{c["bg"]}" stroke-width="6"/>'
        body += f'<circle cx="{x}" cy="176" r="5" fill="{c["bg"]}"/>'
    return body, (-14, 30, 234, 165)


def concept_h2(c):
    """Full circle: an orange arrow out (dispatch) and a navy arrow back (returns) around the cube."""
    body = _cube(c, (100, 100), 58)
    body += _arc(100, 100, 88, -160, -20, c["A"], 13, arrow=True)
    body += _arc(100, 100, 88, 20, 160, c["P"], 13, arrow=True)
    return body, (-4, -4, 208, 208)


def concept_h3(c):
    """Shelf E: the E is a storage rack; boxes on the shelves, the middle parcel in orange heads out express."""
    tape = c["K"] if not c["dark"] else "#0F3460"
    body = rect(20, 14, 16, 178, c["P"], 3)
    body += rect(20, 58, 150, 12, c["P"], 3) + rect(20, 118, 130, 12, c["P"], 3) + rect(20, 178, 150, 12, c["P"], 3)
    for x in (70, 122):
        body += _box(x, 38, 38, 0, c["P"], tape, 5) + _box(x, 158, 38, 0, c["P"], tape, 5)
    body += _box(68, 98, 38, 0, c["A"], tape, 5)
    body += _chevron(100, 98, 32, 14, c["A"], 9) + _chevron(124, 98, 32, 14, c["A2"], 9)
    return body, (20, 14, 150, 178)


def concept_h4(c):
    """Inventory cube: each face is a grid of storage bays, one bay in orange - SKU-level inventory."""
    T, UR, LR, B, LL, UL = hexagon((100, 100), 90)
    C0 = (100, 100)
    cell = [(0, 0), (1, 0), (1, 1), (0, 1)]
    body, g = "", 0.05
    for fi, (o, a, b) in enumerate(((UL, T, C0), (UL, C0, LL), (C0, UR, B))):
        for i in range(2):
            for j in range(2):
                fill = c["A"] if (fi, i, j) == (2, 0, 0) else c["P"]
                body += path(skew(sub(cell, i / 2 + g, (i + 1) / 2 - g, j / 2 + g, (j + 1) / 2 - g), o, a, b), fill)
    return body, (22.06, 10, 155.88, 180)


def concept_h5(c):
    """Sorter Y: one stock line splits into two lanes (B2B and e-commerce), rollers on the belts."""
    lanes = "M100 184V112L42 40M100 112L158 40"
    body = f'<path fill="none" stroke="{c["P"]}" stroke-width="34" stroke-linecap="butt" stroke-linejoin="round" d="{lanes}"/>'
    body += f'<path fill="none" stroke="{c["bg"]}" stroke-width="22" stroke-dasharray="3 13" d="{lanes}"/>'
    body += _tri((42, 40), (-58, -72), 26, c["A"]) + _tri((158, 40), (58, -72), 26, c["A"])
    body += _box(100, 158, 30, 0, c["A"], c["P"], 4)
    return body, (12, 4, 176, 180)


def concept_h6(c):
    """Journey: origin, stored in the cube, then express chevrons to the destination pin - the yaan's journey."""
    body = f'<circle cx="16" cy="150" r="9" fill="none" stroke="{c["P"]}" stroke-width="6"/>'
    body += (f'<path fill="none" stroke="{c["P"]}" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 11" '
             f'd="M26 150C48 150 52 122 66 116"/>')
    body += _cube(c, (110, 100), 50)
    body += _chevron(168, 100, 44, 18, c["A"], 12) + _chevron(192, 100, 44, 18, c["A2"], 12)
    body += f'<path fill="{c["A"]}" d="M246 128L220 90A30 30 0 1 1 272 90Z"/>'
    body += f'<circle cx="246" cy="74" r="11" fill="{c["bg"]}"/>'
    return body, (4, 40, 270, 120)


def concept_h7(c):
    """Trusted hands: two orange hands cradle the parcel - built on trust, care in the details."""
    body = _cube(c, (100, 90), 64)
    body += f'<path fill="{c["A"]}" d="M12 118Q12 196 96 198L96 176Q34 174 34 118Z"/>'
    body += f'<path fill="{c["A2"]}" d="M188 118Q188 196 104 198L104 176Q166 174 166 118Z"/>'
    body += rect(12, 106, 22, 22, c["A"], 11) + rect(166, 106, 22, 22, c["A2"], 11)
    return body, (12, 26, 176, 172)


def concept_h8(c):
    """Service ring: store, pick and pack around the cube; the orange segment with an arrow is dispatch."""
    body = _cube(c, (100, 100), 58)
    for a0, a1 in ((150, 230), (240, 320), (60, 140)):
        body += _arc(100, 100, 88, a0, a1, c["P"], 12)
    body += _arc(100, 100, 88, -30, 40, c["A"], 12, arrow=True)
    return body, (-2, -2, 204, 204)


CONCEPTS_7 = [
    ("A", "Current proposal (v1)", "For reference. Yaan: vehicle, vessel, journey. Ex: express.", concept_a),
    ("H1", "Yaan truck", "The parcel cube is the cargo of a vehicle (yaan), with an orange cab: vehicle + express delivery.", concept_h1),
    ("H2", "Full circle", "Orange arrow out (dispatch), navy arrow back (returns): the whole journey, both ways.", concept_h2),
    ("H3", "Shelf E", "The E is a storage rack; boxes on the shelves, the middle parcel in orange heads out express.", concept_h3),
    ("H4", "Inventory cube", "Each face is a grid of storage bays, one in orange: SKU-level inventory management.", concept_h4),
    ("H5", "Sorter Y", "One stock line splits into two lanes: B2B and e-commerce fulfilment from the same shelves.", concept_h5),
    ("H6", "Journey", "Origin, stored in the cube, express chevrons, destination pin: the journey a yaan makes.", concept_h6),
    ("H7", "Trusted hands", "Two orange hands cradle the parcel: built on trust, care in the details.", concept_h7),
    ("H8", "Service ring", "Store, pick and pack around the cube; the orange segment with an arrow is dispatch.", concept_h8),
]
SETS["7"] = (CONCEPTS_7, "board-7.png", "round 7, the name's meaning + our services")


# ---------------------------------------------------------------- eighth round: creative Y + E letterforms
def _E(x, y, w, h, col, stem=0.28, bar=0.22, mid=0.86):
    rows = [[(0, 0), (stem, 0), (stem, 1), (0, 1)], [(0, 0), (1, 0), (1, bar), (0, bar)],
            [(0, 0.5 - bar / 2), (mid, 0.5 - bar / 2), (mid, 0.5 + bar / 2), (0, 0.5 + bar / 2)],
            [(0, 1 - bar), (1, 1 - bar), (1, 1), (0, 1)]]
    return "".join(path(place(r, x, y, w, h), col) for r in rows)


def concept_i1(c):
    """Mirror: a Y and an E share one spine; the E's arms are the Y's shadow, pointing forward."""
    body = path(place(Y_UNIT, 0, 10, 110, 180), c["P"])
    body += rect(112, 10, 18, 180, c["A2"])
    body += rect(130, 10, 66, 34, c["A"]) + rect(130, 83, 52, 34, c["A"]) + rect(130, 156, 66, 34, c["A"])
    return body, (0, 10, 196, 180)


def concept_i2(c):
    """Fork + forward: the Y's two arms become the E's top and bottom bars, its stem the E's middle arm."""
    s = c["P"]
    body = f'<path fill="none" stroke="{s}" stroke-width="30" stroke-linejoin="round" d="M20 22H80L118 100L80 178H20"/>'
    body += rect(100, 85, 96, 30, c["A"], 4)
    body += _tri((196, 100), (1, 0), 18, c["A"])
    return body, (5, 7, 210, 186)


def concept_i3(c):
    """Rotated E = Y: the E turned on its side becomes a three-pronged Y-like fork - one mark, both letters."""
    body = rect(10, 150, 180, 32, c["P"], 4)
    for x, col in ((10, c["P"]), (84, c["A"]), (158, c["P"])):
        body += rect(x, 18 if col != c["A"] else 52, 32, 150 - (18 if col != c["A"] else 52), col, 4)
    return body, (10, 18, 180, 164)


def concept_i4(c):
    """Negative space E: an E carved out of the right side of a solid Y block."""
    body = path(place(Y_UNIT, 0, 10, 120, 190), c["P"])
    body += rect(118, 10, 82, 190, c["A"], 10)
    for y in (52, 128):
        body += rect(146, y, 58, 20, c["bg"], 4)
    return body, (0, 10, 200, 190)


def concept_i5(c):
    """Speed Y: the Y built from three express stripes leaning forward; the E sits as three short bars."""
    body = ""
    for i, col in enumerate((c["P"], c["P"], c["A"])):
        dx = i * 26
        body += path([(10 + dx, 20), (36 + dx, 20), (92 + dx, 110), (66 + dx, 110)], col)
    body += path([(66, 110), (118, 110), (100, 190), (48, 190)], c["P"])
    body += path([(118, 20), (144, 20), (92, 110), (66, 110)], c["P"])
    for y in (30, 70, 110):
        body += path([(150, y), (204, y), (196, y + 22), (142, y + 22)], c["A"])
    return body, (10, 20, 194, 170)


def concept_i6(c):
    """Stacked YE: Y on top, E underneath as three parcels on a pallet - letters that are also cargo."""
    tape = c["K"] if not c["dark"] else "#0F3460"
    body = path(place(Y_UNIT, 50, 4, 100, 92), c["P"])
    for y in (102, 134, 166):
        body += _box(100, y + 13, 26, 0, c["A"], tape, 3)
        body += rect(116, y, 52 if y != 134 else 36, 26, c["A"], 4)
    body += rect(60, 102, 20, 90, c["P"], 3)
    return body, (40, 4, 128, 188)


def concept_i7(c):
    """Interlock: Y and E drawn as one continuous orange-and-navy ribbon, like a parcel strap."""
    body = (f'<path fill="none" stroke="{c["P"]}" stroke-width="22" stroke-linejoin="round" stroke-linecap="round" '
            f'd="M18 20L70 98L122 20M70 98V182"/>')
    body += (f'<path fill="none" stroke="{c["A"]}" stroke-width="22" stroke-linejoin="round" stroke-linecap="round" '
             f'd="M190 20H122M70 98H174M190 182H70"/>')
    return body, (7, 9, 194, 184)


def concept_i8(c):
    """YE in a cube: Y on the top face, E on the right face - the letters wrap around the parcel."""
    T, UR, LR, B, LL, UL = hexagon((100, 100), 90)
    C0 = (100, 100)
    body = path([T, UR, C0, UL], c["P2"] if not c["dark"] else c["P3"]) + path([UL, C0, B, LL], c["P"])
    body += path([C0, UR, LR, B], c["P3"] if not c["dark"] else c["P2"])
    Yt = [(0.0, 0.0), (0.3, 0.0), (0.5, 0.28), (0.7, 0.0), (1.0, 0.0), (0.64, 0.5), (0.64, 1.0), (0.36, 1.0), (0.36, 0.5)]
    body += path(skew(sub(Yt, 0.2, 0.8, 0.2, 0.8), UL, T, C0), c["A"])
    for r_ in E_UNIT:
        body += path(skew(sub(r_, 0.24, 0.76, 0.2, 0.8), C0, UR, B), c["A"])
    return body, (22.06, 10, 155.88, 180)


CONCEPTS_8 = [
    ("I1", "Mirror", "Y and E share one spine; the E's arms are the Y's orange shadow, pointing forward.", concept_i1),
    ("I2", "Fork + forward", "The Y's arms become the E's top and bottom; its stem becomes the E's middle arm, an arrow.", concept_i2),
    ("I3", "E becomes Y", "An E turned on its side reads as a three-pronged Y-fork: one mark, both letters.", concept_i3),
    ("I4", "Carved E", "A solid Y with an orange block beside it; an E is cut out of the block.", concept_i4),
    ("I5", "Speed Y", "A Y built from forward-leaning express stripes, the E as three short slanted bars.", concept_i5),
    ("I6", "Stacked YE", "Y on top, E underneath made of parcels: letters that are also cargo.", concept_i6),
    ("I7", "Strap", "Y and E as one continuous ribbon, navy and orange, like the strap around a parcel.", concept_i7),
    ("I8", "YE on the cube", "Y on the cube's top face, E on its right face: the letters wrap around the parcel.", concept_i8),
]
SETS["8"] = (CONCEPTS_8, "board-8.png", "round 8, creative Y + E letterforms")


# ---------------------------------------------------------------- board
def wrap(body, box, x, y, h, max_w=None):
    bx, by, bw, bh = box
    s = h / bh
    if max_w and bw * s > max_w:
        s = max_w / bw
        y += (h - bh * s) / 2
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.5f}) translate({-bx:.2f} {-by:.2f})">{body}</g>', bw * s


def text(t, x, y, size, fill, weight=600):
    return f'<text x="{x}" y="{y}" font-family="Inter" font-size="{size}" font-weight="{weight}" fill="{fill}">{t}</text>'


def panel(fn, c, x0, y0, w, h):
    out = [rect(x0, y0, w, h, c["bg"])]
    body, box = fn(c)
    H = 120
    icon, iw = wrap(body, box, x0 + 50, y0 + 60, H, max_w=170)
    out.append(icon)
    wp, wv = P.parts("wordmark.svg")
    wm_h = H * P.CAP_RATIO
    wm, _ = P.group(wp, wv, x0 + 50 + iw + H * P.GAP_RATIO, y0 + 60 + (H - wm_h) / 2, wm_h,
                    {P.NAVY: P.WHITE} if c["dark"] else None)
    out.append(wm)
    x = x0 + w - 250
    for size in (64, 32, 16):
        b, bw = fn(c)
        g, gw = wrap(b, bw, x, y0 + 60 + (H - size) / 2, size, max_w=size * 1.35)
        out.append(g)
        out.append(text(f"{size}", x, y0 + 220, 16, c["ink"], 500))
        x += gw + 26
    return "".join(out)


def board(which="1"):
    concepts, png, subtitle = SETS[which]
    OUT.mkdir(parents=True, exist_ok=True)
    (ROOT / "build" / "preview").mkdir(parents=True, exist_ok=True)
    W, ROW, HEAD = 1800, 330, 130
    rows = [rect(0, 0, W, HEAD, "#F5F7FA"),
            text(f"YaanEx logo concepts: {subtitle}", 50, 62, 34, "#0F3460", 700),
            text("Each row: light background (left), dark background (right), and the icon at 64, 32 and 16 px.", 50, 102, 20, "#6B7280", 500)]
    y = HEAD
    for key, title, desc, fn in concepts:
        rows.append(rect(0, y, W, 70, "#FFFFFF"))
        rows.append(text(f"{key}  {title}", 50, y + 42, 26, "#0F3460", 700))
        rows.append(text(desc, 430, y + 42, 19, "#6B7280", 500))
        rows.append(panel(fn, LIGHT, 0, y + 70, W // 2, ROW - 80))
        rows.append(panel(fn, DARK, W // 2, y + 70, W // 2, ROW - 80))
        rows.append(rect(0, y + ROW - 10, W, 10, "#E5E7EB"))
        y += ROW
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {y}" width="{W}" height="{y}">{"".join(rows)}</svg>'
    src = OUT / png.replace(".png", ".svg")
    src.write_text(svg)
    subprocess.run(["inkscape", str(src), "--export-type=png", f"--export-filename={OUT / png}",
                    "--export-width=1800"], check=True, capture_output=True)
    print(f"wrote build/concepts/{png}")


if __name__ == "__main__":
    board(sys.argv[1] if len(sys.argv) > 1 else "1")
