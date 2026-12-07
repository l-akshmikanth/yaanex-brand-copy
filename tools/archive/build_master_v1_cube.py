#!/usr/bin/env python3
"""Build the master YaanEx icon geometry (runs inside the yaanex-brand-tools container).

Writes:
  source/master/icon-colour.svg    navy cube faces + two-tone orange arrow (light backgrounds)
  source/master/icon-reversed.svg  white cube line art + orange arrow (dark backgrounds)
  source/master/icon-mono.svg      one-colour cube + arrow (any single colour via currentColor)
  source/master/wordmark.svg       outlined "Yaan" + "Ex" (Montserrat Bold)
  source/master/tagline.svg        outlined tagline (Montserrat Medium)

Every shape is a plain path (no masks, no text), so the files open the same in browsers, Figma,
Illustrator, Inkscape, PowerPoint and print RIPs. Boolean operations are done by Inkscape.
Geometry is defined below in icon units (cube radius 90); see the yaanex-brand-kit skill.
"""
import math
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
MASTER = ROOT / "source" / "master"

NAVY, ORANGE, ORANGE_DARK, WHITE, GREY = "#0F3460", "#FF7A00", "#E06A00", "#FFFFFF", "#6B7280"

# ---- geometry (icon units) ----
C = (100.0, 100.0)  # cube centre
R = 90.0  # centre to vertex
CORNER = 11.0  # outer corner rounding
GAP = 10.0  # width of the white "Y" gaps between faces
HALO = 8.0  # clearance between arrow and cube
LINE = 8.0  # stroke width of the reversed (outline) cube
SPLIT = 5.0  # facet split line in the one-colour arrow
ARROW = {"tip": (236.0, 72.0), "top": (178.0, 38.0), "bottom": (174.0, 130.0), "notch": (134.0, 96.0)}


def hexagon():
    cx, cy = C
    return [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in (-90, -30, 30, 90, 150, 210)]


def rounded(points, r):
    """Closed path with each corner rounded by a quadratic curve (cut r along each edge)."""
    out = []
    n = len(points)
    for i, v in enumerate(points):
        p, q = points[i - 1], points[(i + 1) % n]
        a = _towards(v, p, r)
        b = _towards(v, q, r)
        out.append((a, v, b))
    d = f"M{_f(out[0][0])}"
    for i, (a, v, b) in enumerate(out):
        if i:
            d += f"L{_f(a)}"
        d += f"Q{_f(v)} {_f(b)}"
    return d + "Z"


def _towards(v, p, r):
    dx, dy = p[0] - v[0], p[1] - v[1]
    L = math.hypot(dx, dy)
    return (v[0] + dx / L * r, v[1] + dy / L * r)


def _f(p):
    return f"{p[0]:.2f} {p[1]:.2f}"


def poly(points):
    return "M" + "L".join(_f(p) for p in points) + "Z"


def y_lines():
    """Centre to upper-left, upper-right and bottom vertices, extended past the outline."""
    hx = hexagon()
    ends = [hx[5], hx[1], hx[3]]
    out = []
    for e in ends:
        far = (C[0] + (e[0] - C[0]) * 1.2, C[1] + (e[1] - C[1]) * 1.2)
        out.append(f"M{_f(C)}L{_f(far)}")
    return "".join(out)


def arrow_points():
    a = ARROW
    return [a["notch"], a["top"], a["tip"], a["bottom"]]


def svg(body, view="0 0 260 220"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}">{body}</svg>'


def inkscape(src, actions, out):
    subprocess.run(
        ["inkscape", str(src), f"--actions={actions};export-filename:{out};export-plain-svg;export-do"],
        check=True, capture_output=True,
    )


def single_path(file):
    """The d of the only path in an Inkscape result (union / difference output)."""
    ds = re.findall(r'\sd="([^"]+)"', Path(file).read_text())
    if len(ds) != 1:
        raise SystemExit(f"{file}: expected 1 path, found {len(ds)}")
    return ds[0]


def _parts(items):
    return "".join(
        f'<path d="{d}" fill="none" stroke="#000" stroke-width="{w}" stroke-linecap="square" stroke-linejoin="round"/>'
        if w else f'<path d="{d}" fill="#000"/>'
        for d, w in items
    )


def union(name, items):
    """One path: the union of filled and/or stroked items ((d, stroke_width or None) tuples)."""
    BUILD.mkdir(exist_ok=True)
    src, out = BUILD / f"{name}-union.svg", BUILD / f"{name}-union-out.svg"
    src.write_text(svg(_parts(items)))
    inkscape(src, "select-all;object-stroke-to-path;select-all;path-union", out)
    return single_path(out)


def boolean(name, base, cutters):
    """union(base) minus union(cutters)."""
    b = union(f"{name}-base", base)
    c = union(f"{name}-cut", cutters)
    src, out = BUILD / f"{name}.svg", BUILD / f"{name}-out.svg"
    src.write_text(svg(f'<path d="{b}" fill="#000"/><path d="{c}" fill="#000"/>'))
    inkscape(src, "select-all;path-difference", out)
    return single_path(out)


def bbox(file, ids):
    q = subprocess.run(["inkscape", str(file), "--query-all"], check=True, capture_output=True, text=True).stdout
    boxes = {}
    for line in q.splitlines():
        i, x, y, w, h = line.split(",")
        boxes[i] = tuple(map(float, (x, y, w, h)))
    return {i: boxes[i] for i in ids}


def main():
    MASTER.mkdir(parents=True, exist_ok=True)
    hx = hexagon()
    cube = rounded(hx, CORNER)
    arrow = poly(arrow_points())
    a = ARROW

    # Full colour: navy faces = cube minus (Y gaps + arrow halo).
    halo = [(arrow, None), (arrow, HALO * 2)]
    faces = boolean("faces", [(cube, None)], [(y_lines(), GAP)] + halo)
    upper = poly([a["notch"], a["top"], a["tip"]])
    lower = poly([a["notch"], a["tip"], a["bottom"]])

    # Reversed: outline ring + Y bars, minus the arrow halo.
    inner = rounded(_shrink(hx, LINE / 2), CORNER - LINE / 4)
    line_art = boolean("line-art", [(inner, LINE), (y_lines_clip(), None)], halo)

    # One colour: arrow split into its two facets by a thin gap.
    arrow_mono = boolean("arrow-mono", [(arrow, None)], [(f"M{_f(a['notch'])}L{_f(a['tip'])}", SPLIT)])

    view = "18 4 222 192"
    (MASTER / "icon-colour.svg").write_text(svg(
        f'<path fill="{NAVY}" d="{faces}"/><path fill="{ORANGE}" d="{upper}"/><path fill="{ORANGE_DARK}" d="{lower}"/>', view))
    (MASTER / "icon-reversed.svg").write_text(svg(
        f'<path fill="{WHITE}" d="{line_art}"/>'
        f'<path fill="{ORANGE}" d="{upper}"/><path fill="{ORANGE_DARK}" d="{lower}"/>', view))
    (MASTER / "icon-mono.svg").write_text(svg(
        f'<path fill="currentColor" d="{faces}"/><path fill="currentColor" d="{arrow_mono}"/>', view))

    # Wordmark and tagline: outline live text with Inkscape (fonts registered in the container).
    out = BUILD / "text-outlined.svg"
    subprocess.run(["inkscape", str(ROOT / "source" / "text.svg"), "--export-text-to-path", "--export-plain-svg",
                    f"--export-filename={out}"], check=True, capture_output=True)
    d = {}
    for tag in re.findall(r"<path\b[^>]*>", out.read_text()):
        i, dd = re.search(r'\sid="([^"]+)"', tag), re.search(r'\sd="([^"]+)"', tag)
        if i and dd:
            d[i.group(1)] = dd.group(1)
    boxes = bbox(out, ["path1", "path2", "tagline", "r-height", "wordmark"])
    wx, wy, ww, wh = boxes["wordmark"]
    (MASTER / "wordmark.svg").write_text(svg(
        f'<path fill="{NAVY}" d="{d["path1"]}"/><path fill="{ORANGE}" d="{d["path2"]}"/>',
        f"{wx:.2f} {wy:.2f} {ww:.2f} {wh:.2f}"))
    tx, ty, tw, th = boxes["tagline"]
    (MASTER / "tagline.svg").write_text(svg(f'<path fill="{GREY}" d="{d["tagline"]}"/>', f"{tx:.2f} {ty:.2f} {tw:.2f} {th:.2f}"))
    (MASTER / "metrics.txt").write_text(
        "".join(f"{k} {' '.join(f'{v:.2f}' for v in b)}\n" for k, b in boxes.items()))
    print("master written:", ", ".join(sorted(p.name for p in MASTER.iterdir())))


def _shrink(points, by):
    cx, cy = C
    k = (R - by) / R
    return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in points]


def y_lines_clip():
    """Y lines as filled bars of width LINE, from the centre to just inside the outline ring."""
    hx = hexagon()
    out = []
    for e in (hx[5], hx[1], hx[3]):
        dx, dy = e[0] - C[0], e[1] - C[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        nx, ny = -uy * LINE / 2, ux * LINE / 2
        end = (C[0] + ux * (R - LINE / 2), C[1] + uy * (R - LINE / 2))
        start = (C[0] - ux * LINE / 2, C[1] - uy * LINE / 2)
        out.append(poly([(start[0] + nx, start[1] + ny), (end[0] + nx, end[1] + ny),
                         (end[0] - nx, end[1] - ny), (start[0] - nx, start[1] - ny)]))
    return "".join(out)


if __name__ == "__main__":
    main()
