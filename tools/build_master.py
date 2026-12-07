#!/usr/bin/env python3
"""Build the master YaanEx logo, concept E1 "Orbit" (runs inside the yaanex-brand-tools container).

Idea: "Yaan" is Sanskrit for vehicle, vessel or journey; "Ex" is express. The parcel cube (with the Y cut
between its faces) is wrapped by an orange orbit: the back of the orbit passes behind the cube, the front
passes in front of it, and a small orange dot (the yaan, the craft on its journey) rides the front of the orbit.

Writes source/master/:
  icon-colour.svg        navy cube + orange orbit            (light backgrounds)
  icon-reversed.svg      white cube + orange orbit           (dark backgrounds)
  icon-mono.svg          one colour (currentColor)           (navy / white / black versions)
  wordmark.svg, tagline.svg, metrics.txt   outlined Montserrat text and its measurements

The geometry is an exact copy of concept E1 in tools/concepts.py (concept_e1), the approved design: sharp
hexagon of radius 62, Y gaps 7 wide with round ends, orbit 10 wide with round ends (rx 98, ry 34, tilted -18
degrees) painted straight over the cube, and a dot of radius 11 at (168, 140) with a 5-wide background ring.
Every shape is one plain filled path (no masks, strokes, transforms or text). The painter's-order overlaps of
the concept are resolved with Inkscape boolean operations, so the files render identically everywhere.
The previous cube-and-arrow master is kept in source/archive/v1-cube/ and tools/archive/.
"""
import math
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build" / "master"
MASTER = ROOT / "source" / "master"

NAVY, ORANGE, ORANGE_DARK, WHITE, GREY = "#0F3460", "#FF7A00", "#E06A00", "#FFFFFF", "#6B7280"

C = (100.0, 100.0)  # cube centre
TILT = -18.0  # orbit tilt in degrees (negative = right side up)
RX, RY = 98.0, 34.0  # orbit radii

# Concept E1 (tools/concepts.py, concept_e1), with the dot moved onto the orbit (approved change, 2026-12-03):
# the dot rides the front of the orbit like a satellite, separated from it by a 5-wide background ring.
E1 = dict(R=62.0, GAP=7.0, ORBIT=10.0, DOT_C=None, DOT_THETA=42.0, DOT_R=11.0, DOT_RING=5.0)


def _f(p):
    return f"{p[0]:.2f} {p[1]:.2f}"


def hexagon(r):
    return [(C[0] + r * math.cos(math.radians(a)), C[1] + r * math.sin(math.radians(a))) for a in (-90, -30, 30, 90, 150, 210)]


def rounded(points, r):
    out = []
    for i, v in enumerate(points):
        p, q = points[i - 1], points[(i + 1) % len(points)]
        out.append((_towards(v, p, r), v, _towards(v, q, r)))
    d = f"M{_f(out[0][0])}"
    for i, (a, v, b) in enumerate(out):
        d += (f"L{_f(a)}" if i else "") + f"Q{_f(v)} {_f(b)}"
    return d + "Z"


def _towards(v, p, r):
    dx, dy = p[0] - v[0], p[1] - v[1]
    L = math.hypot(dx, dy)
    return (v[0] + dx / L * r, v[1] + dy / L * r)


def orbit_point(theta):
    """Point on the tilted orbit; theta in degrees, 0..180 = front (lower) half, 180..360 = back (upper) half."""
    t, k = math.radians(theta), math.radians(TILT)
    x, y = RX * math.cos(t), RY * math.sin(t)
    return (C[0] + x * math.cos(k) - y * math.sin(k), C[1] + x * math.sin(k) + y * math.cos(k))


def orbit_arc(t0, t1, steps=180):
    return "M" + "L".join(_f(orbit_point(t0 + (t1 - t0) * i / steps)) for i in range(steps + 1))


def circle(p, r):
    x, y = p
    return f"M{x - r:.2f} {y:.2f}a{r:.2f} {r:.2f} 0 1 0 {2 * r:.2f} 0a{r:.2f} {r:.2f} 0 1 0 {-2 * r:.2f} 0Z"


def y_lines(r):
    """Centre to the upper-left, upper-right and bottom vertices (the Y between the three faces)."""
    hx = hexagon(r)
    return "".join(f"M{_f(C)}L{_f(e)}" for e in (hx[5], hx[1], hx[3]))


def poly(points):
    return "M" + "L".join(_f(p) for p in points) + "Z"


# ---- Inkscape booleans ----
VIEW = "-20 -20 240 240"


def svg(body, view=VIEW):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}">{body}</svg>'


def _items(items, cap):
    return "".join(
        f'<path d="{d}" fill="none" stroke="#000" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
        if w else f'<path d="{d}" fill="#000"/>' for d, w in items)


def _run(src, actions, out):
    subprocess.run(["inkscape", str(src), f"--actions={actions};export-filename:{out};export-plain-svg;export-do"],
                   check=True, capture_output=True)
    ds = re.findall(r'\sd="([^"]+)"', Path(out).read_text())
    if len(ds) != 1:
        raise SystemExit(f"{out}: expected 1 path, found {len(ds)}")
    return ds[0]


def union(name, items, cap="round"):
    BUILD.mkdir(parents=True, exist_ok=True)
    src, out = BUILD / f"{name}-u.svg", BUILD / f"{name}-u-out.svg"
    src.write_text(svg(_items(items, cap)))
    return _run(src, "select-all;object-stroke-to-path;select-all;path-union", out)


def minus(name, base, cutters, cap="round"):
    b, c = union(f"{name}-b", base, cap), union(f"{name}-c", cutters, cap)
    src, out = BUILD / f"{name}.svg", BUILD / f"{name}-out.svg"
    src.write_text(svg(f'<path d="{b}" fill="#000"/><path d="{c}" fill="#000"/>'))
    return _run(src, "select-all;path-difference", out)


def icon_parts(g=E1):
    """E1 with the dot on the orbit. Returned as three non-overlapping single paths:
    cube faces, orbit (one continuous ring in one colour, hidden only where it passes behind the cube), dot."""
    cube = poly(hexagon(g["R"]))
    back, front = orbit_arc(180, 360), orbit_arc(0, 180)
    w = g["ORBIT"]
    dc = g["DOT_C"] or orbit_point(g["DOT_THETA"])
    ring = circle(dc, g["DOT_R"] + g["DOT_RING"] / 2)
    faces = minus("faces", [(cube, None)], [(y_lines(g["R"]), g["GAP"]), (front, w), (ring, None)])
    behind = minus("behind", [(cube, None)], [(front, w)])  # the cube, except where the front of the orbit crosses it
    orbit = minus("orbit", [(back, w), (front, w)], [(behind, None), (ring, None)])
    dot = circle(dc, g["DOT_R"] - g["DOT_RING"] / 2)
    return faces, orbit, dot


def icon_parts_mono(g=E1, halo=4.0):
    """One-colour version: same shapes, plus a thin clearance where the orbit meets the cube, so the orbit
    still reads when cube and orbit share one colour (navy, white or black versions)."""
    cube = poly(hexagon(g["R"]))
    back, front = orbit_arc(180, 360), orbit_arc(0, 180)
    w = g["ORBIT"]
    dc = g["DOT_C"] or orbit_point(g["DOT_THETA"])
    ring = circle(dc, g["DOT_R"] + g["DOT_RING"] / 2)
    faces = minus("faces-mono", [(cube, None)], [(y_lines(g["R"]), g["GAP"]), (front, w + 2 * halo), (ring, None)])
    back_vis = minus("back-mono", [(back, w)], [(cube, None), (cube, 2 * halo), (ring, None)])
    front_vis = minus("front-mono", [(front, w)], [(ring, None)])
    orbit = union("orbit-mono", [(back_vis, None), (front_vis, None)])
    dot = circle(dc, g["DOT_R"] - g["DOT_RING"] / 2)
    return faces, orbit, dot


def bounds(paths):
    src = BUILD / "_bounds.svg"
    src.write_text(svg('<g id="all">' + "".join(f'<path d="{d}"/>' for d in paths) + "</g>"))
    q = subprocess.run(["inkscape", str(src), "--query-id=all", "--query-x", "--query-y", "--query-width", "--query-height"],
                       check=True, capture_output=True, text=True).stdout.split()
    x, y, w, h = (float(v) for v in q)
    ox, oy = (float(v) for v in VIEW.split()[:2])  # Inkscape reports bounds relative to the page corner
    return x + ox, y + oy, w, h


def write_icon(name, parts, colours):
    shapes = list(zip(colours, parts))
    x, y, w, h = bounds([d for _, d in shapes])
    pad = 1.0
    view = f"{x - pad:.2f} {y - pad:.2f} {w + 2 * pad:.2f} {h + 2 * pad:.2f}"
    body = "".join(f'<path fill="{f}" d="{d}"/>' for f, d in shapes)
    (MASTER / name).write_text(svg(body, view) + "\n")


def text_masters():
    out = BUILD / "text-outlined.svg"
    subprocess.run(["inkscape", str(ROOT / "source" / "text.svg"), "--export-text-to-path", "--export-plain-svg",
                    f"--export-filename={out}"], check=True, capture_output=True)
    d = {}
    for tag in re.findall(r"<path\b[^>]*>", out.read_text()):
        i, dd = re.search(r'\sid="([^"]+)"', tag), re.search(r'\sd="([^"]+)"', tag)
        if i and dd:
            d[i.group(1)] = dd.group(1)
    q = subprocess.run(["inkscape", str(out), "--query-all"], check=True, capture_output=True, text=True).stdout
    boxes = {ln.split(",")[0]: tuple(map(float, ln.split(",")[1:])) for ln in q.splitlines()}
    wx, wy, ww, wh = boxes["wordmark"]
    (MASTER / "wordmark.svg").write_text(svg(
        f'<path fill="{NAVY}" d="{d["path1"]}"/><path fill="{ORANGE}" d="{d["path2"]}"/>', f"{wx:.2f} {wy:.2f} {ww:.2f} {wh:.2f}") + "\n")
    tx, ty, tw, th = boxes["tagline"]
    (MASTER / "tagline.svg").write_text(svg(f'<path fill="{GREY}" d="{d["tagline"]}"/>', f"{tx:.2f} {ty:.2f} {tw:.2f} {th:.2f}") + "\n")
    keep = ["path1", "path2", "tagline", "r-height", "wordmark"]
    (MASTER / "metrics.txt").write_text("".join(f"{k} {' '.join(f'{v:.2f}' for v in boxes[k])}\n" for k in keep))


def main():
    MASTER.mkdir(parents=True, exist_ok=True)
    for old in MASTER.glob("icon-small-*.svg"):
        old.unlink()
    parts = icon_parts()
    write_icon("icon-colour.svg", parts, (NAVY, ORANGE, ORANGE))
    write_icon("icon-reversed.svg", parts, (WHITE, ORANGE, ORANGE))
    write_icon("icon-mono.svg", icon_parts_mono(), ("currentColor",) * 3)
    text_masters()
    print("master written:", ", ".join(sorted(p.name for p in MASTER.iterdir())))


if __name__ == "__main__":
    main()
