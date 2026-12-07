---
name: yaanex-brand-kit
description: How the YaanEx brand kit in this repo is built - the Orbit master logo geometry, the Inkscape container toolchain, lock-ups, colour versions, exports, stationery, guidelines and checks. Load before changing the logo, adding a lock-up, colour version, file format, template or export step.
---

# YaanEx brand kit: how it is built

Status: **v2.0 delivered.** The Orbit logo is approved. The full kit is generated in `dist/`, and `tools/check_kit.py` passes. The website and Sync use copies of the kit files (branch `brand/orbit-v2` in each, see `yaanex-branding` §12): after changing an output, copy it to both repos.

## Toolchain (no installs on the Mac)
- **Container:** `yaanex-brand-tools`, image `docker.io/danteev/texlive:latest`, with the repo bind-mounted at `/work`.
  - It provides Inkscape 1.4, Python 3, `pdfunite` and `pdftoppm`.
  - Create it once:
    `podman create --name yaanex-brand-tools -v "$PWD":/work:Z docker.io/danteev/texlive:latest sh -c "trap 'exit 0' TERM; while true; do sleep 3600 & wait; done"`
  - Then start it with `podman start yaanex-brand-tools`.
  - Fonts are copied to `/root/.fonts` automatically by `kitlib.ensure_fonts()`.
- **Full build (about 20 s):**
  `podman exec yaanex-brand-tools sh -c 'cd /work && python3 tools/build_master.py && python3 tools/build_kit.py && python3 tools/build_guidelines.py && python3 tools/check_kit.py'`
- **Contrast check:** `python3 <ux-ui-agent-skills>/scripts/validate_contrast.py dist/colour/palette.json`. This is run from the host. All required pairs pass; it warns only about decorative borders.
- **Fonts:** `source/fonts/` holds the OFL builds shipped with TeX Live, and their licences are in `source/fonts/licenses/`.

## Master logo (`source/master/`, from `tools/build_master.py`)
- **Cube:** a hexagon centred on (100,100) with radius `R`=62. It is split into three navy faces by a white "Y" with gap `GAP`=7.
- **Orbit:** an ellipse with `RX`/`RY` = 98/34, tilted `TILT`=-18°, and band width `ORBIT`=10.
  - It is ONE continuous orange path: the back half is hidden behind the cube and the front half crosses the cube's lower part.
  - Built as (back + front) minus "behind", minus the dot ring. One colour means no seams; never go back to a two-tone orbit.
- **Dot:** sits on the orbit at `DOT_THETA`=42°, radius `DOT_R`=11, with a `DOT_RING`=5 clearance cut into the orbit.
- **Icon files:**
  - `icon-colour.svg`: navy cube, orange orbit and dot.
  - `icon-reversed.svg`: white cube, orange orbit and dot.
  - `icon-mono.svg`: `currentColor` throughout. `icon_parts_mono(halo=4)` cuts clearance so the orbit still reads over the cube in one colour.
- **Wordmark:** "Yaan" `#0F3460` + "Ex" `#FF7A00`, Montserrat Bold, outlined (`wordmark.svg`).
- **Tagline:** Montserrat Medium `#6B7280`, outlined (`tagline.svg`).
- **Metrics:** `metrics.txt` records the "r" height (54.6 against a wordmark height of 70.8, i.e. 0.771 × the wordmark height).
- **Archive:** the v1 cube is kept in `tools/archive/` and `source/archive/v1-cube/`.

## Kit (`tools/kitlib.py`, `tools/build_kit.py`)
- **Lock-ups:** horizontal, horizontal-tagline, stacked, stacked-tagline, icon and wordmark, each in 5 versions (`kitlib.VERSIONS`: full-colour, reversed, navy, white, black).
  - Files go to `dist/logo/<lockup>/<version>/` as SVG + PDF + PNG at 512/1024/2048 (longest side).
- **Proportions** (as fractions of icon height):
  - wordmark height `WM_H`=0.46
  - icon–wordmark gap `GAP_H`=0.16
  - tagline gap `TAG_GAP`=0.24
  - stacked: icon width `STACK_ICON_W`=0.62 of the wordmark width, gap `STACK_GAP`=0.14
- **Clear space:** the "r" height on every side.
- **Minimum sizes:**

| Lock-up | Minimum width |
|---|---|
| horizontal | 120 px / 30 mm |
| stacked | 72 px / 18 mm |
| icon | 32 px / 8 mm |

- **Other outputs:**
  - `icons/`: favicons (SVG with dark-mode style, ICO, PNG), Apple/Android/maskable icons, the web manifest and a `<head>` snippet
  - `social/`: covers, icon-only avatars, stacked-logo avatars (`square_lockup`: the lock-up centred with its bounding-box diagonal at 90% of the side, so a circle crop never clips it; `STACKED_AVATAR_SIZES` 400/640/800/1080, light and navy; QA sheet `python3 tools/qa_avatars.py` → `build/kit/check/avatars-stacked-circle.png`), OG image, WhatsApp
  - `colour/`: DTCG `palette.json` (primitive / semantic / dark), `tokens.css`, `.gpl`, `.ase`, swatch sheet
  - `type/`: fonts + licences, type scale
  - `stationery/`: business card 91×61 mm + 3 mm bleed, A4 letterhead, invoice header, slides, email signature
- **Guidelines:** `tools/build_guidelines.py` builds 11 A4-landscape pages, merged into `dist/guidelines/YaanEx-Brand-Guidelines.pdf`, plus `index.html`. Embedded sheets use `embed(..., max_h=...)` so they cannot overflow a page.

## Rules
- Brand facts (palette, logo rules, tone) live in `yaanex-company`; this skill covers the build.
- Logo, icon and social SVGs contain paths only: no `<text>`, masks, strokes or filters. Logo SVGs also contain no `transform=` attributes. `check_kit.py` enforces both.
- **Exception:** stationery SVGs keep live text on purpose so people can edit them (Montserrat and Inter must be installed). Their PDFs are outlined.
- Only palette colours from `yaanex-company`.
- Orange on white (2.61:1) is for the logo and decoration only, never text.
- Never edit `source/master/` or `dist/` by hand: change `tools/`, then rebuild and run `check_kit.py`.
- `build/` is scratch space and is git-ignored.

## Inkscape gotchas
- `selection-ungroup` does NOT bake transforms. Bake them in Python with `kitlib.transform_path` (which handles every path command).
- `--query-*` bounds are measured from the page corner, not the viewBox origin. Add the viewBox offset (see `build_master.bounds`).
- PNG export silently does nothing when the target folder is missing. Create the folders first.
