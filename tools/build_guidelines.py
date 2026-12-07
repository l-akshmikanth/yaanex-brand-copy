#!/usr/bin/env python3
"""Brand guidelines: dist/guidelines/YaanEx-Brand-Guidelines.pdf (A4 landscape pages) and index.html (web version).

Run after build_kit.py, inside the yaanex-brand-tools container:  python3 tools/build_guidelines.py
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_kit as K  # noqa: E402
from kitlib import (BUILD, CONTACT, DIST, GREY, HEX, LIGHT, NAME_MEANING, NAVY, NAVY_700, ORANGE, PALETTE, TAGLINE,  # noqa: E402
                    VERSIONS, WHITE, contrast, doc, ensure_fonts, esc, outline_text, parallel, pdf, png, rgb, shards,
                    text, write)

W, H = 1188, 840  # 4 units per mm on A4 landscape
CH = HEX["charcoal"]
R_RATIO = 54.6 / 70.8  # height of the wordmark's "r" / wordmark height (source/master/metrics.txt)
OUT = DIST / "guidelines"
PAGES = BUILD / "guidelines"


def page(body, n, title=None, dark=False):
    bg = NAVY if dark else WHITE
    head = [] if title is None else [
        text(60, 90, title, 34, WHITE if dark else NAVY, 700, "Montserrat"),
        f'<rect x="60" y="106" width="56" height="5" fill="{ORANGE}"/>']
    foot = [text(60, H - 34, "YaanEx brand guidelines", 13, LIGHT if dark else GREY, 500),
            text(W - 60, H - 34, f"{n:02d}", 13, LIGHT if dark else GREY, 600, anchor="end")]
    return doc(f'<rect width="{W}" height="{H}" fill="{bg}"/>' + "".join(head) + body + "".join(foot), W, H).replace(
        f'width="{W:.2f}" height="{H:.2f}"', 'width="297mm" height="210mm"', 1)


def lines(x, y, rows, size=17, fill=CH, weight=400, lh=1.55, family="Inter"):
    return "".join(text(x, y + i * size * lh, r, size, fill, weight, family) for i, r in enumerate(rows))


def embed(svg_file, x, y, w, max_h=None):
    s = Path(svg_file).read_text()
    vb = list(map(float, re.search(r'viewBox="([^"]+)"', s).group(1).split()))
    inner = re.search(r"<svg[^>]*>(.*)</svg>", s, re.S).group(1)
    sc = w / vb[2]
    if max_h and vb[3] * sc > max_h:
        sc = max_h / vb[3]
        x += (w - vb[2] * sc) / 2
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({sc:.5f}) translate({-vb[0]:.2f} {-vb[1]:.2f})">{inner}</g>', vb[3] * sc


def tile(x, y, w, h, bg, kind, version, lw=None, label=None, ink=GREY, border=True):
    lw = lw or w * 0.62
    sw, sh = K.size_of(kind, version, w=lw)
    if sh > h * 0.62:
        sw, sh = K.size_of(kind, version, h=h * 0.62)
    g, _, _ = K.placed(kind, version, x + (w - sw) / 2, y + (h - sh) / 2 - (10 if label else 0), w=sw)
    edge = f' stroke="{LIGHT}" stroke-width="2"' if border and bg == WHITE else ""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{bg}"{edge}/>' + g
    if label:
        out += text(x + w / 2, y + h - 18, label, 14, ink, 600, anchor="middle")
    return out


def build_pages():
    pages = []
    # 1 Cover
    g, lw, lh = K.placed("horizontal-tagline", "reversed", 90, 300, w=560)
    pages.append(page(shards(W - 430, 0, H, skew=0.25, wa=0.22, gap=0.04, wb=0.09) + g + text(90, 520, "Brand guidelines", 44, WHITE, 700, "Montserrat")
                      + text(90, 560, "Version 2.0  \u00b7  December 2026", 18, LIGHT, 500), 1, dark=True))
    # 2 Our name and our mark
    icon, iw, ih = K.placed("icon", "full-colour", 650, 190, w=440)
    body = lines(60, 170, ["Yaan is Sanskrit for vehicle, vessel or journey.", "Ex stands for express."], 26, NAVY, 700, 1.4, "Montserrat")
    body += lines(60, 270, ["Together: getting your goods on their way, quickly.", "",
                            "The mark tells the same story:"], 18, CH)
    for i, (h_, t_) in enumerate((("The cube", "a parcel: the stock we store and move."),
                                  ("The Y between its faces", "YaanEx, cut into every box."),
                                  ("The orbit", "the journey: Yaan, the vehicle that carries it."),
                                  ("The dot on the orbit", "the parcel on its way: Ex, express."))):
        yy = 410 + i * 62
        body += f'<rect x="60" y="{yy - 20}" width="8" height="40" fill="{ORANGE if i % 2 else NAVY}"/>'
        body += text(84, yy - 2, h_, 18, NAVY, 700, "Montserrat") + text(84, yy + 22, t_, 16, CH)
    pages.append(page(body + icon, 2, "Our name and our mark"))
    # 3 Logo versions
    body = tile(60, 150, 520, 250, WHITE, "horizontal", "full-colour", label="Horizontal: first choice")
    body += tile(608, 150, 520, 250, WHITE, "horizontal-tagline", "full-colour", label="Horizontal with tagline")
    body += tile(60, 420, 250, 280, WHITE, "stacked", "full-colour", label="Stacked")
    body += tile(330, 420, 250, 280, WHITE, "stacked-tagline", "full-colour", label="Stacked with tagline")
    body += tile(608, 420, 250, 280, WHITE, "icon", "full-colour", lw=180, label="Icon")
    body += tile(878, 420, 250, 280, WHITE, "wordmark", "full-colour", lw=200, label="Wordmark")
    body += lines(60, 740, ["Use the horizontal logo wherever it fits. Use stacked in square or narrow spaces, the icon alone",
                            "for app icons, favicons and avatars, and the tagline versions only where the tagline stays readable."], 15, GREY)
    pages.append(page(body, 3, "Logo versions"))
    # 4 Clear space and minimum size
    lw_ = 600
    sw, sh = K.size_of("horizontal", "full-colour", w=lw_)
    wm_h = sh * K.WM_H
    r = wm_h * R_RATIO
    x0, y0 = 120, 230
    g, _, _ = K.placed("horizontal", "full-colour", x0, y0, w=lw_)
    body = f'<rect x="{x0 - r}" y="{y0 - r}" width="{sw + 2 * r}" height="{sh + 2 * r}" fill="#FFF1E5" stroke="{ORANGE}" stroke-width="2" stroke-dasharray="8 6"/>'
    body += f'<rect x="{x0}" y="{y0}" width="{sw}" height="{sh}" fill="{WHITE}"/>' + g
    for (cx, cy) in ((x0 - r, y0 - r), (x0 + sw, y0 - r), (x0 - r, y0 + sh), (x0 + sw, y0 + sh)):
        body += f'<rect x="{cx}" y="{cy}" width="{r}" height="{r}" fill="none" stroke="{ORANGE}" stroke-width="1.5"/>'
        body += text(cx + r / 2, cy + r / 2 + 7, "r", 20, ORANGE, 700, "Montserrat", "middle")
    body += lines(120, 520, ["Clear space: keep at least the height of the wordmark's \"r\" free on every side.",
                             "Nothing else (text, edges, other logos) may enter that space."], 17, CH)
    body += text(120, 620, "Minimum size", 20, NAVY, 700, "Montserrat")
    for i, (kind, mw, label) in enumerate((("horizontal", 120, "Horizontal: 120 px / 30 mm wide"),
                                           ("stacked", 72, "Stacked: 72 px / 18 mm wide"),
                                           ("icon", 32, "Icon: 32 px / 8 mm wide"))):
        gx = 120 + i * 330
        g2, _, h2 = K.placed(kind, "full-colour", gx, 650, w=mw)
        body += g2 + text(gx, 650 + h2 + 30, label, 15, CH, 500)
    pages.append(page(body, 4, "Clear space and minimum size"))
    # 5 Colour versions
    body = ""
    specs = (("full-colour", WHITE, "Full colour: white and light backgrounds"), ("reversed", NAVY, "Reversed: navy and dark backgrounds"),
             ("navy", WHITE, "Navy: one-colour print, embroidery"), ("white", NAVY, "White: on photos and dark colours"),
             ("black", WHITE, "Black: fax, stamps, newspapers"))
    for i, (v, bg, label) in enumerate(specs):
        x, y = 60 + (i % 3) * 360, 150 + (i // 3) * 300
        body += tile(x, y, 340, 270, bg, "stacked", v, lw=200, label=label, ink=LIGHT if bg == NAVY else GREY)
    body += lines(780, 520, ["Pick the version by the background, never the", "other way round. If the background is busy,",
                             "place the logo on a plain navy or white panel."], 16, CH)
    pages.append(page(body, 5, "Colour versions"))
    # 6 Don'ts
    def dont(x, y, label, inner, bg=WHITE):
        cross = (f'<circle cx="{x + 300}" cy="{y + 30}" r="16" fill="{HEX["red"]}"/>'
                 f'<path d="M{x + 293} {y + 23}l14 14m0 -14l-14 14" stroke="{WHITE}" stroke-width="3" stroke-linecap="round"/>')
        return (f'<rect x="{x}" y="{y}" width="340" height="250" rx="12" fill="{bg}" stroke="{LIGHT}" stroke-width="2"/>' + inner + cross
                + text(x + 20, y + 230, label, 15, CH, 600))
    lg, lw0, lh0 = K.placed("horizontal", "full-colour", 0, 0, w=220)
    c = lambda x, y, extra="": f'<g transform="translate({x + 60} {y + 95}) {extra}">{lg}</g>'
    body = dont(60, 150, "Do not stretch or squash", f'<g transform="translate(80 248) scale(1.3 0.62)">{lg}</g>')
    body += dont(424, 150, "Do not change the colours", c(424, 150).replace(NAVY, "#7C3AED").replace(ORANGE, "#10B981"))
    body += dont(788, 150, "Do not add shadows or effects",
                 '<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="4"/>'
                 '<feOffset dx="6" dy="6" result="b"/><feComponentTransfer><feFuncA type="linear" slope=".5"/></feComponentTransfer>'
                 '<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
                 + c(788, 150).replace("<g ", '<g filter="url(#sh)" ', 1))
    body += dont(60, 430, "Do not rotate", f'<g transform="rotate(-14 230 555)">{c(60, 430)}</g>')
    stripes = "".join(f'<rect x="{440 + i * 26}" y="446" width="13" height="190" fill="{["#F6A623", "#2E86DE", "#DC2626"][i % 3]}"/>' for i in range(12))
    body += dont(424, 430, "Do not place on busy backgrounds", stripes + c(424, 430))
    ig, iw2, ih2 = K.placed("icon", "full-colour", 0, 0, h=60)
    wg, ww2, wh2 = K.placed("wordmark", "full-colour", 0, 0, h=30)
    body += dont(788, 430, "Do not rearrange or redraw",
                 f'<g transform="translate(830 520)">{wg}</g><g transform="translate({830 + ww2 + 14} 505)">{ig}</g>')
    pages.append(page(body, 6, "Please don't"))
    # 7 Colour
    g, gh = embed(DIST / "colour" / "swatches.svg", 60, 40, W - 120, max_h=H - 110)
    pages.append(page(g.replace('<rect width="1600" height="1180" fill="#FFFFFF"/>', "", 1), 7))
    # 8 Type
    g, gh = embed(DIST / "type" / "type-scale.svg", 60, 40, W - 120, max_h=H - 110)
    pages.append(page(g, 8))
    # 9 Shards, imagery, motion
    body = f'<rect x="60" y="150" width="520" height="300" rx="12" fill="{NAVY}"/>'
    body += shards(370, 150, 300, skew=0.25, wa=0.22, gap=0.04, wb=0.09)
    body += lines(60, 500, ["Shards: one wide navy bar and one narrow orange bar, leaning", "forward. Decoration only: at a page edge or a corner, never",
                            "behind the logo, never more than one pair per layout."], 16, CH)
    body += text(640, 175, "Imagery", 22, NAVY, 700, "Montserrat")
    body += lines(640, 210, ["Real YaanEx people, stock and sites only, with consent.", "Until we have them: our own flat illustrations",
                             "(navy, line art, orange accents). Never AI-generated", "or stock photos presented as YaanEx."], 16, CH)
    body += text(640, 360, "Motion", 22, NAVY, 700, "Montserrat")
    body += lines(640, 395, ["Calm and practical: goods moving, not fireworks.", "Slow loops, fades and slides only; nothing flashes.",
                             "Every animation can be paused, and stays still for", "people who ask their device for reduced motion."], 16, CH)
    pages.append(page(body, 9, "Shards, imagery and motion"))
    # 10 Voice
    body = lines(60, 170, ["Warm, plain-spoken, practical.", "Less juggling. More getting on with it."], 26, NAVY, 700, 1.4, "Montserrat")
    body += lines(60, 280, ["Write like a helpful person on the warehouse floor: short sentences, everyday words,",
                            "no jargon and no hard sell. Say what we do and what happens next. No invented numbers or claims.",
                            "", "Spelling: British English in the app and documents (fulfilment, organise); the website",
                            "home page keeps \"fulfillment\" for search. Money in \u20b9 with GST; financial year April to March."], 17, CH)
    body += text(60, 520, "Taglines", 22, NAVY, 700, "Montserrat")
    for i, t_ in enumerate((TAGLINE + "  (main)", "Same people. Further possibilities.", "India moves with trust",
                            "Moving India Forward", "From warehouse to what's next")):
        body += text(60 + (i % 2) * 540, 565 + (i // 2) * 44, "\u2014  " + t_, 18, ORANGE if i == 0 else CH, 600 if i == 0 else 400,
                     "Montserrat" if i == 0 else "Inter")
    pages.append(page(body, 10, "How we sound"))
    # 11 Files
    rows = [("logo/", "Every lock-up x full-colour / reversed / navy / white / black: SVG, PNG 512-2048, PDF"),
            ("icons/", "favicon.ico / .svg / PNG, apple-touch, Android and maskable icons, web manifest, <head> snippet"),
            ("social/", "Avatars (icon, or stacked logo for circle crops), LinkedIn, X, Facebook, YouTube covers, link preview (OG) image, WhatsApp"),
            ("colour/", "palette.json (DTCG), tokens.css, Adobe .ase, GIMP .gpl, swatch sheet"),
            ("type/", "Montserrat and Inter font files with their licences, type scale sheet"),
            ("stationery/", "Business card, letterhead, invoice header, slides (editable SVG + print PDF), email signature"),
            ("guidelines/", "This document (PDF) and the web version (index.html)")]
    body = "".join(text(60, 180 + i * 62, a, 20, NAVY, 700, "Montserrat") + text(260, 180 + i * 62, b, 16, CH) for i, (a, b) in enumerate(rows))
    body += lines(60, 650, ["SVG for web and design tools, PNG for documents and social, PDF for print. Editable stationery",
                            "needs Montserrat and Inter installed (type/fonts). Print colours: proof with the printer first.",
                            f"Questions: {CONTACT['email']}"], 16, GREY)
    pages.append(page(body, 11, "Files in this kit"))
    return pages


def build_pdf(pages):
    PAGES.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    raws = [write(PAGES / f"page-{i + 1:02d}.svg", p) for i, p in enumerate(pages)]
    outs = [PAGES / f"page-{i + 1:02d}-o.svg" for i in range(len(raws))]
    parallel([(outline_text, r, o) for r, o in zip(raws, outs)])
    for o in outs:
        o.write_text(o.read_text().replace(f'width="{W:.2f}" height="{H:.2f}"', 'width="297mm" height="210mm"', 1))
    pdfs = [PAGES / f"page-{i + 1:02d}.pdf" for i in range(len(outs))]
    parallel([(pdf, o, p) for o, p in zip(outs, pdfs)])
    subprocess.run(["pdfunite", *map(str, pdfs), str(OUT / "YaanEx-Brand-Guidelines.pdf")], check=True)
    print(f"guidelines: {len(pdfs)} pages")


def build_html():
    sw = "".join(f'<li><span style="background:{h}"></span><b>{esc(n)}</b>{h}<br>RGB {", ".join(map(str, rgb(h)))}<br>'
                 f'CMYK {", ".join(map(str, c))} (guide)</li>' for _, n, h, c, *_ in PALETTE)
    versions = "".join(f'<figure style="background:{v["bg"]}"><img src="../logo/stacked/{k}/yaanex-stacked-{k}.svg" alt="YaanEx logo, {k}">'
                       f'<figcaption>{k}</figcaption></figure>' for k, v in VERSIONS.items())
    pairs = "".join(f'<tr><td>{esc(lbl)}</td><td>{contrast(a, b):.2f}:1</td><td>{"logo only" if need is None else ("pass" if contrast(a, b) >= need else "fail")}</td></tr>'
                    for a, b, need, lbl in K.PAIRS)
    html = f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>YaanEx brand guidelines</title>
<link rel="icon" href="../icons/favicon.svg" type="image/svg+xml">
<style>
@font-face{{font-family:Montserrat;font-weight:600;src:url(../type/fonts/Montserrat-SemiBold.otf)}}
@font-face{{font-family:Montserrat;font-weight:700;src:url(../type/fonts/Montserrat-Bold.otf)}}
@font-face{{font-family:Inter;font-weight:400;src:url(../type/fonts/Inter-Regular.otf)}}
@font-face{{font-family:Inter;font-weight:600;src:url(../type/fonts/Inter-SemiBold.otf)}}
:root{{--navy:{NAVY};--orange:{ORANGE};--ink:{CH};--grey:{GREY};--line:{LIGHT}}}
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.6 Inter,system-ui,sans-serif;color:var(--ink)}}
header{{background:var(--navy);color:#fff;padding:56px 6vw}}header img{{width:min(460px,80vw)}}
main{{max-width:1080px;margin:0 auto;padding:24px 6vw 80px}}h1,h2,h3{{font-family:Montserrat,sans-serif;color:var(--navy)}}
h2{{margin-top:56px;border-top:4px solid var(--orange);padding-top:16px;display:inline-block}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px}}
figure{{margin:0;border:1px solid var(--line);border-radius:12px;padding:24px;text-align:center}}figure img{{max-width:100%;height:120px}}
figcaption{{font-size:13px;color:var(--grey);margin-top:8px}}figure[style*="{NAVY}"] figcaption{{color:#C9D6E8}}
.sw{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:16px;font-size:14px}}
.sw span{{display:block;height:90px;border-radius:10px;border:1px solid var(--line);margin-bottom:8px}}.sw b{{display:block;color:var(--navy)}}
table{{border-collapse:collapse;width:100%}}td{{border-bottom:1px solid var(--line);padding:8px}}
a{{color:var(--navy)}}.cta{{display:inline-block;background:var(--orange);color:var(--ink);padding:12px 20px;border-radius:10px;font-weight:600;text-decoration:none}}
</style>
</head>
<body>
<header><img src="../logo/horizontal-tagline/reversed/yaanex-horizontal-tagline-reversed.svg" alt="YaanEx: Built on trust. Defined by solutions."><h1 style="color:#fff">Brand guidelines</h1></header>
<main>
<p><a class="cta" href="YaanEx-Brand-Guidelines.pdf">Download the PDF</a></p>
<h2>Our name and our mark</h2>
<p><b>{esc(NAME_MEANING)}</b> Together: getting your goods on their way, quickly.</p>
<p>The cube is a parcel, with the Y of YaanEx cut between its faces. The orange orbit is the journey (Yaan, the vehicle),
and the dot on the orbit is the parcel on its way (Ex, express).</p>
<h2>Logo versions</h2>
<div class="grid">
<figure><img src="../logo/horizontal/full-colour/yaanex-horizontal-full-colour.svg" alt="Horizontal logo"><figcaption>Horizontal: first choice</figcaption></figure>
<figure><img src="../logo/stacked/full-colour/yaanex-stacked-full-colour.svg" alt="Stacked logo"><figcaption>Stacked: square and narrow spaces</figcaption></figure>
<figure><img src="../logo/icon/full-colour/yaanex-icon-full-colour.svg" alt="Icon"><figcaption>Icon: app icons, favicons, avatars</figcaption></figure>
<figure><img src="../logo/wordmark/full-colour/yaanex-wordmark-full-colour.svg" alt="Wordmark"><figcaption>Wordmark</figcaption></figure>
</div>
<h2>Clear space and minimum size</h2>
<p>Keep at least the height of the wordmark's "r" clear on every side. Minimum sizes: horizontal 120 px / 30 mm wide,
stacked 72 px / 18 mm, icon 32 px / 8 mm.</p>
<h2>Colour versions</h2>
<div class="grid">{versions}</div>
<p>Choose the version by the background. On busy backgrounds, place the logo on a plain navy or white panel.
Never stretch, recolour, rotate, rearrange or add effects.</p>
<h2>Colours</h2>
<ul class="sw">{sw}</ul>
<p>Hex and RGB are exact. CMYK is a guide only: proof every print job with the printer.</p>
<table>{pairs}</table>
<h2>Typography</h2>
<p><b style="font-family:Montserrat">Montserrat</b> for headings and the wordmark (H1 Bold 48/56, H2 SemiBold 32/40, H3 SemiBold 24/32).
<b>Inter</b> for body text, UI and data (Regular 16/24, captions and tables Medium 14/20 with tabular numerals).</p>
<h2>Shards, imagery and motion</h2>
<p>Shards: one wide navy bar and one narrow orange bar, leaning forward, at an edge or corner only.
Imagery: real YaanEx people, stock and sites with consent, or our own flat illustrations; never AI-generated or stock photos
presented as YaanEx. Motion: calm loops, fades and slides; always pausable; still for reduced motion.</p>
<h2>How we sound</h2>
<p>Warm, plain-spoken, practical: "Less juggling. More getting on with it." Main tagline: <b>{esc(TAGLINE)}</b></p>
<h2>Files</h2>
<p>logo/, icons/, social/, colour/, type/, stationery/ and guidelines/ in this kit. Questions: <a href="mailto:{CONTACT['email']}">{CONTACT['email']}</a></p>
</main>
</body>
</html>
"""
    write(OUT / "index.html", html)


def main():
    ensure_fonts()
    build_pdf(build_pages())
    build_html()


if __name__ == "__main__":
    main()
