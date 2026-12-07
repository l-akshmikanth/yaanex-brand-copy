# YaanEx brand kit: agent instructions

Source of truth for YaanEx Pvt. Ltd. brand assets. Everything in `dist/` and `source/master/` is generated from `tools/` and `source/` inside the Podman container `yaanex-brand-tools` (Inkscape + Python + fonts). Nothing is installed on the host.

## Rules
1. **Never hand-edit generated files** (`source/master/`, `dist/`). Change `tools/` or `source/`, then rebuild and run `tools/check_kit.py` (must print OK).
2. **Artwork is paths only:** no live text, masks or effects in delivered logo / icon / social SVGs and in every PDF, so files look identical in every app and print RIP. Exception: stationery SVGs keep live text so they stay editable.
3. **Colours only from the palette** in the `yaanex-company` skill (RGB values win over the sheet's typo hex codes). CMYK values are a guide; print must be proofed.
4. **Logo rules** (versions, clear space = "r" height, minimum sizes, no stretching / recolouring / effects / rotation / busy backgrounds) are in `yaanex-company`; build details in `yaanex-brand-kit`.
5. **Fonts:** Montserrat (headings, wordmark) and Inter (body), both OFL; keep their licences with any font file.
6. **No AI-generated photos or logos** presented as YaanEx artwork.

## Skills
`.github/skills/`: `yaanex-branding` (how to USE the brand anywhere; this is the master copy, also copied to `yaanex-website` and `yaanex-sync`: after editing it, copy it to both), `yaanex-brand-kit` (how the kit is built), `yaanex-company` (brand facts, voice, logo rules), `ux-ui-reference` (accessibility, motion, taste; Markdown from the MIT ux-ui-agent-skills kit, never its hooks or scripts), and the design skills (grill-me → design-brief → … → design-review). **Every change updates the matching skill in the same commit.**

## Design
Design documents and review screenshots: `.design/brand-kit/`.
