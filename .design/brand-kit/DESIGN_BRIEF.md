# Design brief: YaanEx brand kit v2.0

**Goal.** Build one complete, consistent set of brand files for YaanEx Pvt. Ltd., an Indian 3PL warehousing and fulfilment company. The website, Sync, print, social media and partners can all use it without redrawing anything.

**Logo (approved).** The logo is "E1 Orbit":
- a navy isometric cube (the parcel), split by a white "Y";
- one tilted orange orbit (the journey, *Yaan*);
- an orange dot on the orbit (express, *Ex*).

The orbit is a single colour so it has no seams. The wordmark is "Yaan" in navy and "Ex" in orange, set in Montserrat Bold. The tagline is "Built on trust. Defined by solutions."

**Audience.** The audience is e-commerce brands, D2C sellers and B2B shippers, plus printers, agencies and developers who need the files.

**Constraints.**
- Use palette colours only.
- Logo artwork is outlined paths only, so it renders identically everywhere.
- Fonts are under the OFL licence.
- Everything is reproducible from `tools/` inside a Podman container, with no host installs.
- The kit stands alone for now. The website and Sync are switched over later.

**Deliverables.**
- Logo:
  - 6 lock-ups × 5 colour versions;
  - each in SVG, PDF and PNG at 512, 1024 and 2048 px.
- Web and app icons: favicons, app icons and the web manifest.
- Social images: covers, avatars and the link preview image.
- Colour:
  - tokens in DTCG JSON and CSS;
  - GPL and ASE palettes;
  - a swatch sheet.
- Type: the fonts and a type scale.
- Stationery:
  - business card;
  - letterhead;
  - invoice header;
  - slides;
  - email signature.
- Brand guidelines as a PDF and a web page.

**Success.**
- `tools/check_kit.py` passes.
- All required WCAG 2.2 contrast pairs pass.
- Each output was reviewed visually.
