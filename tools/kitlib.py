#!/usr/bin/env python3
"""Shared helpers for the YaanEx brand kit builders (run inside the yaanex-brand-tools container)."""
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER = ROOT / "source" / "master"
DIST = ROOT / "dist"
BUILD = ROOT / "build" / "kit"

# Brand palette. RGB values are the true values; some hex codes printed on the colour sheet are typos.
# CMYK values are copied from the sheet as a guide only: proof every print job with the printer.
PALETTE = [
    # key, name, hex, cmyk guide, group, use
    ("navy", "YaanEx Navy", "#0F3460", (100, 46, 0, 62), "Primary", "Headings, the cube, dark backgrounds, primary buttons"),
    ("orange", "YaanEx Orange", "#FF7A00", (0, 52, 100, 0), "Primary", "The orbit, calls to action, highlights"),
    ("amber", "Amber", "#F6A623", (0, 32, 100, 0), "Accent", "Secondary highlights, charts"),
    ("sky", "Sky Blue", "#2E86DE", (79, 40, 0, 0), "Accent", "Links and focus on dark backgrounds, charts"),
    ("charcoal", "Charcoal", "#2D3748", (79, 62, 43, 45), "Neutral", "Body text, text on orange"),
    ("grey", "Grey", "#6B7280", (58, 47, 38, 3), "Neutral", "Secondary text, the tagline"),
    ("light-grey", "Light Grey", "#E5E7EB", (11, 7, 6, 0), "Neutral", "Lines, light surfaces"),
    ("green", "Dispatched / In progress", "#16A34A", (78, 0, 85, 0), "Status", "Status only"),
    ("pending", "Pending", "#F69E0B", (0, 43, 100, 0), "Status", "Status only"),
    ("red", "Alert / Damaged", "#DC2626", (0, 84, 81, 0), "Status", "Status only"),
]
HEX = {k: h for k, _, h, *_ in PALETTE}
NAVY, ORANGE, GREY, LIGHT, WHITE, BLACK = HEX["navy"], HEX["orange"], HEX["grey"], HEX["light-grey"], "#FFFFFF", "#000000"
NAVY_700, BG = "#0B2748", "#F5F7FA"

TAGLINE = "Built on trust. Defined by solutions."
NAME_MEANING = "Yaan is Sanskrit for vehicle, vessel or journey. Ex stands for express."
CONTACT = {"email": "contact@yaanex.in", "phone": "+91 98803 88267", "web": "yaanex.in"}

# Colour versions of the logo: cube, orbit, wordmark "Yaan", wordmark "Ex", tagline, icon master file.
VERSIONS = {
    "full-colour": dict(cube=NAVY, orbit=ORANGE, yaan=NAVY, ex=ORANGE, tag=GREY, icon="icon-colour.svg", bg=WHITE),
    "reversed": dict(cube=WHITE, orbit=ORANGE, yaan=WHITE, ex=ORANGE, tag=LIGHT, icon="icon-reversed.svg", bg=NAVY),
    "navy": dict(cube=NAVY, orbit=NAVY, yaan=NAVY, ex=NAVY, tag=NAVY, icon="icon-mono.svg", bg=WHITE),
    "white": dict(cube=WHITE, orbit=WHITE, yaan=WHITE, ex=WHITE, tag=WHITE, icon="icon-mono.svg", bg=NAVY),
    "black": dict(cube=BLACK, orbit=BLACK, yaan=BLACK, ex=BLACK, tag=BLACK, icon="icon-mono.svg", bg=WHITE),
}


def ensure_fonts():
    fonts = Path("/root/.fonts")
    if not (fonts / "Montserrat-Bold.otf").exists():
        fonts.mkdir(parents=True, exist_ok=True)
        for f in (ROOT / "source" / "fonts").glob("*.otf"):
            shutil.copy(f, fonts)
        subprocess.run(["fc-cache", "-f"], check=True, capture_output=True)


def parse(name):
    """(viewBox x, y, w, h), [(fill, d)] of a master SVG."""
    text = (MASTER / name).read_text()
    vb = tuple(map(float, re.search(r'viewBox="([^"]+)"', text).group(1).split()))
    return vb, re.findall(r'<path fill="([^"]+)" d="([^"]+)"/>', text)


_TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
_ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}


def transform_path(d, s, tx, ty):
    """Path data under x' = s*x + tx, y' = s*y + ty (uniform scale + translate), so no transform attribute is needed."""
    toks = _TOKEN.findall(d)
    out, i, cmd = [], 0, None
    fmt = lambda v: f"{v:.3f}".rstrip("0").rstrip(".") if "." in f"{v:.3f}" else f"{v:.3f}"
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            if not out and cmd == "m":
                cmd = "M"  # a leading relative moveto is absolute (it is relative to the origin)
            i += 1
            out.append(cmd)
            if cmd in "Zz":
                continue
        elif cmd is None:
            raise ValueError("path data must start with a command")
        up, rel = cmd.upper(), cmd.islower()
        n = _ARGS[up]
        a = [float(t) for t in toks[i:i + n]]
        i += n
        if up == "A":
            a = [a[0] * s, a[1] * s, a[2], a[3], a[4], a[5] * s + (0 if rel else tx), a[6] * s + (0 if rel else ty)]
            out.append(" ".join(fmt(v) if k not in (3, 4) else str(int(v)) for k, v in enumerate(a)))
        elif up == "H":
            out.append(fmt(a[0] * s + (0 if rel else tx)))
        elif up == "V":
            out.append(fmt(a[0] * s + (0 if rel else ty)))
        else:
            out.append(" ".join(fmt(v * s + (0 if rel else (tx if k % 2 == 0 else ty))) for k, v in enumerate(a)))
        if up == "M":
            cmd = "l" if rel else "L"  # implicit lineto after the first moveto pair
    return " ".join(out)


def place(name, fills, x, y, h=None, w=None):
    """A master placed with its viewBox top-left at (x, y), scaled to height h or width w, recoloured with fills
    (one colour per path, in order). Returns (svg of flat paths, (x, y, w, h))."""
    (vx, vy, vw, vh), parts = parse(name)
    s = h / vh if h is not None else w / vw
    body = "".join(f'<path fill="{f}" d="{transform_path(d, s, x - vx * s, y - vy * s)}"/>' for f, (_, d) in zip(fills, parts))
    return body, (x, y, vw * s, vh * s)


def aspect(name):
    (_, _, vw, vh), _ = parse(name)
    return vw / vh


def doc(body, w, h, x=0.0, y=0.0, unit=None):
    size = f' width="{w}{unit}" height="{h}{unit}"' if unit else f' width="{w:.2f}" height="{h:.2f}"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}"{size}>'
            f"{body}</svg>\n")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def inkscape(args):
    subprocess.run(["inkscape", *map(str, args)], check=True, capture_output=True)


def bake(src, out):
    """Apply group transforms to the path data (Inkscape ungroup with optimised transforms), plain SVG out."""
    inkscape([src, f"--actions=select-all;selection-ungroup;select-all;selection-ungroup;"
                   f"export-filename:{out};export-plain-svg;export-do"])
    text = Path(out).read_text()
    text = re.sub(r"<metadata.*?</metadata>", "", text, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r'\s(id|inkscape:[a-z-]+|sodipodi:[a-z-]+)="[^"]*"', "", text)
    Path(out).write_text(text)


def outline_text(src, out):
    """Live text to paths, plain SVG (for delivered artwork)."""
    inkscape([src, "--export-text-to-path", "--export-plain-svg", f"--export-filename={out}"])


def png(src, out, width=None, height=None, background=None):
    args = [src, "--export-type=png", f"--export-filename={out}"]
    if width:
        args.append(f"--export-width={width}")
    if height:
        args.append(f"--export-height={height}")
    if background:
        args += [f"--export-background={background}", "--export-background-opacity=1"]
    inkscape(args)


def pdf(src, out):
    inkscape([src, "--export-type=pdf", "--export-text-to-path", f"--export-filename={out}"])


def parallel(jobs, workers=4):
    """Run (fn, *args) jobs in parallel (Inkscape is single-threaded; 4 at a time is the sweet spot here)."""
    with ThreadPoolExecutor(workers) as ex:
        for f in [ex.submit(fn, *a) for fn, *a in jobs]:
            f.result()


def lum(hexcol):
    h = hexcol.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = out
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def rgb(hexcol):
    h = hexcol.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size, fill, weight=400, family="Inter", anchor="start", spacing=0):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}>{esc(s)}</text>')


def shards(x, y, h, fill_a=NAVY_700, fill_b=ORANGE, skew=0.42, wa=0.55, gap=0.08, wb=0.22):
    """The brand's diagonal shards: a wide navy bar and a narrow orange bar, leaning right. Height h, origin at
    the bottom-left of the wide bar."""
    d = h * skew
    a = [(x, y + h), (x + d, y), (x + d + h * wa, y), (x + h * wa, y + h)]
    xb = x + h * (wa + gap)
    b = [(xb, y + h), (xb + d, y), (xb + d + h * wb, y), (xb + h * wb, y + h)]
    poly = lambda pts, f: f'<path fill="{f}" d="M{" L".join(f"{px:.2f} {py:.2f}" for px, py in pts)}Z"/>'
    return poly(a, fill_a) + poly(b, fill_b)
