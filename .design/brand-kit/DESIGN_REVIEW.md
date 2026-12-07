# Design review: YaanEx brand kit v2.0

Screenshots are in `screenshots/v2-kit/`.

| Area | Result | Evidence |
|---|---|---|
| All 30 lock-up × version files | OK. The orbit has no seams, one-colour versions read, the reversed version works on navy. | `contact.png` |
| Business card, front and back | OK. The shards run the full height and fit inside the bleed. | `business-card-*.png` |
| Letterhead, title slide, OG image | OK. | `letterhead-a4.png`, `slide-title.png`, `og-image-1200x630.png` |
| Guidelines PDF (11 pages, A4) | OK. Pages 7 and 8 were overflowing the footer and are now fitted to the page height. The cover and page 9 shards are visible. | `guidelines-p*.png` |
| Kit checks | `check_kit.py` passes for 223 files: all present, no live text or transforms in the logos, PNG sizes are correct. | — |
| Contrast (ux-ui `validate_contrast.py`) | All required light and dark pairs pass. The only advisory warnings are for decorative borders, at 1.15:1 and 1.56:1. | — |

**Known limits.**
- Orange on white measures 2.61:1. It is allowed for the logo and decoration only, never for text.
- The CMYK values are a guide until a printer proof is done.
- Stationery SVGs need Montserrat and Inter installed to edit them.
