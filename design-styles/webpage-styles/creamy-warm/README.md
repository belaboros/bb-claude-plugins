# Style kit: warm editorial

- **Source:** <https://anthropic.skilljar.com/claude-101>
- **Captured:** 2026-11-29, browser mode (headless Chromium, 1440 px and 390 px)
- **Made with:** `/extract-color-scheme-and-design-guide-from-webpage`

## Files

| File | Contents |
|---|---|
| [sample.html](sample.html) | open in a browser: every color, type style and component |
| [style.css](style.css) | tokens, base styles and components to link from new pages |
| [design-guide.md](design-guide.md) | typography, spacing, layout, components, class reference, do/don't |
| [color-scheme.md](color-scheme.md) | palette, color roles, image-generation prompt |
| `reference/` | screenshots of the source and the sample, measured styles (`extracted.json`); about 1.5 MB, not needed for reuse |

## Font substitutions

The source uses commercial fonts, which were not copied:

- Copernicus, Tiempos (serif) → **Source Serif 4** (Google Fonts)
- Styrene A, Styrene B (sans) → **DM Sans** (Google Fonts)

## Reuse

> Build a <page description> as a single HTML file that links `design-styles/webpage-styles/creamy-warm/style.css`. Use only the classes and tokens it defines (see `design-guide.md` in the same folder: class reference and do/don't). Serif for reading text, sans for UI; flat, no shadows; one solid ink primary button per view. Use lorem ipsum or my provided copy, no logos.

If you move or rename this folder, update the path in the prompt above and in `design-guide.md`.
