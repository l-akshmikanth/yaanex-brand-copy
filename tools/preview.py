#!/usr/bin/env python3
"""Lock-ups and the approval preview board, composed from source/master/*.svg (runs in the tools container).

Writes build/preview/board.svg + board.png: the new logo in full colour on white and reversed on navy,
horizontal with and without the tagline, icon sizes, and the current PNG logo for comparison.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER = ROOT / "source" / "master"
OUT = ROOT / "build" / "preview"

NAVY, ORANGE, WHITE, GREY, LIGHT = "#0F3460", "#FF7A00", "#FFFFFF", "#6B7280", "#E5E7EB"

# Proportions, as multiples of the icon height H (measured from the current logo, see the skill).
CAP_RATIO = 0.58  # wordmark cap height / icon height
GAP_RATIO = 0.30  # space between icon and wordmark / icon height
TAG_GAP_RATIO = 0.10  # space between wordmark and tagline / icon height


def parts(name):
    """[(fill, d)] and viewBox of a master file."""
    text = (MASTER / name).read_text()
    view = tuple(map(float, re.search(r'viewBox="([^"]+)"', text).group(1).split()))
    return re.findall(r'<path fill="([^"]+)" d="([^"]+)"/>', text), view


def bbox(svg_file):
    q = subprocess.run(["inkscape", str(svg_file), "--query-all"], check=True, capture_output=True, text=True).stdout
    first = q.splitlines()[0].split(",")
    return tuple(map(float, first[1:]))


def icon_box(name):
    """Tight bounds of an icon master (the viewBox is generous)."""
    p, _ = parts(name)
    tmp = OUT / f"_{name}"
    tmp.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 260"><g id="all">'
                   + "".join(f'<path d="{d}"/>' for _, d in p) + "</g></svg>")
    q = subprocess.run(["inkscape", str(tmp), "--query-id=all", "--query-x", "--query-y", "--query-width", "--query-height"],
                       check=True, capture_output=True, text=True).stdout.split()
    tmp.unlink()
    return tuple(map(float, q))


def group(paths, box, x, y, h, recolour=None):
    """Paths scaled so the box height becomes h, with its top-left at (x, y)."""
    bx, by, bw, bh = box
    s = h / bh
    body = "".join(f'<path fill="{(recolour or {}).get(f, f)}" d="{d}"/>' for f, d in paths)
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.5f}) translate({-bx:.2f} {-by:.2f})">{body}</g>', bw * s


def lockup(version, tagline, H=180.0):
    """Horizontal lock-up as (svg body, width, height). version: colour | reversed."""
    icon_file = "icon-colour.svg" if version == "colour" else "icon-reversed.svg"
    ip, _ = parts(icon_file)
    ib = icon_box(icon_file)
    wp, wv = parts("wordmark.svg")
    tp, tv = parts("tagline.svg")
    word_colours = {NAVY: WHITE} if version == "reversed" else {}
    tag_colours = {GREY: LIGHT} if version == "reversed" else {}

    icon_svg, icon_w = group(ip, ib, 0, 0, H)
    wm_h = H * CAP_RATIO
    gap = H * GAP_RATIO
    wm_w = wv[2] * wm_h / wv[3]
    if tagline:
        tag_w = wm_w
        tag_h = tv[3] * tag_w / tv[2]
        block = wm_h + H * TAG_GAP_RATIO + tag_h
        top = (H - block) / 2
        wm_svg, _ = group(wp, wv, icon_w + gap, top, wm_h, word_colours)
        tg_svg, _ = group(tp, tv, icon_w + gap, top + wm_h + H * TAG_GAP_RATIO, tag_h, tag_colours)
        return icon_svg + wm_svg + tg_svg, icon_w + gap + wm_w, H
    wm_svg, _ = group(wp, wv, icon_w + gap, (H - wm_h) / 2, wm_h, word_colours)
    return icon_svg + wm_svg, icon_w + gap + wm_w, H


def board():
    OUT.mkdir(parents=True, exist_ok=True)
    W = 1800
    rows = []
    y = 0
    label = lambda t, x, yy, c: f'<text x="{x}" y="{yy}" font-family="Inter" font-size="22" font-weight="600" fill="{c}">{t}</text>'

    for version, bg, ink in (("colour", WHITE, GREY), ("reversed", NAVY, LIGHT)):
        h = 620
        rows.append(f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="{bg}"/>')
        rows.append(label("FULL COLOUR, LIGHT BACKGROUNDS" if version == "colour" else "REVERSED, DARK BACKGROUNDS", 60, y + 50, ink))
        body, w, hh = lockup(version, tagline=True, H=200)
        rows.append(f'<g transform="translate(60 {y + 90})">{body}</g>')
        body2, w2, _ = lockup(version, tagline=False, H=120)
        rows.append(f'<g transform="translate(60 {y + 390})">{body2}</g>')
        ip, _ = parts("icon-colour.svg" if version == "colour" else "icon-reversed.svg")
        ib = icon_box("icon-colour.svg" if version == "colour" else "icon-reversed.svg")
        x = 1080
        for size in (160, 96, 48, 32, 16):
            g, gw = group(ip, ib, x, y + 400 + (160 - size) / 2, size)
            rows.append(g)
            rows.append(label(f"{size}px", x, y + 600, ink))
            x += gw + 40
        y += h

    # Current artwork, for comparison.
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {y}" width="{W}" height="{y}">{"".join(rows)}</svg>'
    (OUT / "board.svg").write_text(svg)
    subprocess.run(["inkscape", str(OUT / "board.svg"), "--export-type=png", f"--export-filename={OUT / 'board.png'}",
                    "--export-width=1800"], check=True, capture_output=True)
    print("wrote build/preview/board.png")


if __name__ == "__main__":
    board()
