# Data Science Academia: brand and logo guide

Preview of every logo: [brand/logo-sheet.png](brand/logo-sheet.png)

## Colours

| Name | Hex | Use |
|---|---|---|
| Navy | `#10263D` | Primary (about 40%): headings, dark backgrounds, primary buttons |
| Soft Teal | `#499A91` | Primary (about 15%): secondary buttons, charts, highlights |
| Muted Gold | `#C9A970` | Accent (about 10%): hover, badges, dividers, premium touches |
| Warm Ivory | `#F6F3EC` | Background (about 30%) |
| Charcoal | `#282D30` | Body text (about 5%) |

Contrast rules:
- Teal on ivory is 3.0:1, so use it for large text and UI only. For small teal text use `#29716A` or `#256A63`.
- Gold on ivory is 2.0:1, so never use it for small text. For small gold text use `#7A5C24` or `#6E5420`.
- On teal buttons use navy text, not white.

Fonts: **Outfit** (bold geometric headings and body) and **Fira Code** (labels, code). Both are in `assets/fonts/`.

## The logo

The mark: the letters "DSA" with rising teal and gold bars, a gold graduation cap on the "A" and an open teal book inside the "A".
The wordmark: "DATA SCIENCE" in bold navy capitals, "ACADEMIA" in spaced gold capitals, and the tagline
"ACADEMIC RIGOUR. REAL-WORLD AI".

| Variant | When to use | Web-ready file (in this repo) |
|---|---|---|
| Horizontal, on light | Website header, letters, quotations, documents on white or ivory | `assets/brand/logo-h-light-master.png` (+ 48/96/144 px webp/png) |
| Horizontal, on dark | Navy footers, dark slides, brochure covers | `assets/brand/logo-h-dark-master.png` (+ sizes) |
| Full horizontal | Large uses where the gold divider should show | `assets/brand/logo-full-light-master.png` / `logo-full-dark-master.png` |
| Vertical (stacked) | Square-ish spaces: posters, social posts, certificates | Designer files only (see below) |
| Emblem | When the name must show but space is narrow | `assets/brand/emblem-light-600.png` / `emblem-dark-600.png` |
| Square mark | Profile pictures, app icon, watermark | `assets/brand/mark-light-512.png` / `mark-dark-512.png` (derived from the emblem) |
| Favicons / app icons | Browser tabs, PWA, Android app | `assets/icons/` |

"Light" means the logo is for light backgrounds (navy letters); "dark" means it is for dark backgrounds (ivory letters).

Ready-made social and listing images (LinkedIn, Google Business, email signature, profile pictures) are made by
`tools/brand_assets.py` into `exports/brand-kit/`. That folder is not in git, so run the script to regenerate it.

## Designer's original files (not in git)

The designer's full-resolution finals are in the folder **`Logo Design/`** at the repo root. It's kept out of git on purpose.
To use them on another computer, copy that folder over by hand (USB or Google Drive, about 16 MB). It contains:
- `Final_PNG_Logo_RGB/` (screen) and `Final_PNG_Logo_CMYK/` (print). Each has Emblem, Horizontal and Vertical in
  Colour-OnLight, Colour-OnDark, Black and White, plus Horizontal with a Gold Divider. Horizontal and emblem PNGs are
  about 20,700 × 4,600 px; vertical PNGs are 1,136 × 1,081 px.
- `Design_Options_DSA_Logo.pdf`, `Base Sketch of the Logo.jpeg`, `Colour Pallette.jpeg`.
- `RENAMED-FILES.txt` maps the designer's "Artboard N" names to the descriptive names.

Still awaited from the designer: a true square icon, a horizontal logo without the tagline, and SVG/vector files. When they
arrive, put them in `Logo Design/Final_PNG_Logo_RGB` and re-run `python tools/brand_assets.py`, then `tools/make_og.py`,
then `tools/build.py`.

## Don'ts

- Don't recolour, stretch or add effects (shadows, outlines) to the logo.
- Don't put the light logo on dark backgrounds or the other way round.
- Don't use emoji in brand material; use outline icons in brand colours.
