---
name: yaanex-company
description: Facts, voice and brand identity of YaanEx Pvt. Ltd., the Indian 3PL warehousing and fulfilment company this website is for. Load before writing or changing any copy, page, meta description, colour, font, logo use or contact detail on the site.
---

# YaanEx: company and brand

This is the website's own copy of the brand facts. Edit it here when the business or brand changes (the YaanEx Sync repo keeps a separate copy for the app; do not edit that one from this repo).

## Who they are
- **YaanEx Pvt. Ltd.**: third-party logistics (3PL) warehousing and fulfilment partner for businesses across India.
- **What the name means:** **Yaan** is Sanskrit for vehicle, vessel or journey; **Ex** stands for express. Together: getting your goods on their way, quickly. Use this exact line when explaining the name (website About page, decks, social bios, PR). The wordmark splits the same way: "Yaan" in navy, "Ex" in orange. Logo ideas built on it (vehicle, wheel/chakra, journey, express chevrons) are in `.design/brand-kit/` round 6.
- Main tagline: **"Built on trust. Defined by solutions."** Other approved lines: "Same people. Further possibilities.", "India moves with trust", "Moving India Forward", "From warehouse to what's next".
- Positioning: "You focus on selling. We'll look after the storing, picking, packing and dispatching."
- Values: clear conversations, care in the details, room to grow.

## Network
Mumbai (West), Bengaluru (South, the home market and main SEO focus), Chennai and Hyderabad (South).

## Services (one landing page each, `/<slug>/`)
| Slug | Name on the site |
|---|---|
| `3pl-warehousing` | 3PL Warehousing |
| `retail-warehousing` | Retail Warehousing |
| `inventory-management` | Inventory Management |
| `b2b-fulfilment` | B2B Fulfilment |
| `pick-and-pack` | Pick and Pack |
| `order-processing-dispatch` | Order Processing and Dispatch |
| `ecommerce-fulfilment` | E-Commerce Fulfilment |
| `returns-management` | Returns Management |

The list lives in `assets/js/components.js` (`SERVICES`, used by the header dropdown and footer) and the page content in `tools/service_pages_data.py`. Keep both in step.

## Customers
D2C brands, e-commerce sellers, B2B businesses, manufacturers, distributors, retailers, consumer product companies (apparel, consumer goods, personal care).

## How it works (customer-facing process)
1. Tell us about your business (what you sell, channels, order volume).
2. Send us your stock. We receive and organise it.
3. Orders come in. We process them and pick from your stock.
4. Packed and ready to go. Orders are prepared for dispatch.

## Contact
- Email `contact@yaanex.in`, phone/WhatsApp `+91 98803 88267`, web `https://yaanex.in`.
- On the site these come only from the `SITE` object in `assets/js/components.js` (inline numbers use `<a data-yx-phone>`). The contact form's mailto address in `assets/js/script.js` and the JSON-LD blocks in page heads repeat them; update all three together.

## Voice
- Warm, plain-spoken, practical ("Less juggling. More getting on with it."). No jargon, no hard sell, no invented claims or numbers.
- Spelling: the site mixes "fulfillment" (home page, SEO keywords) and "fulfilment" (service names, slugs). Match the surrounding text; never rename a slug.
- Currency ₹ INR, GST applies, financial year April–March.

## Brand identity
Source of truth: the brand guidelines (`brand/YaanEx Brand Guidelines.pdf` in the YaanEx Sync repo) and the colour sheet. Some hex codes printed on the sheet are typos; the RGB values are correct and are what the tokens use.

| Name | Hex | Token | Use |
|---|---|---|---|
| YaanEx Navy | `#0F3460` | `--yx-navy` | primary: headings, dark bands, primary buttons |
| YaanEx Orange | `#FF7A00` | `--yx-orange` | primary: CTAs, markers, highlights (sheet prints "#F7403") |
| Amber | `#F6A623` | `--yx-amber` | accent (sheet prints #F64623) |
| Sky Blue | `#2E86DE` | `--yx-sky` | accent; links and focus in dark mode (sheet prints #2E66DE) |
| Charcoal | `#2D3748` | `--yx-charcoal` | body text; text on orange |
| Grey | `#6B7280` | `--yx-grey` | muted text |
| Light Grey | `#E5E7EB` | `--yx-grey-light` | lines |
| Green / Pending / Red | `#16A34A` / `#F69E0B` / `#DC2626` | `--yx-green` / `--yx-pending` / `--yx-red` | status only |

- Never use orange for body text on a light background (contrast). Text on an orange surface is charcoal.
- **Type:** Montserrat for headings (H1 Bold 48/56, H2 SemiBold 32/40, H3 SemiBold 24/32), Inter for body (Regular 16/24), captions and data Inter Medium 14/20 with tabular numerals. Both load from Google Fonts. This overrides the generic "avoid Inter" advice in the `frontend-design` skill.
- **Logo (Orbit, brand kit v2.0):** a navy isometric cube (the parcel) split into three faces by a white "Y", circled by one tilted orange orbit (the journey, *Yaan*) carrying an orange dot (express, *Ex*). The orbit passes behind the cube at the top and in front of it at the bottom. Wordmark "Yaan" navy + "Ex" orange, Montserrat Bold; tagline "Built on trust. Defined by solutions."
  - Lock-ups: horizontal, horizontal + tagline, stacked, stacked + tagline, icon, wordmark. Versions: full colour (white/light backgrounds), reversed (white cube and "Yaan", orange orbit and "Ex", on navy/dark), navy, white and black (one colour).
  - Clear space = the height of the wordmark's "r" on every side. Minimum sizes: horizontal 120 px / 30 mm wide, stacked 72 px / 18 mm, icon 32 px / 8 mm.
  - Never stretch, recolour, rotate, add effects, outline, rearrange, or place on a busy background (put it on a plain navy or white panel).
  - Orange on white is 2.61:1: fine for the logo and decoration, never for text.
  - Master files: the private `yaanex-brand` repo, `dist/` (logo, icons, social, colour, type, stationery, guidelines). Website and Sync use copies of them (branch `brand/orbit-v2`); see `yaanex-branding` §12.
- **Motif:** diagonal navy and orange "shards" (a skewed navy bar, a gap, then an orange bar). Decorative only.
- The previous website palette (teal, coral, gold, Georgia serif) is retired. Do not bring it back.

## Imagery
- **Never show AI-generated or stock photos as if they were YaanEx's own warehouse, team or offices.** Visitors take photos as evidence; fake ones break "Built on trust".
- Until real photos exist, the site uses **brand illustrations**: flat SVG on YaanEx Navy, light line art, orange accents and the shard motif, with faceless people. Their alt text starts with "Illustration:".
- **Motion style:** calm, practical and on-brand: the work moving (boxes on a belt, a truck leaving the dock, stock put away). Slow loops, no bounce-heavy or flashy effects, nothing that looks like a game. Visitors can always pause it, and it stays still for anyone who asks their device for reduced motion.
- Real photos, when available: well lit, uncluttered, real YaanEx staff and stock (with consent), no visible client brands or customer data on labels, no faces of people who have not agreed. Swap them into the same slots (see `yaanex-website-architecture` → Images).

## How the brand is applied in code
Colour, type, spacing, radius, shadow and motion values are tokens in `assets/css/tokens.css`, the only file allowed to hold raw colour values. Everything else uses `var(--…)`. See the `yaanex-website-architecture` skill.
