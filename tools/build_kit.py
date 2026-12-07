#!/usr/bin/env python3
"""Generate the whole brand kit in dist/ from source/master/ (run inside the yaanex-brand-tools container).

    python3 tools/build_master.py && python3 tools/build_kit.py && python3 tools/build_guidelines.py && python3 tools/check_kit.py

Sections: logos (lock-ups x colour versions x SVG/PNG/PDF), icons, colour, type, social, stationery.
Delivered logo, icon and social SVGs are outlined paths only. Stationery SVGs keep live text on purpose so
names and details can be edited (install Montserrat and Inter from dist/type/fonts first); their PDFs are outlined.
"""
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kitlib import (BG, BUILD, CONTACT, DIST, GREY, HEX, LIGHT, NAVY, NAVY_700, ORANGE, PALETTE,  # noqa: E402
                    ROOT, TAGLINE, VERSIONS, WHITE, aspect, contrast, doc, ensure_fonts, outline_text, parallel,
                    pdf, place, png, rgb, shards, text, transform_path, write)

LOCKUPS = ["horizontal", "horizontal-tagline", "stacked", "stacked-tagline", "icon", "wordmark"]
PNG_WIDTHS = (512, 1024, 2048)

# Lock-up proportions (see the yaanex-brand-kit skill).
WM_H = 0.46  # horizontal: wordmark height / icon height
GAP_H = 0.16  # horizontal: icon-to-wordmark gap / icon height
TAG_GAP = 0.24  # wordmark-to-tagline gap / wordmark height (tagline width = wordmark width)
STACK_ICON_W = 0.62  # stacked: icon width / wordmark width
STACK_GAP = 0.14  # stacked: icon-to-wordmark gap / icon height
STACKED_AVATAR_SIZES = (400, 640, 800, 1080)  # 640 = WhatsApp Business


def lockup(kind, version):
    """(svg body, width, height) of a lock-up with its top-left at (0, 0)."""
    V = VERSIONS[version]
    ic, wm, tg = V["icon"], "wordmark.svg", "tagline.svg"
    icf, wmf, tgf = (V["cube"], V["orbit"], V["orbit"]), (V["yaan"], V["ex"]), (V["tag"],)
    if kind == "icon":
        g, (_, _, w, h) = place(ic, icf, 0, 0, h=100)
        return g, w, h
    if kind == "wordmark":
        g, (_, _, w, h) = place(wm, wmf, 0, 0, h=50)
        return g, w, h
    tagline = kind.endswith("-tagline")
    if kind.startswith("horizontal"):
        H = 100.0
        g_icon, (_, _, iw, _) = place(ic, icf, 0, 0, h=H)
        wm_h = H * WM_H
        wm_w = wm_h * aspect(wm)
        tag_h = wm_w / aspect(tg) if tagline else 0
        block = wm_h + (wm_h * TAG_GAP + tag_h if tagline else 0)
        top, x = (H - block) / 2, iw + GAP_H * H
        out = g_icon + place(wm, wmf, x, top, h=wm_h)[0]
        if tagline:
            out += place(tg, tgf, x, top + wm_h * (1 + TAG_GAP), w=wm_w)[0]
        return out, x + wm_w, H
    wm_w = 300.0
    wm_h = wm_w / aspect(wm)
    icon_w = wm_w * STACK_ICON_W
    icon_h = icon_w / aspect(ic)
    out = place(ic, icf, (wm_w - icon_w) / 2, 0, w=icon_w)[0]
    wy = icon_h * (1 + STACK_GAP)
    out += place(wm, wmf, 0, wy, h=wm_h)[0]
    h = wy + wm_h
    if tagline:
        ty = wy + wm_h * (1 + TAG_GAP)
        out += place(tg, tgf, 0, ty, w=wm_w)[0]
        h = ty + wm_w / aspect(tg)
    return out, wm_w, h


def placed(kind, version, x, y, w=None, h=None):
    """A lock-up scaled into a template at (x, y), by width or height."""
    body, lw, lh = lockup(kind, version)
    s = w / lw if w else h / lh
    return f'<g transform="translate({x:.3f} {y:.3f}) scale({s:.6f})">{body}</g>', lw * s, lh * s


def size_of(kind, version, w=None, h=None):
    _, lw, lh = lockup(kind, version)
    s = w / lw if w else h / lh
    return lw * s, lh * s


# ---------------------------------------------------------------- logos
def logos():
    jobs, n = [], 0
    for kind in LOCKUPS:
        for version in VERSIONS:
            body, w, h = lockup(kind, version)
            folder = DIST / "logo" / kind / version
            name = f"yaanex-{kind}-{version}"
            raw = write(BUILD / "logo" / f"{name}.svg", doc(body, w, h))
            out = folder / f"{name}.svg"
            folder.mkdir(parents=True, exist_ok=True)
            shutil.copy(raw, out)
            for pw in PNG_WIDTHS:
                jobs.append((png, out, folder / f"{name}-{pw}.png", pw))
            jobs.append((pdf, out, folder / f"{name}.pdf"))
            n += 1
    parallel(jobs)
    print(f"logos: {n} SVG, {len(jobs)} PNG/PDF exports")


# ---------------------------------------------------------------- icons
def square_icon(version, size, bg=None, scale=1.0, radius=0):
    """Square artboard of `size` with the icon centred at `scale` of the width."""
    V = VERSIONS[version]
    iw = size * scale
    ih = iw / aspect(V["icon"])
    g, _ = place(V["icon"], (V["cube"], V["orbit"], V["orbit"]), (size - iw) / 2, (size - ih) / 2, w=iw)
    back = f'<rect width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>' if bg else ""
    return doc(back + g, size, size)


def square_lockup(kind, version, size, bg, fit=0.9):
    """Square profile picture: the lock-up centred and scaled so its bounding-box diagonal is `fit` of the side,
    which keeps it whole when a platform crops the square to a circle."""
    body, lw, lh = lockup(kind, version)
    s = fit * size / (lw**2 + lh**2) ** 0.5
    tx, ty = (size - lw * s) / 2, (size - lh * s) / 2
    flat = re.sub(r' d="([^"]+)"', lambda m: f' d="{transform_path(m.group(1), s, tx, ty)}"', body)
    return doc(f'<rect width="{size}" height="{size}" fill="{bg}"/>' + flat, size, size)


def ico(pngs, out):
    """Windows .ico with PNG payloads (supported since Vista; all browsers)."""
    data = [p.read_bytes() for p in pngs]
    head = struct.pack("<HHH", 0, 1, len(data))
    offset = 6 + 16 * len(data)
    entries = b""
    for p, d in zip(pngs, data):
        w, h = struct.unpack(">II", d[16:24])
        entries += struct.pack("<BBBBHHII", w % 256, h % 256, 0, 0, 1, 32, len(d), offset)
        offset += len(d)
    out.write_bytes(head + entries + b"".join(data))


def icons():
    d = DIST / "icons"
    d.mkdir(parents=True, exist_ok=True)
    fav = BUILD / "icons" / "favicon-raw.svg"
    write(fav, square_icon("full-colour", 64, scale=1.0))
    svg = fav.read_text()
    svg = svg.replace(f'fill="{NAVY}"', 'class="c" fill="#0F3460"', 1).replace(
        ">", '><style>@media (prefers-color-scheme: dark){.c{fill:#FFFFFF}}</style>', 1)
    (d / "favicon.svg").write_text(svg)
    jobs = [(png, fav, d / f"favicon-{s}.png", s) for s in (16, 32, 48)]
    tile = write(BUILD / "icons" / "tile.svg", square_icon("reversed", 512, bg=NAVY, scale=0.72))
    mask = write(BUILD / "icons" / "maskable.svg", square_icon("reversed", 512, bg=NAVY, scale=0.6))
    jobs += [(png, tile, d / "apple-touch-icon.png", 180), (png, tile, d / "android-chrome-192.png", 192),
             (png, tile, d / "android-chrome-512.png", 512), (png, mask, d / "maskable-512.png", 512)]
    shutil.copy(tile, d / "app-icon.svg")
    parallel(jobs)
    ico([d / f"favicon-{s}.png" for s in (16, 32, 48)], d / "favicon.ico")
    manifest = {
        "name": "YaanEx", "short_name": "YaanEx", "theme_color": NAVY, "background_color": WHITE, "display": "standalone",
        "icons": [{"src": "/android-chrome-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/android-chrome-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
    }
    write(d / "site.webmanifest", json.dumps(manifest, indent=2) + "\n")
    write(d / "head-snippet.html", "\n".join([
        '<link rel="icon" href="/favicon.ico" sizes="48x48">',
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
        '<link rel="manifest" href="/site.webmanifest">',
        f'<meta name="theme-color" content="{NAVY}">', ""]))
    print("icons: favicon svg/ico/png, app icons, manifest")


# ---------------------------------------------------------------- colour
SEMANTIC = {
    "light": {"text.primary": "{primitive.color.charcoal}", "text.secondary": "{primitive.color.grey}",
              "text.tertiary": "{primitive.color.grey}", "text.link": "{primitive.color.navy}",
              "text.on-action": "#FFFFFF", "action.primary": "{primitive.color.navy}",
              "action.cta": "{primitive.color.orange}", "text.on-cta": "{primitive.color.charcoal}",
              "surface.page": BG, "surface.card": "#FFFFFF", "surface.raised": "#FAFBFC",
              "border.default": "{primitive.color.light-grey}", "border.strong": "{primitive.color.grey}"},
    "dark": {"text.primary": "#E6EBF3", "text.secondary": "#9DAAC0", "text.tertiary": "#9DAAC0", "text.link": "#8EBBF2",
             "text.on-action": "#0A1424", "action.primary": "#8EBBF2", "action.cta": "#FF8A1F", "text.on-cta": "#1B0F02",
             "surface.page": "#0A1424", "surface.card": "#101D33", "surface.raised": "#13233D",
             "border.default": "#22385A", "border.strong": "#7184A3"},
}


def _nest(flat):
    out = {}
    for path, val in flat.items():
        node = out
        *parents, leaf = path.split(".")
        for p in parents:
            node = node.setdefault(p, {})
        node[leaf] = {"$type": "color", "$value": val}
    return out


def resolve(val):
    return HEX[val.split(".")[-1][:-1]] if val.startswith("{") else val


PAIRS = [  # foreground, background, minimum, use
    (NAVY, WHITE, 4.5, "Navy text / logo on white"),
    (WHITE, NAVY, 4.5, "White text / reversed logo on navy"),
    (ORANGE, NAVY, 3.0, "Orange orbit / large text on navy"),
    (HEX["charcoal"], ORANGE, 4.5, "Charcoal text on orange (CTA)"),
    (NAVY, ORANGE, 3.0, "Navy on orange (large text, icons)"),
    (ORANGE, WHITE, None, "Orange on white: logo and decoration only, never text"),
    (HEX["charcoal"], WHITE, 4.5, "Body text on white"),
    (GREY, WHITE, 4.5, "Tagline / secondary text on white"),
    (LIGHT, NAVY, 4.5, "Reversed tagline on navy"),
]


def colour():
    d = DIST / "colour"
    d.mkdir(parents=True, exist_ok=True)
    tokens = {
        "$description": "YaanEx brand colours (DTCG). RGB/hex are exact; CMYK is a guide only: proof print jobs.",
        "primitive": {"color": {k: {"$type": "color", "$value": h, "$description": f"{name}. {use}",
                                    "$extensions": {"yaanex": {"rgb": list(rgb(h)), "cmykGuide": list(cmyk), "group": grp}}}
                                for k, name, h, cmyk, grp, use in PALETTE}},
        "semantic": _nest(SEMANTIC["light"]),
        "dark": _nest(SEMANTIC["dark"]),
    }
    write(d / "palette.json", json.dumps(tokens, indent=2) + "\n")
    css = [":root {"] + [f"  --yx-{k}: {h};" for k, _, h, *_ in PALETTE]
    css += [f"  --{p.replace('.', '-')}: {('var(--yx-' + v.split('.')[-1][:-1] + ')') if v.startswith('{') else v};"
            for p, v in SEMANTIC["light"].items()] + ["}", "@media (prefers-color-scheme: dark) {", "  :root:not([data-theme=\"light\"]) {"]
    css += [f"    --{p.replace('.', '-')}: {v};" for p, v in SEMANTIC["dark"].items()] + ["  }", "}", ":root[data-theme=\"dark\"] {"]
    css += [f"  --{p.replace('.', '-')}: {v};" for p, v in SEMANTIC["dark"].items()] + ["}", ""]
    write(d / "tokens.css", "\n".join(css))
    write(d / "palette.gpl", "GIMP Palette\nName: YaanEx\nColumns: 5\n#\n" + "".join(
        f"{r:3d} {g:3d} {b:3d}\t{name}\n" for _, name, h, *_ in PALETTE for r, g, b in [rgb(h)]))
    blocks = b""
    for _, name, h, *_ in PALETTE:
        n = (name + "\0").encode("utf-16-be")
        body = struct.pack(">H", len(name) + 1) + n + b"RGB " + struct.pack(">fff", *(c / 255 for c in rgb(h))) + struct.pack(">H", 2)
        blocks += struct.pack(">HI", 1, len(body)) + body
    (d / "palette.ase").write_bytes(b"ASEF" + struct.pack(">HHI", 1, 0, len(PALETTE)) + blocks)
    swatch_sheet(d)
    print("colour: palette.json, tokens.css, palette.gpl, palette.ase, swatch sheet")


def swatch_sheet(d):
    W, H = 1600, 1180
    out = [f'<rect width="{W}" height="{H}" fill="{WHITE}"/>', text(60, 90, "YaanEx colours", 44, NAVY, 700, "Montserrat"),
           text(60, 128, "Hex and RGB are exact. CMYK is a guide only: proof every print job with the printer.", 20, GREY)]
    x, y = 60, 180
    for i, (k, name, h, cmyk, grp, use) in enumerate(PALETTE):
        cx, cy = 60 + (i % 5) * 302, 180 + (i // 5) * 330
        edge = f' stroke="{LIGHT}" stroke-width="2"' if h in (LIGHT, WHITE) else ""
        out += [f'<rect x="{cx}" y="{cy}" width="270" height="150" rx="14" fill="{h}"{edge}/>',
                text(cx, cy + 186, name, 21, NAVY, 600, "Montserrat"),
                text(cx, cy + 214, f"HEX {h}", 18, HEX["charcoal"], 500),
                text(cx, cy + 240, "RGB " + ", ".join(map(str, rgb(h))), 18, HEX["charcoal"], 500),
                text(cx, cy + 266, "CMYK " + ", ".join(map(str, cmyk)) + " (guide)", 18, GREY),
                text(cx, cy + 292, grp, 16, GREY, 600, spacing=1.5)]
    y = 860
    out.append(text(60, y, "Contrast (WCAG 2.2)", 28, NAVY, 700, "Montserrat"))
    for i, (fg, bg, need, label) in enumerate(PAIRS):
        r = contrast(fg, bg)
        cx, cy = 60 + (i % 3) * 500, y + 30 + (i // 3) * 90
        verdict = (f"{r:.2f} : 1   logo only (WCAG exempts logotypes)" if need is None
                   else f"{r:.2f} : 1   {'pass' if r >= need else 'FAIL'} (needs {need})")
        ok = need is None or r >= need
        out += [f'<rect x="{cx}" y="{cy}" width="70" height="70" rx="10" fill="{bg}" stroke="{LIGHT}" stroke-width="2"/>',
                text(cx + 35, cy + 47, "Aa", 26, fg, 700, "Montserrat", "middle"),
                text(cx + 86, cy + 30, label, 17, HEX["charcoal"], 500),
                text(cx + 86, cy + 56, verdict, 17, NAVY if ok else HEX["red"], 600)]
    raw = write(BUILD / "colour" / "swatches.svg", doc("".join(out), W, H))
    outline_text(raw, d / "swatches.svg")
    parallel([(png, d / "swatches.svg", d / "swatches.png", W), (pdf, d / "swatches.svg", d / "swatches.pdf")])


# ---------------------------------------------------------------- type
def typeface():
    d = DIST / "type"
    (d / "fonts").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "source" / "fonts").glob("*.otf"):
        shutil.copy(f, d / "fonts" / f.name)
    for f in (ROOT / "source" / "fonts" / "licenses").glob("*.txt"):
        shutil.copy(f, d / "fonts" / f.name)
    W, H = 1600, 1000
    rows = [("H1", "Montserrat", 700, 48, "Moving India forward"), ("H2", "Montserrat", 600, 32, "Built on trust."),
            ("H3", "Montserrat", 600, 24, "Defined by solutions."), ("Body", "Inter", 400, 16, "A dependable logistics partner across India."),
            ("Caption", "Inter", 500, 14, "People, spaces, solutions."), ("Data", "Inter", 500, 14, "INV-2627-0786    \u20b9 12,450")]
    out = [f'<rect width="{W}" height="{H}" fill="{WHITE}"/>', text(60, 90, "YaanEx typography", 44, NAVY, 700, "Montserrat"),
           text(60, 130, "Montserrat for headings and the wordmark. Inter for body text, UI and data. Both are free (SIL Open Font Licence).", 20, GREY),
           text(60, 250, "Montserrat", 96, NAVY, 700, "Montserrat"), text(60, 290, "Geometric. Confident. Modern.", 22, GREY),
           text(820, 250, "Inter", 96, NAVY, 600, "Inter"), text(820, 290, "Readable. Versatile. Dependable.", 22, GREY)]
    y = 380
    for label, fam, wt, size, sample in rows:
        lh = {48: 56, 32: 40, 24: 32, 16: 24, 14: 20}[size]
        out += [text(60, y, label, 20, ORANGE, 700), text(200, y, f"{fam} {wt} \u00b7 {size}/{lh}", 18, GREY),
                text(520, y, sample, size * 1.6, NAVY if fam == "Montserrat" else HEX["charcoal"], wt, fam)]
        y += 100
    raw = write(BUILD / "type" / "type-scale.svg", doc("".join(out), W, H))
    outline_text(raw, d / "type-scale.svg")
    parallel([(png, d / "type-scale.svg", d / "type-scale.png", W), (pdf, d / "type-scale.svg", d / "type-scale.pdf")])
    print("type: fonts + licences, type scale sheet")


# ---------------------------------------------------------------- social
def banner(W, H, safe=None, bg=NAVY):
    """Navy banner: reversed logo with tagline in the safe area, shards on the right."""
    sx, sy, sw, sh = safe or (0, 0, W, H)
    logo_w = min(sw * 0.55, sh * 0.62 * 4.4)
    lw, lh = size_of("horizontal-tagline", "reversed", w=logo_w)
    lx, ly = sx + sw * 0.08, sy + (sh - lh) / 2
    logo, _, _ = placed("horizontal-tagline", "reversed", lx, ly, w=logo_w)
    out = [f'<rect width="{W}" height="{H}" fill="{bg}"/>', shards(W - H * 0.95, 0, H), logo]
    return out


def social():
    d = DIST / "social"
    jobs = []
    specs = {
        "linkedin-cover-1584x396": (1584, 396, None), "linkedin-company-cover-1128x191": (1128, 191, None),
        "x-header-1500x500": (1500, 500, (0, 0, 1500, 500)), "facebook-cover-1640x624": (1640, 624, (220, 0, 1200, 624)),
        "youtube-banner-2560x1440": (2560, 1440, (507, 508, 1546, 423)),
    }
    for name, (W, H, safe) in specs.items():
        raw = write(BUILD / "social" / f"{name}.svg", doc("".join(banner(W, H, safe)), W, H))
        jobs.append((raw, d / f"{name}.svg", d / f"{name}.png", W))
    W, H = 1200, 630
    logo, lw, lh = placed("horizontal-tagline", "reversed", 80, 170, w=620)
    og = [f'<rect width="{W}" height="{H}" fill="{NAVY}"/>', shards(W - 560, 0, H),
          logo,
          text(80, 430, "3PL warehousing and fulfilment across India", 34, WHITE, 600, "Montserrat"),
          text(80, 478, "Mumbai \u00b7 Bengaluru \u00b7 Chennai \u00b7 Hyderabad", 24, LIGHT, 500),
          text(80, 560, CONTACT["web"], 26, ORANGE, 700, "Montserrat")]
    raw = write(BUILD / "social" / "og-image-1200x630.svg", doc("".join(og), W, H))
    jobs.append((raw, d / "og-image-1200x630.svg", d / "og-image-1200x630.png", W))
    for version, bg, tag in (("full-colour", WHITE, "light"), ("reversed", NAVY, "navy")):
        for size in (400, 800):
            raw = write(BUILD / "social" / f"avatar-{tag}-{size}.svg", square_icon(version, size, bg=bg, scale=0.72))
            jobs.append((raw, d / f"avatar-{tag}-{size}.svg", d / f"avatar-{tag}-{size}.png", size))
    raw = write(BUILD / "social" / "whatsapp-640.svg", square_icon("reversed", 640, bg=NAVY, scale=0.66))
    jobs.append((raw, d / "whatsapp-profile-640.svg", d / "whatsapp-profile-640.png", 640))
    for version, bg, tag in (("full-colour", WHITE, "light"), ("reversed", NAVY, "navy")):
        for size in STACKED_AVATAR_SIZES:
            name = f"avatar-stacked-{tag}-{size}"
            raw = write(BUILD / "social" / f"{name}.svg", square_lockup("stacked", version, size, bg))
            jobs.append((raw, d / f"{name}.svg", d / f"{name}.png", size))
    d.mkdir(parents=True, exist_ok=True)
    parallel([(outline_text, r, s) for r, s, _, _ in jobs])
    parallel([(png, s, p, w) for _, s, p, w in jobs])
    print(f"social: {len(jobs)} images")


# ---------------------------------------------------------------- stationery
def mm_doc(body, w, h):
    return doc(body, w, h, unit="mm")


def stationery():
    d = DIST / "stationery"
    d.mkdir(parents=True, exist_ok=True)
    out = []
    # Business card: 85 x 55 mm trim, 3 mm bleed on every side (91 x 61 mm artboard).
    B = 3
    logo, lw, lh = placed("horizontal", "full-colour", B + 6, B + 6.5, w=36)
    front = [f'<rect width="91" height="61" fill="{WHITE}"/>', logo,
             shards(91 - 24, 0, 61, NAVY, ORANGE, skew=0.3, wa=0.18, gap=0.05, wb=0.07),
             text(B + 6, B + 30, "Your Name", 3.6, NAVY, 600, "Montserrat"),
             text(B + 6, B + 34.6, "Designation", 2.6, GREY, 400),
             text(B + 6, B + 42.5, CONTACT["phone"], 2.5, HEX["charcoal"], 500),
             text(B + 6, B + 46.2, CONTACT["email"], 2.5, HEX["charcoal"], 500),
             text(B + 6, B + 49.9, CONTACT["web"], 2.5, ORANGE, 700, "Montserrat")]
    lwb, lhb = size_of("stacked-tagline", "reversed", w=38)
    logo_b, _, _ = placed("stacked-tagline", "reversed", (91 - lwb) / 2, (61 - lhb) / 2 - 2, w=38)
    back = [f'<rect width="91" height="61" fill="{NAVY}"/>', shards(91 - 30, 61 - 24, 24, NAVY_700, ORANGE), logo_b]
    out += [("business-card-front", mm_doc("".join(front), 91, 61)), ("business-card-back", mm_doc("".join(back), 91, 61))]
    # Letterhead A4.
    logo, lw, lh = placed("horizontal-tagline", "full-colour", 18, 16, w=62)
    foot = f"YaanEx Pvt. Ltd.  \u00b7  {CONTACT['email']}  \u00b7  {CONTACT['phone']}  \u00b7  {CONTACT['web']}"
    letter = [f'<rect width="210" height="297" fill="{WHITE}"/>', logo, shards(210 - 34, 0, 30, NAVY, ORANGE),
              f'<rect x="18" y="276" width="174" height="0.4" fill="{LIGHT}"/>', text(18, 283, foot, 2.9, GREY, 500),
              text(18, 288, "Registered office: address line, city, PIN  \u00b7  GSTIN: 00XXXXX0000X0Z0", 2.6, GREY, 400),
              text(18, 60, "Date", 3.2, GREY, 500), text(18, 72, "To,", 3.4, HEX["charcoal"], 400),
              text(18, 78, "Recipient name, company, address", 3.4, HEX["charcoal"], 400)]
    out.append(("letterhead-a4", mm_doc("".join(letter), 210, 297)))
    # Invoice header (A4 width).
    logo, lw, lh = placed("horizontal", "full-colour", 14, 11, w=50)
    inv = [f'<rect width="210" height="44" fill="{WHITE}"/>', logo, text(196, 20, "TAX INVOICE", 7, NAVY, 700, "Montserrat", "end"),
           text(196, 27, "Invoice no.  YE-BLR1-INV-2627-0001", 3, HEX["charcoal"], 500, anchor="end"),
           text(196, 32, "GSTIN  00XXXXX0000X0Z0", 3, GREY, 500, anchor="end"), f'<rect y="41" width="210" height="3" fill="{ORANGE}"/>',
           f'<rect y="41" width="70" height="3" fill="{NAVY}"/>']
    out.append(("invoice-header", mm_doc("".join(inv), 210, 44)))
    # Slides (16:9).
    logo, lw, lh = placed("horizontal", "reversed", 120, 110, w=420)
    title = [f'<rect width="1920" height="1080" fill="{NAVY}"/>', shards(1920 - 900, 0, 1080), logo,
             text(120, 560, "Presentation title", 96, WHITE, 700, "Montserrat"),
             text(120, 640, "Subtitle or the name of the meeting", 40, LIGHT, 500),
             text(120, 960, f"{TAGLINE}  \u00b7  {CONTACT['web']}", 28, ORANGE, 600, "Montserrat")]
    logo2, _, _ = placed("horizontal", "full-colour", 1600, 960, w=220)
    section = [f'<rect width="1920" height="1080" fill="{WHITE}"/>', f'<rect x="120" y="420" width="16" height="240" fill="{ORANGE}"/>',
               text(170, 500, "01", 56, ORANGE, 700, "Montserrat"), text(170, 610, "Section title", 110, NAVY, 700, "Montserrat"),
               logo2, shards(1920 - 300, 0, 260, NAVY, ORANGE)]
    out += [("slide-title", doc("".join(title), 1920, 1080)), ("slide-section", doc("".join(section), 1920, 1080))]
    jobs = []
    for name, svg in out:
        editable = write(d / f"{name}.svg", svg)
        jobs.append((pdf, editable, d / f"{name}.pdf"))
        if name.startswith(("slide", "invoice")):
            jobs.append((png, editable, d / f"{name}.png", 1920 if name.startswith("slide") else 2480))
    parallel(jobs)
    email_signature(d)
    print(f"stationery: {len(out)} templates + email signature")


def email_signature(d):
    raw = write(BUILD / "stationery" / "sig-logo.svg", doc(lockup("horizontal", "full-colour")[0], *lockup("horizontal", "full-colour")[1:]))
    png(raw, d / "email-signature-logo.png", 600)
    html = f"""<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><title>YaanEx email signature</title></head>
<body style="margin:0;padding:24px;font-family:Arial,Helvetica,sans-serif;">
<table cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;font-family:Arial,Helvetica,sans-serif;">
  <tr><td style="padding:0 0 10px 0;"><img src="https://yaanex.in/assets/brand/email-signature-logo.png" width="200" height="{200 / lockup('horizontal', 'full-colour')[1] * 100:.0f}" alt="YaanEx" style="display:block;border:0;"></td></tr>
  <tr><td style="font-size:15px;font-weight:bold;color:{NAVY};padding:0;">Your Name</td></tr>
  <tr><td style="font-size:13px;color:{GREY};padding:2px 0 8px 0;">Designation, YaanEx Pvt. Ltd.</td></tr>
  <tr><td style="font-size:13px;color:#2D3748;padding:0;">{CONTACT['phone']} &nbsp;|&nbsp; <a href="mailto:{CONTACT['email']}" style="color:{NAVY};text-decoration:none;">{CONTACT['email']}</a> &nbsp;|&nbsp; <a href="https://{CONTACT['web']}" style="color:{ORANGE};font-weight:bold;text-decoration:none;">{CONTACT['web']}</a></td></tr>
  <tr><td style="font-size:12px;color:{GREY};padding:8px 0 0 0;border-top:2px solid {ORANGE};">{TAGLINE}</td></tr>
</table>
</body></html>
"""
    write(d / "email-signature.html", html)


def main():
    ensure_fonts()
    if DIST.exists():
        shutil.rmtree(DIST)
    BUILD.mkdir(parents=True, exist_ok=True)
    for step in (logos, icons, colour, typeface, social, stationery):
        step()


if __name__ == "__main__":
    main()
