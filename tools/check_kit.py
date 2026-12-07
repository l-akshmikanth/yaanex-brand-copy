"""Check the generated kit in dist/: every file present, logos outlined, PNG sizes, contrast.

Run after the build:  python3 tools/check_kit.py   (exit code 1 on any failure)
"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitlib as K  # noqa: E402
from build_kit import LOCKUPS, PAIRS  # noqa: E402

D = K.DIST
fails = []


def need(rel):
    if not (D / rel).is_file():
        fails.append(f"missing: {rel}")


def png_size(p):
    b = p.read_bytes()[:24]
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        fails.append(f"not a PNG: {p.relative_to(D)}")
        return None
    return struct.unpack(">II", b[16:24])


# 1 Inventory
for lk in LOCKUPS:
    for v in K.VERSIONS:
        base = f"logo/{lk}/{v}/yaanex-{lk}-{v}"
        for ext in (".svg", ".pdf", "-512.png", "-1024.png", "-2048.png"):
            need(base + ext)
for f in ["favicon.svg", "favicon.ico", "favicon-16.png", "favicon-32.png", "favicon-48.png",
          "apple-touch-icon.png", "android-chrome-192.png", "android-chrome-512.png",
          "maskable-512.png", "app-icon.svg", "site.webmanifest", "head-snippet.html"]:
    need(f"icons/{f}")
SOCIAL = ["linkedin-cover-1584x396", "linkedin-company-cover-1128x191", "x-header-1500x500",
          "facebook-cover-1640x624", "youtube-banner-2560x1440", "og-image-1200x630",
          "avatar-light-400", "avatar-light-800", "avatar-navy-400", "avatar-navy-800",
          "whatsapp-profile-640"]
SOCIAL += [f"avatar-stacked-{tag}-{size}" for tag in ("light", "navy") for size in (400, 640, 800, 1080)]
for s in SOCIAL:
    need(f"social/{s}.svg")
    need(f"social/{s}.png")
for f in ["palette.json", "tokens.css", "palette.gpl", "palette.ase",
          "swatches.svg", "swatches.png", "swatches.pdf"]:
    need(f"colour/{f}")
for fam in ("Montserrat", "Inter"):
    need(f"type/fonts/{fam}-OFL.txt")
    for w in ("Regular", "Medium", "SemiBold", "Bold"):
        need(f"type/fonts/{fam}-{w}.otf")
for f in ["type-scale.svg", "type-scale.png", "type-scale.pdf"]:
    need(f"type/{f}")
for s in ["business-card-front", "business-card-back", "letterhead-a4",
          "invoice-header", "slide-title", "slide-section"]:
    need(f"stationery/{s}.svg")
    need(f"stationery/{s}.pdf")
for f in ["email-signature.html", "email-signature-logo.png"]:
    need(f"stationery/{f}")
need("guidelines/YaanEx-Brand-Guidelines.pdf")
need("guidelines/index.html")

# 2 Outlined artwork: no live text in logo/icon/social SVGs, no transforms in logo SVGs
for p in list(D.glob("logo/**/*.svg")) + list(D.glob("icons/*.svg")) + list(D.glob("social/*.svg")):
    s = p.read_text()
    if "<text" in s:
        fails.append(f"live text: {p.relative_to(D)}")
    if p.parts[-4:-3] == ("logo",) and "transform=" in s:
        fails.append(f"transform: {p.relative_to(D)}")

# 3 PNG sizes
expect = {"icons/favicon-16.png": (16, 16), "icons/favicon-32.png": (32, 32),
          "icons/favicon-48.png": (48, 48), "icons/apple-touch-icon.png": (180, 180),
          "icons/android-chrome-192.png": (192, 192), "icons/android-chrome-512.png": (512, 512),
          "icons/maskable-512.png": (512, 512), "stationery/slide-title.png": (1920, 1080),
          "stationery/slide-section.png": (1920, 1080)}
for s in SOCIAL:
    dims = s.rsplit("-", 1)[1]
    w, h = (dims.split("x") if "x" in dims else (dims, dims))
    expect[f"social/{s}.png"] = (int(w), int(h))
for rel, wh in expect.items():
    p = D / rel
    if p.is_file() and png_size(p) != wh:
        fails.append(f"size {rel}: {png_size(p)} != {wh}")
for p in D.glob("logo/**/*.png"):
    size = int(p.stem.rsplit("-", 1)[1])
    wh = png_size(p)
    if wh and max(wh) != size:
        fails.append(f"size {p.relative_to(D)}: {wh}, longest side should be {size}")

# 4 Contrast pairs and palette JSON
for fg, bg, mn, use in PAIRS:
    r = K.contrast(fg, bg)
    if mn and r < mn:
        fails.append(f"contrast {use}: {r:.2f} < {mn}")
json.loads((D / "colour" / "palette.json").read_text())

n = sum(1 for p in D.rglob("*") if p.is_file() and p.name != ".DS_Store")
if fails:
    print("\n".join(fails))
    print(f"FAIL: {len(fails)} problem(s) in {n} files")
    sys.exit(1)
print(f"OK: {n} files, all present, outlined, sized and contrast-checked")
