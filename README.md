# YaanEx brand kit

The official logo files, colours, fonts and templates for YaanEx Pvt. Ltd. Private repo.

**The name:** **Yaan** is Sanskrit for vehicle, vessel or journey; **Ex** stands for express. Together: getting your goods
on their way, quickly. The wordmark splits the same way: "Yaan" in navy, "Ex" in orange.

**The logo (Orbit, v2.0):** a navy cube (the parcel) split by a white "Y", circled by an orange orbit (the journey) with
an orange dot (express). Start with the brand guidelines: `dist/guidelines/YaanEx-Brand-Guidelines.pdf`.

## What's here
| Folder | Contents |
|---|---|
| `dist/logo/` | Horizontal, horizontal + tagline, stacked, stacked + tagline, icon and wordmark, each in full colour, reversed (dark backgrounds), navy, white and black; SVG, PDF and PNG (512 / 1024 / 2048) |
| `dist/icons/` | Favicons (SVG, ICO, PNG), Apple / Android / maskable icons, `site.webmanifest`, `head-snippet.html` |
| `dist/social/` | LinkedIn, X, Facebook and YouTube covers, link preview (OG) image, profile pictures (icon only, and with the stacked logo for circle crops), WhatsApp |
| `dist/colour/` | Palette (HEX, RGB, CMYK guide) as `palette.json` (design tokens), `tokens.css`, `.gpl`, `.ase`, swatch sheet |
| `dist/type/` | Montserrat + Inter (OFL, with licences), type scale |
| `dist/stationery/` | Business card (91×61 mm, 3 mm bleed), A4 letterhead, invoice header, slides, email signature |
| `dist/guidelines/` | Brand guidelines (PDF + web page) |
| `source/`, `tools/` | Master artwork and the scripts that generate everything (run in a Podman container) |

Which file to use: website/app → SVG; Word/PowerPoint → PNG; printer → PDF. Use "reversed" or "white" on dark
backgrounds. Stationery SVGs have editable text (install the fonts from `dist/type/fonts/`).

## Rebuild
```sh
podman exec yaanex-brand-tools sh -c 'cd /work && python3 tools/build_master.py && python3 tools/build_kit.py && python3 tools/build_guidelines.py && python3 tools/check_kit.py'
```

## For developers and AI assistants
Read `AGENTS.md`. How the kit is built: `.github/skills/yaanex-brand-kit/SKILL.md`. Brand rules: `.github/skills/yaanex-company/SKILL.md`.
