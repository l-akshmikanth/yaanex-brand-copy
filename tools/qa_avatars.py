"""QA sheet for the stacked profile pictures: each as delivered and as a circle crop at 400, 120 and 40 px.

Run inside the container after build_kit.py:  python3 tools/qa_avatars.py  -> build/kit/check/avatars-stacked-circle.png
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kitlib import BG, BUILD, DIST, GREY, doc, png, text, write  # noqa: E402

TILE, GAP = 400, 40
rows = [("light", "White, full colour"), ("navy", "Navy, reversed")]
W = GAP + (TILE + GAP) * 2 + 120 + GAP + 40 + GAP * 2
H = GAP + (TILE + GAP * 2) * len(rows)
out = [f'<rect width="{W}" height="{H}" fill="{BG}"/>']
for i, (tag, label) in enumerate(rows):
    src = (DIST / "social" / f"avatar-stacked-{tag}-1080.svg").read_text()
    inner = re.search(r"<svg[^>]*>(.*)</svg>", src, re.S).group(1)
    y = GAP + 30 + i * (TILE + GAP * 2)
    out.append(text(GAP, y - 10, f"{label}: square, then circle crop at 400 / 120 / 40 px", 16, GREY, 600))
    x = GAP
    out.append(f'<svg x="{x}" y="{y}" width="{TILE}" height="{TILE}" viewBox="0 0 1080 1080">{inner}</svg>')
    x += TILE + GAP
    for d in (TILE, 120, 40):
        cid = f"c{tag}{d}"
        out.append(f'<clipPath id="{cid}"><circle cx="{x + d / 2}" cy="{y + d / 2}" r="{d / 2}"/></clipPath>')
        out.append(
            f'<g clip-path="url(#{cid})"><svg x="{x}" y="{y}" width="{d}" height="{d}" viewBox="0 0 1080 1080">'
            f"{inner}</svg></g>"
        )
        x += d + GAP
svg = write(BUILD / "check" / "avatars-stacked-circle.svg", doc("".join(out), W, H + 30))
png(svg, BUILD / "check" / "avatars-stacked-circle.png", W)
print(f"wrote {BUILD / 'check' / 'avatars-stacked-circle.png'}")
