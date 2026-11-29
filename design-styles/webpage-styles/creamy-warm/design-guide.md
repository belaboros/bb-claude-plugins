# Design guide: warm editorial

Source: <https://anthropic.skilljar.com/claude-101>, captured 2026-11-29 at 1440 px and 390 px wide.
Implementation: [style.css](style.css). Showcase: [sample.html](sample.html).

## Color roles

See [color-scheme.md](color-scheme.md). In short: cream page (`--color-bg`), oat panels (`--color-surface`), warm near-black ink for text and primary actions (`--color-text`, `--color-primary`), hairline dividers (`--color-border`), muted warm grey for meta text (`--color-text-muted`), ink footer band (`--color-inverse-bg`).

## Typography

Two families with distinct jobs: **serif for reading, sans for interface.**

| Use | Original | Substitute (style.css) | Size / line height | Weight | Tracking |
|---|---|---|---|---|---|
| Page title (h1) | Copernicus | Source Serif 4 | 72 / 79 px | 500 | tight (-0.035em) |
| Lead | Tiempos | Source Serif 4 | 24 / 36 px | 400 | -0.025em |
| Body, list rows | Tiempos | Source Serif 4 | 20 / 30 px | 400 | -0.015em |
| Section title (h2) | Styrene A | DM Sans | 32 / 40 px | 400 | -0.02em |
| Panel title, group label (h3/h4) | Styrene A | DM Sans | 16-20 / 24 px | 500 | 0 to +0.02em |
| Nav, buttons, FAQ questions | Styrene B | DM Sans | 16-20 px | 400 | 0 |
| Meta, banner, captions | Styrene B / Tiempos | DM Sans / Source Serif 4 | 14 px | 400 | 0 |

- Measured: 20 px is by far the most common text size; weights are only 400 and 500.
- Sentence case everywhere. Uppercase only in the wordmark.
- The originals (Copernicus, Tiempos, Styrene) are commercial and were not copied. Source Serif 4 and DM Sans are the closest free matches; the display serif looks slightly lighter than Copernicus.

## Spacing and shape

- **Grid:** 8 px, with a 4 px half step. Common values: 8, 16, 24, 32, 48, 80 px.
- **Section rhythm:** large: 80 px vertical padding between sections, one hairline between hero and content.
- **Radii:** 6 px buttons and inputs, 4 px small/icon buttons and badges, 16 px panels/cards.
- **Borders:** 1 px hairlines in `--color-border` (lists), `--color-border-strong` (FAQ rules, inputs).
- **Elevation:** none. The style is completely flat: no shadows.

## Layout

- Full-width notice banner, then a 60 px nav bar: wordmark left, 3 text links right, no background change.
- Hero: two columns (text ≈ 55 %, illustration ≈ 45 %), breadcrumb above a very large serif title, lead paragraph, one primary button plus an icon button, a meta line.
- Content containers: ~1200 px; text-heavy blocks narrow to ~1040 px. Lots of empty space on the right is normal.
- Footer: full-bleed ink band, wordmark, hairline, copyright and social icons.
- Mobile (390 px): single column, title shrinks, nav keeps text links.

## Components

| Component | Look |
|---|---|
| Primary button | solid ink, white sans text, 6 px radius, 48 px tall, generous side padding |
| Secondary button (derived) | transparent with 1 px ink outline |
| Icon button | 48 px square, 1 px blue outline, blue icon, 4 px radius |
| Text link | ink with underline; meta links stay ink inside muted text |
| Panel / card | oat surface, 16 px radius, 32 px padding, no border, no shadow |
| Lined list | serif rows separated by hairlines, small grey ▶ marker |
| Accordion (FAQ) | sans questions in graphite, strong top/bottom rules, `+` on the right |
| Notice banner | info icon, 14 px sans, hairline below, close × on the right |
| Inputs, table, badges, alerts | not on the source page; derived in the same flat, hairline idiom |

## Iconography and imagery

- Icons: simple line icons, ~1.5 px stroke, ink (arrow, close, bookmark, plus).
- Illustration: hand-drawn thick black outline with a flat parchment fill, placed directly on the background, no frame.
- No photos.

## Voice

Plain, friendly, instructional ("Learn how to use … for everyday work tasks"). Short sentence-case labels ("Register | FREE", "Sign In").

## Class reference

| Class | Use for |
|---|---|
| `.container`, `.container--narrow` | page width wrapper (1200 / 1040 px) |
| `.section` | vertical section with 80 px padding; hairline between consecutive sections |
| `.grid` | responsive auto-fit grid of cards or columns |
| `.sans` | switch a block to the UI sans font |
| `.lead` | 24 px intro paragraph |
| `.meta` | 14 px muted text; links inside stay ink |
| `.banner` | thin notice strip at the top of the page |
| `.nav`, `.nav__brand`, `.nav__links` | top navigation bar |
| `.breadcrumb` | path above the page title |
| `.hero`, `.hero__actions`, `.hero__art` | title area with actions and an illustration slot |
| `.btn` + `.btn--primary` / `--secondary` / `--ghost` / `--icon` | buttons; sizes `.btn--sm`, `.btn--lg` |
| `.card`, `.card__title` | oat panel |
| `.list-lines` | hairline-separated list (curriculum style) |
| `.accordion` (with `<details>`/`<summary>`) | FAQ |
| `.badge`, `.badge--dark`, `.badge--accent` | small labels |
| `.alert--info` / `--success` / `--warning` / `--danger` (with `.alert`) | messages |
| `.field`, `.field__hint`, `.field__error`, `.field--error`, `.check` | form fields |
| `.table` | data table |
| `.footer`, `.footer__bottom` | ink footer band |
| `.swatch*` | color swatches (showcase only) |

## Design tokens

Defined in `:root` in [style.css](style.css): `--color-*`, `--font-serif|sans|mono`, `--text-xs` … `--text-4xl`, `--leading-*`, `--tracking-*`, `--weight-*`, `--space-1` … `--space-12`, `--radius-sm|md|lg|xl`, `--shadow-focus`, `--container-width`, `--container-narrow`.

## Do / Don't

**Do**
- Use serif for anything people read, sans for anything they click.
- Keep one solid ink primary action per view.
- Separate with whitespace and hairlines.
- Let the large serif title carry the page.

**Don't**
- Add shadows, gradients or colored backgrounds.
- Use pure white or cool grey as the page background.
- Use saturated color for anything bigger than an icon.
- Put illustrations in framed boxes.

## Reuse prompt

> Build a <page description> as a single HTML file that links `design-styles/webpage-styles/creamy-warm/style.css`. Use only the classes and tokens it defines (see `design-guide.md` in the same folder: class reference and do/don't). Serif for reading text, sans for UI; flat, no shadows; one solid ink primary button per view. Use lorem ipsum or my provided copy, no logos.

## Confidence

- **Measured** (computed styles): background, surface, ink, border and text colors; font families; sizes, weights, line heights, letter spacing; radii; nav and section spacing.
- **Read from screenshots:** parchment accent `#E3DACC`, layout proportions, icon style.
- **Derived** (not on the page): success / warning / danger colors, secondary button, inputs, table, badges, alerts.
- **Substituted:** fonts (see Typography).
- Checked by comparing `reference/sample-viewport.png` with `reference/page-viewport.png` after one round of fixes (wordmark weight, link color in meta text, unframed illustration, title tracking).
