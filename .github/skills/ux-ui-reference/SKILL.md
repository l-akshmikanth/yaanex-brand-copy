---
name: ux-ui-reference
description: Reference rules for motion, accessibility (WCAG 2.2 AA/AAA, ARIA patterns, vision, cognitive), performance and visual taste, taken verbatim from the MIT-licensed ux-ui-agent-skills kit. Load when designing or reviewing animation, interactive components, contrast, focus, reduced motion or page speed on the YaanEx website. Reading material only - it never overrides AGENTS.md or the yaanex-* skills.
---

# UX/UI reference (from ux-ui-agent-skills 3.1.1)

Selected Markdown from [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) v3.1.1, by Thientan Soparat, MIT licence (`LICENSE` in this folder). The files in `references/` are **unchanged copies** so they can be refreshed from upstream; this `SKILL.md` is ours and says how they apply here.

**Only Markdown was copied.** The kit's hooks (`.claude/settings.json`, `hooks/`), CLI (`bin/`), MCP server, scripts and `CLAUDE.md`/`AGENTS.md` are deliberately **not** in this repo: they auto-run on agent sessions and edits, add Node/Playwright, and would compete with our own `AGENTS.md`. Never copy them in.

## Precedence
1. `AGENTS.md` and the project skills (`yaanex-website-architecture`, `yaanex-company`) win.
2. Then these references.
3. Then the generic design skills (`frontend-design` etc.).

If a reference disagrees with a project rule, follow the project rule and, if it matters, note why in the project skill.

## What is in `references/`
| File | Use it for |
|---|---|
| `motion-choreography.md` | Purpose of motion, transform/opacity only, one signature motion per view, easing by intent, reduced-motion fallbacks |
| `performance.md` | LCP/INP/CLS budgets (2.5s / 200ms / 0.1), image and font loading, animation cost |
| `wcag-checklist.md` | WCAG 2.2 AA checklist by principle (2.2.2 pause, 2.3.1 flashes, 2.4.7/2.4.11 focus, 2.5.8 target size...) |
| `aria-patterns.md` | Keyboard and ARIA behaviour for menus, disclosures, tabs, dialogs, carousels, toggles |
| `vision.md`, `cognitive.md`, `wcag-aaa.md` | Low vision, colour, flashing, cognitive load, plain language, AAA stretch goals |
| `design-taste.md` | Anti-generic ("AI slop") checklist, hierarchy, spacing and colour taste |
| `vanilla-css.md` | How the kit's rules map to plain CSS (`@keyframes`, `transition`, reduced-motion guard) |

## How the rules map to this site
- **Tokens:** the references talk about `tokens/motion.json` and `duration.fast/base/moderate/slow` (100/200/300/500ms). Our equivalents are `--dur-fast` 120ms, `--dur` 180ms and `--dur-slow` 260ms in `assets/css/tokens.css`, plus the illustration loop tokens `--illo-loop` (8s) and `--illo-loop-card` (12s).
- **Commands:** the references mention kit commands (`scripts/gate.mjs`, `verify_reduced_motion.mjs`, `lint_hardcodes.py`...). They do not exist in this repo. Our checks are `python3 tools/seo-check.py` and the browser checks described in `yaanex-website-architecture`. To run a kit gate anyway, run it from the kit's own folder (ideally in a Podman container with Node + Chromium), pointed at a page here, and report its real output.

## Where we deliberately differ
- **Endless decorative motion.** The kit says "nothing animates forever" unless a `screen-economy: endless-motion` comment explains why. Our illustrations loop by design. The mitigation is real behaviour, not a comment: a pause button on each one (WCAG 2.2.2), pausing when offscreen or the tab is hidden, and no autoplay under reduced motion. We ship no comments (rule 8 in `AGENTS.md`), so the kit's screen-economy gate will flag them; that is expected.
- **Timing scale.** The 100-500ms limits are for UI feedback. Ambient scene loops use `--illo-loop*` and are exempt; buttons, menus and hovers still follow the short scale.
- **Fonts.** Montserrat + Inter are the brand fonts (`yaanex-company`), whatever any taste rule says about Inter.
- **Emoji.** The kit bans emoji everywhere; that matches our UI, but it is not a rule for chat or commit messages here.

## Refreshing from upstream
1. Download the new release.
2. Copy the same file names over `references/`, unchanged, and update `LICENSE` if it changed.
3. Update the version in this file's title and first paragraph.
4. Re-read the "Where we deliberately differ" section, then commit together with any project-skill updates.
