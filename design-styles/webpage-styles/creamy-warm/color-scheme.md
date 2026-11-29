# Color scheme: warm editorial

Source: <https://anthropic.skilljar.com/claude-101>, captured 2026-11-29 (browser mode).

## Palette

| Hex | Role | Share | Name |
|---|---|---|---|
| `#FAF9F5` | dominant: page background | ~70 % | warm cream |
| `#F0EEE6` | secondary: panels, cards | ~10 % | oat |
| `#141413` | ink: text, primary buttons, footer band | ~10 % | warm near-black |
| `#D1CFCA` | neutral: hairline dividers | small | pebble |
| `#B0AEA5` | neutral: strong rules, input borders | small | stone |
| `#87867F` | neutral: muted text | small | driftwood grey |
| `#4D4D4D` | neutral: secondary text | small | graphite |
| `#E3DACC` | accent: illustration fill | small | parchment |
| `#0164CC` | accent: outline icon button | tiny | link blue |

Measured with `palette.py` (screenshot area) and the browser's computed styles (`reference/extracted.json`). `#E3DACC` was read from the illustration in the screenshot.

## Character

- **Temperature:** warm. Every neutral leans slightly yellow-brown (hue 40-60°); there is no pure grey in the core palette.
- **Saturation:** very low. The only saturated color is the small blue icon button.
- **Value range:** high contrast between ink (`#141413`, L 8) and cream (`#FAF9F5`, L 97). Everything else sits in light tints.
- **Harmony:** near-monochrome warm neutrals, ink as the only strong color.

## Light and finish

Flat. No shadows, no gradients, no photography. Illustrations are hand-drawn thick black outlines with one flat parchment fill, drawn straight on the cream background. Paper-like, editorial, quiet.

## Usage rules

- About 80 / 15 / 5: cream background, oat panels, ink for type and the one primary action.
- Primary actions are solid ink with white text; never colored.
- Separate content with hairlines (`#D1CFCA`) and whitespace, not boxes or shadows.
- Keep the blue to small functional details (icon button, focus ring). Never use it for large areas.
- The dark ink band is used once, for the footer.

## UI roles (tokens in style.css)

| Token | Hex |
|---|---|
| `--color-bg` | `#FAF9F5` |
| `--color-surface` | `#F0EEE6` |
| `--color-surface-raised` | `#FFFFFF` |
| `--color-border` | `#D1CFCA` |
| `--color-border-strong` | `#B0AEA5` |
| `--color-text` | `#141413` |
| `--color-text-secondary` | `#4D4D4D` |
| `--color-text-muted` | `#87867F` |
| `--color-primary` | `#141413` |
| `--color-primary-hover` | `#3D3D3A` |
| `--color-primary-contrast` | `#FFFFFF` |
| `--color-secondary` | `#141413` |
| `--color-accent` | `#E3DACC` |
| `--color-inverse-bg` / `-text` / `-muted` | `#141413` / `#FAF9F5` / `#87867F` |
| `--color-info` | `#0164CC` |
| `--color-success` | `#5B7A4F` (derived) |
| `--color-warning` | `#B8862F` (derived) |
| `--color-danger` | `#B5483B` (derived) |

"Derived" colors don't appear on the source page. They were chosen as muted, warm-leaning status colors that sit quietly on cream.

## Generation prompt

> Warm editorial illustration on a soft cream paper background (#FAF9F5). Hand-drawn, slightly wobbly thick black ink outlines (#141413) with a single flat fill in warm parchment beige (#E3DACC); optional oat-colored panels (#F0EEE6). Minimal, calm, generous empty space, flat color with no gradients, no shadows, no texture beyond a clean paper feel. Muted warm greys (#87867F, #D1CFCA) for secondary details.

**Negative prompt:** saturated colors, neon, gradients, drop shadows, glossy 3D, photorealism, cool blue-grey neutrals, busy backgrounds, thin hairline vector art.

## Sources

- `reference/page-viewport.png`, `reference/page-full.png`, `reference/page-mobile-*.png`
- `reference/extracted.json`
