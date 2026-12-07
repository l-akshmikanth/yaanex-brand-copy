---
name: yaanex-branding
description: How to USE the YaanEx brand correctly in any project - which logo file to pick, colours and tokens, fonts, favicons, social images, stationery, email signature, voice, imagery and a pre-ship checklist. Load before adding or changing anything visible that carries the YaanEx name, logo, colours or copy (web pages, app UI, PDFs, emails, decks, social posts, documents). Portable - the same file is copied into every YaanEx repo.
---

# YaanEx branding: how to use it (for AI agents)

**Master copy:** `yaanex-brand` repo (private), `.github/skills/yaanex-branding/SKILL.md`. Other repos keep an identical copy. Change the master first, then copy it out. Brand kit version: **v2.0 (Orbit logo)**.

## 1. The golden rules
1. **Use the files from the brand kit. Never redraw, retype, trace or AI-generate the logo.** Get the files from `yaanex-brand/dist/`. If a file you need does not exist, ask for it to be added to the kit. Do not build your own.
2. **Use palette colours only** (§4), through tokens or variables. Never invent shades or pick colours by eye.
3. **Use Montserrat for headings and Inter for body text.** No other fonts.
4. **The words are YaanEx, written exactly like that:** capital Y, capital E, one word. Never "Yaanex", "YAANEX", "Yaan Ex" or "YaanEX". The legal name is **YaanEx Pvt. Ltd.**
5. **Use no fake photos.** Never present AI or stock images as YaanEx's own warehouse, team or offices (§9).
6. **Orange is never text on white or light backgrounds.** Its contrast there is 2.61:1. Use orange for the logo, buttons with charcoal text, markers and decoration only.

## 2. The name and the logo
- **The name:** **Yaan** is Sanskrit for vehicle, vessel or journey, and **Ex** stands for express. Together that means getting your goods on their way, quickly. Use this exact line when you explain the name.
- **The icon:**
  - A navy isometric cube (the parcel), split into three faces by a white "Y".
  - It is circled by one tilted orange orbit (the journey, *Yaan*).
  - The orbit carries an orange dot (express, *Ex*).
- **The wordmark:** "Yaan" in navy and "Ex" in orange, set in Montserrat Bold.
- **The tagline:** "Built on trust. Defined by solutions."
- **Other approved lines:**
  - "Same people. Further possibilities."
  - "India moves with trust"
  - "Moving India Forward"
  - "From warehouse to what's next"

## 3. Picking a logo file
Path: `dist/logo/<lock-up>/<version>/yaanex-<lock-up>-<version>.<ext>`

| Lock-up | Use for |
|---|---|
| `horizontal` | Default: site header, app top bar, documents, email |
| `horizontal-tagline` | Hero areas, covers, letterheads, slides where there is room |
| `stacked` / `stacked-tagline` | Square or narrow spaces: posters, splash screens, signage |
| `icon` | Favicon, app icon, avatars, small spaces where the name already appears nearby |
| `wordmark` | Only when the icon appears elsewhere on the same surface |

| Version | Background |
|---|---|
| `full-colour` | White or light (`#FFFFFF`, `#F5F7FA`). **This is the default.** |
| `reversed` | Navy or dark: white cube and "Yaan", orange orbit and "Ex" |
| `navy` | One-colour printing on light backgrounds (stamps, forms, fax, embossing) |
| `white` | One colour on dark or photo backgrounds (only on a calm area or a plain panel) |
| `black` | Black-only printing (newspapers, receipts, thermal labels) |

**Format:**

| Where | Format |
|---|---|
| Web and apps | SVG (inline, or `<img>`); always set `alt="YaanEx"` |
| Word, PowerPoint, email | PNG (512, 1024 or 2048 px) |
| Printers | PDF (outlined, vector) |

**Placement rules:**
- **Clear space:** keep at least the height of the wordmark's "r" free on every side. That is about 0.77 × the height of the wordmark.
- **Minimum widths:**

| Lock-up | Minimum width |
|---|---|
| horizontal | 120 px / 30 mm |
| stacked | 72 px / 18 mm |
| icon | 32 px / 8 mm |

- **Never** do any of these:
  - stretch or squash it;
  - recolour it, or swap the colours of its parts;
  - rotate it;
  - add shadows, glows, outlines or gradients;
  - rearrange the icon and the wordmark;
  - change the font;
  - put it on a busy photo (use a plain navy or white panel behind it instead);
  - crop the icon.
- **In code:** keep the aspect ratio. Set only `height` (or only `width`) and leave the other as `auto`. Never use `object-fit: fill` on the logo.

## 4. Colours
| Name | Hex | RGB | CMYK (guide) | Use |
|---|---|---|---|---|
| YaanEx Navy | `#0F3460` | 15 52 96 | 100 46 0 62 | Primary: headings, dark bands, primary buttons, links |
| YaanEx Orange | `#FF7A00` | 255 122 0 | 0 52 100 0 | Primary accent: CTA buttons, markers, highlights, logo |
| Amber | `#F6A623` | 246 166 35 | 0 32 100 0 | Secondary accent |
| Sky Blue | `#2E86DE` | 46 134 222 | 79 40 0 0 | Accent; links and focus states in dark mode |
| Charcoal | `#2D3748` | 45 55 72 | 79 62 43 45 | Body text; text on orange |
| Grey | `#6B7280` | 107 114 128 | 58 47 38 3 | Secondary text, tagline |
| Light Grey | `#E5E7EB` | 229 231 235 | 11 7 6 0 | Lines and dividers; tagline on navy |
| Green / Pending / Red | `#16A34A` / `#F69E0B` / `#DC2626` | | | Status only (success / waiting / error) |
| Page background | `#F5F7FA` | | | Light page surface |

- **Ready-made tokens** (copy them, do not retype them): `dist/colour/tokens.css`. It contains:
  - primitives: `--yx-navy` and the other palette colours;
  - semantic tokens: `--text-primary`, `--action-cta`, `--surface-page`, and so on;
  - a dark mode via `prefers-color-scheme` and `[data-theme]`.
- **Other formats:** `palette.json` (DTCG design tokens), `palette.gpl` (GIMP and Inkscape) and `palette.ase` (Adobe).
- **Hex codes:** the old colour sheet prints some hex codes wrongly (for example "#F7403"). The values in the table above are correct.
- **Raw hex** belongs only in the project's tokens file. Everything else uses the variables.
- **Contrast pairs** (all pass WCAG 2.2):

| Combination | Contrast | Allowed for |
|---|---|---|
| Navy on white | 12.5:1 | anything |
| Charcoal on white | 12:1 | anything |
| Grey on `#F5F7FA` | 4.5:1 | small text (just passes) |
| White on navy | 12.5:1 | anything |
| Orange on navy | 4.8:1 | text and icons |
| Charcoal on orange | 4.6:1 | CTA buttons |

- **Never put white text on orange** (2.61:1).
- **CMYK values are a guide only.** Get a printer's proof before any print run.
- **Retired:** the old palette (teal, coral, gold, Georgia serif) is no longer used. Never bring it back.

## 5. Type
- **Montserrat** is for headings and the wordmark:
  - H1: Bold 48/56
  - H2: SemiBold 32/40
  - H3: SemiBold 24/32
- **Inter** is for body text and UI:
  - Body: Regular 16/24
  - Captions and data: Medium 14/20, with tabular numerals (`font-variant-numeric: tabular-nums`)
- **Web:** load both fonts from Google Fonts, or self-host the OTFs in `dist/type/fonts/` (keep the OFL licence files next to them). Fallbacks are `system-ui, sans-serif`.
- **Documents:** install the fonts from `dist/type/fonts/`. If they are missing, use Arial or Helvetica. Never use a serif.
- **Note:** this rule overrides any generic "avoid Inter" design advice.

## 6. Favicons and app icons
Copy all of `dist/icons/` to the web root, and paste `dist/icons/head-snippet.html` into `<head>`:
```html
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0F3460">
```
- `favicon.svg` adapts to dark mode by itself.
- `maskable-512.png` is for Android adaptive icons.
- `app-icon.svg` is the navy square app icon.

## 7. Social media, link previews and stationery
- **`dist/social/`:**

| Image | File |
|---|---|
| Link preview (OG) image | `og-image-1200x630.png`, for `<meta property="og:image">` and `twitter:image` |
| LinkedIn personal cover | `linkedin-cover-1584x396` |
| LinkedIn company cover | `linkedin-company-cover-1128x191` |
| X header | `x-header-1500x500` |
| Facebook cover | `facebook-cover-1640x624` |
| YouTube banner | `youtube-banner-2560x1440` |
| Profile picture on light | `avatar-light-400` / `-800` |
| Profile picture on navy | `avatar-navy-400` / `-800` |
| WhatsApp profile picture | `whatsapp-profile-640` |
| Profile picture with the name, on white | `avatar-stacked-light-400` / `-640` / `-800` / `-1080` |
| Profile picture with the name, on navy | `avatar-stacked-navy-400` / `-640` / `-800` / `-1080` |

- **Which profile picture:** the `avatar-stacked-*` files show the stacked logo (icon above "YaanEx"), sized to stay whole when a platform crops it to a circle. Use them where the picture is shown large: company pages on LinkedIn, X, Facebook, Instagram, YouTube, and WhatsApp Business (`-640`). In small spots (comments, chat lists, below about 64 px) the name becomes unreadable, so the icon-only `avatar-*` files stay available for those. Upload the largest size the platform accepts.

- **`dist/stationery/`:**
  - `business-card-front` / `-back` (91×61 mm, 3 mm bleed; print from the PDF);
  - `letterhead-a4`;
  - `invoice-header` (210×44 mm);
  - `slide-title` and `slide-section` (1920×1080);
  - `email-signature.html` (it uses `email-signature-logo.png`).
- The stationery SVGs have editable text, so the fonts must be installed. The PDFs are print-ready.
- **The full rules** are in `dist/guidelines/YaanEx-Brand-Guidelines.pdf` (11 pages) and `index.html`.

## 8. The shard motif
Diagonal "shards": a skewed navy bar, a gap, then a slimmer orange bar.
- Use them only as decoration, on the edges of banners, covers and slides.
- Never put them behind text or behind the logo.
- Never use more than one set per surface.

## 9. Imagery and motion
- Until real photos exist, use **brand illustrations**:
  - flat SVG on navy, with light line art and orange accents;
  - faceless people.
- Alt text for illustrations starts with "Illustration:".
- **Real photos:**
  - well lit and uncluttered;
  - real YaanEx staff (with consent) and real stock;
  - no visible client brands, no customer data on labels.
- **Motion:**
  - calm and practical: boxes moving on a belt, a truck leaving the dock;
  - slow loops, with no bouncy or flashy effects;
  - can always be paused;
  - stays still when `prefers-reduced-motion` is set.

## 10. Voice
- Warm, plain-spoken and practical. For example: "You focus on selling. We'll look after the storing, picking, packing and dispatching."
- No jargon, no hard sell, and **no invented claims, numbers, clients or certifications**.
- Use Indian English context:
  - ₹ INR, and GST applies;
  - the financial year runs April to March;
  - phone numbers are written as +91 98803 88267.
- **Contact:**
  - `contact@yaanex.in`
  - +91 98803 88267 (phone and WhatsApp)
  - `https://yaanex.in`
- **Locations:** Mumbai, Bengaluru (home market), Chennai and Hyderabad.

## 11. Checklist before you ship anything branded
- [ ] The logo is an untouched file from `dist/logo/`, in the right version for its background.
- [ ] The logo has its clear space and is at least the minimum size.
- [ ] The logo keeps its aspect ratio and has `alt="YaanEx"`.
- [ ] The only colours are palette tokens, and there is no orange text on a light background.
- [ ] The only fonts are Montserrat and Inter. "YaanEx" is spelled correctly everywhere.
- [ ] The favicons, `theme-color` and OG image come from the kit.
- [ ] There are no fake photos and no invented claims, and the contact details match §10.
- [ ] Dark mode, if supported, uses the kit's dark tokens.
- [ ] Reduced motion is respected.

## 12. Where each repo stands
- **`yaanex-brand`:** the master files. The kit is built with `tools/` (see the `yaanex-brand-kit` skill).
- **`yaanex-website`** and **`yaanex-sync`** both use the Orbit kit v2.0 (branch `brand/orbit-v2` in each). Their kit files are **copies** (no submodule). When the kit changes, copy the changed files over under the same names.
  - **Website:**
    - `assets/brand/yaanex-horizontal-{full-colour,reversed}.svg`: the header swaps between them by theme; the footer always uses reversed.
    - `assets/brand/yaanex-icon-full-colour.{svg,-512.png}`
    - `assets/icons/`: favicons and `site.webmanifest`, with paths `/assets/icons/…`. Bump `?v=2` in the page heads when the icons change.
    - `assets/img/og-image-1200x630.png`
  - **Sync:**
    - `packages/brand/assets/yaanex-horizontal-{full-colour,reversed}.svg`: the sidebar, next to the "SYNC" label.
    - `yaanex-horizontal-tagline-full-colour.svg`: the login page.
    - `yaanex-horizontal-full-colour-1024.png`: PDF exports, using `brand.pdfLogoRatio`.
    - `apps/web/public/`: favicons and `site.webmanifest`.
    - `brand/YaanEx-Brand-Guidelines.pdf`
  - The old v1 cube files are kept in the `archive-v1/` folders. Never use them again.
  - Both repos use the kit's semantic token names:
    - text: `--text-primary`, `--text-secondary`, `--text-link`, `--text-on-action`, `--text-on-cta`
    - surfaces and borders: `--surface-page`, `--surface-card`, `--surface-raised`, `--border-default`, `--border-strong`
    - actions: `--action-primary`, `--action-cta`
    - palette: `--yx-light-grey`

    They also have a few extras of their own: `--text-strong`, `--text-accent`, `--surface-soft`, `--action-primary-soft`/`-hover` and `--action-cta-soft`.
  - Each repo's own `yaanex-company` skill holds the project-specific details: its file locations, the services list and any repo-only tokens.
  - When this skill and a repo's `yaanex-company` skill disagree, the kit (this skill) wins on the logo, colours and type. Update the repo skill to match.
