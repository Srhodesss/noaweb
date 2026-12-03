# Noa logo: Fused 4

The primary Noa logo pairs the four-lobe symbol with the "noa" wordmark. The symbol is four dots of different sizes fused into one open form, one dot for each of the brain's four lobes. The wordmark is set in Mona Sans Expanded.

Overview: `noa-logo-sheet.png`.

## Files

| File | Use |
|---|---|
| `noa-logo.svg` | Primary logo, graphite. Use this by default. |
| `noa-logo-white.svg` | On dark backgrounds and photos. |
| `noa-logo-black.svg` | Single-colour print, stamps, engraving. |
| `noa-symbol.svg` (plus `-white`, `-black`) | Symbol on its own: avatars, app icon, device, small spaces. |
| `noa-wordmark.svg` (plus `-white`) | Wordmark on its own, where the symbol already appears nearby. |
| `favicon.svg` | Browser tab icon. Turns white automatically in dark browser themes. |
| `png/` | Transparent PNGs: logo at 4000 px wide, symbol at 2048 px, and the logo on light and dark backgrounds at 2400 × 1200. |
| `icons/` | `app-icon-1024.png`, `icon-512.png`, `icon-192.png`, `apple-touch-icon.png` (180), `favicon.ico` (16, 32 and 48), plus individual favicon PNGs. |

Every SVG is a single clean outline: the symbol is one shape, there is no live text, and nothing overlaps. Each file scales to any size and is safe for print, vinyl cutting and embroidery.

## Colour

| | Hex |
|---|---|
| Graphite (logo) | `#1C1F22` |
| Mineral grey (background) | `#E9EBEA` |
| White (reversed) | `#FFFFFF` |

Keep the logo in one colour. Don't put the accent orange on the logo itself. The orange belongs to buttons and highlights.

## Clear space and size

- **Clear space:** keep half the x-height (the height of the "n") clear on every side.
- **Minimum size, full logo:** 72 px wide on screen, 18 mm wide in print.
- **Minimum size, symbol:** 16 px on screen (favicon), 5 mm in print.
- Below those sizes, use the symbol alone.

## Don't

- Stretch, rotate, outline or add effects such as shadows, glows or gradients.
- Rearrange the symbol and the wordmark, or change the gap between them.
- Re-type the wordmark in a font. Always use these files.
- Place the logo on busy backgrounds without enough contrast.

## Construction

`src/build_logo.py` builds every SVG:

1. It outlines "noa" from Mona Sans (width 125, weight 640, tracking −0.02em).
2. It builds the symbol from four circles joined by metaball bridges.
3. It merges everything into clean outlines.
4. It rounds the one tight inner corner of the symbol so the whole shape is smooth.

`src/render_logo.js` renders the PNGs. To rebuild, run these from the repo root:

```bash
python3 brand/logo/src/build_logo.py
```
```bash
node brand/logo/src/render_logo.js
```

## Licence

The wordmark is outlined from Mona Sans, which is under the SIL Open Font Licence 1.1 (licence text: `brand/fonts/OFL-mona-sans.txt`). The OFL allows its glyphs to be used as artwork in a logo. The symbol is original artwork.

Before using the logo publicly, check that it doesn't clash with registered marks, especially in health and wearable technology, where dot-and-bridge symbols are common.
