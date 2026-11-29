# Design guide: dark blue web app

A dark, indigo-navy web-app look for explanatory mock screens: a step header that says what is happening, then a framed diagram or app view where one element is highlighted as "happening now". Built from `sample.html` / `sample.png`. Colors: [color-scheme.md](color-scheme.md). Fonts: [fonts.md](fonts.md). Tokens and classes: [style.css](style.css).

## Canvas and layout

- **Fixed canvas:** `.screen`, 924 × 728 CSS px (`--screen-w`, `--screen-h`), `overflow:hidden`, radial glow `#1A1C4A` at the top-left third fading to `--bg-0`. Change the size per mock, but keep a fixed canvas so screenshots are stable.
- **Header band:** full width, ~106 px tall, vertical gradient `#191B4A → #12143A`, 1 px bottom border `#23265A`. Left: a periwinkle "Step N" pill. Right of it: title (20/600) and a one- or two-sentence subtitle (16/1.45, `--text-mid`) that explains the moment.
- **Frame:** below the header, 14 px inset from the canvas edges, `--bg-1` panel with 1 px `--line` border and 14 px radius. Everything else lives inside it.
- **Columns:** the frame is read left → right, each column topped by an uppercase, widely spaced column label (13/700, 0.18em). Typical flow: actor → central system → services → external dependencies.
- **Legend:** one row at the bottom of the frame, 12.5 px `--text-lo`, 12 px swatches that repeat each box style used on the screen.
- **Density:** compact. Gaps 4-12 px inside cards, 8 px between lanes, 14-16 px padding in containers. Text never fills a box edge to edge.
- **Positioning:** the sample places blocks absolutely (`.abs` + `left/top/width/height`) so SVG connectors can hit exact coordinates. Use flex/grid inside blocks; use absolute positioning for diagram blocks that connectors point to.

## Shape

| Element | Radius | Border |
|---|---|---|
| Status badge | 4 px | none |
| Chip, initials tile, button, input | 6 px | none / 1 px `--line` |
| Card, sub-card | 10 px | 1 px `--line` (`--line-soft` for quiet) |
| Lane, person card | 12 px | none / 1.5 px `--accent` |
| Frame | 14 px | 1 px `--line` |
| Core container | 16 px | **2 px `--core`** |
| Pills, step pill | 999 px | 1 px `--line` / none |

No drop shadows. The only "shadow" is the active glow: `0 0 0 1px var(--accent), 0 0 18px var(--accent-glow)`.

## Components (class names in style.css)

- **Step pill** `.step-pill`: periwinkle fill, dark ink text, "Step 4".
- **Person card** `.person`: centered circular gradient avatar with initials (`.avatar`), name, "via <channel>" line, and a code chip with the action they took. Periwinkle 1.5 px border.
- **Core container** `.core`: the one central system. 2 px violet border, `--bg-2` fill, header with a 32 px violet icon box (`.icon-box`, white line icon) and the name. Holds a 2 × N grid of sub-cards.
- **Sub-card** `.card.soft` / `.card.hl`: title, short description with ` · ` separators, optional code chip pinned to the bottom. Highlighted sub-cards (`.hl`) get a periwinkle border and a green title (`.card-title.ok`) to show they took part in this step.
- **Service card** `.card`: initials tile (`.tile`) + name on one row, status badge under it, optional chip with the call being made.
- **Active card** `.card.active`: `--bg-active` fill, periwinkle border and glow. One per screen.
- **Lane** `.lane`: `--bg-2` strip that holds one service card on the left and its dependency pills on the right.
- **Dependency pill** `.pill`: rounded-full outline pill with a 15 px outline icon (wrench, database…) and a label; truncate long labels with "…".
- **Initials tile** `.tile.done|work|eng|off`: 2 letters, color by state.
- **Status badge** `.badge.done|working|engaged|off` (+ derived `warn`, `error`): tiny uppercase tag. "Not needed" is just dim text.
- **Code chip** `.chip`: monospace, `--chip` fill, often starts with `▶` (an action) or ends with `✓` (a passed check), may contain `→`.
- **Connectors** `.conn` / `.conn-now`: straight 1.5 px `--conn` lines between box edges, drawn in one full-canvas `<svg>`. The connector into the active element is a 2.5 px periwinkle dashed line (`6 4`). Connectors to inactive rows sit inside a `<g opacity=".35">`.
- **Inactive row** `.off`: the whole lane at 35 % opacity, badge "Not needed".

Derived (not in the sample, same tokens) for app-style screens: `.sidebar` + `.nav-item(.current)` + `.nav-section`, `.btn(.primary|.ghost)`, `.input`, `.tabs` + `.tab(.current)`, `.stat` KPI tiles, `.table` (with `tr.current`), progress `.bar`.

## Iconography

Outline icons only, 24-unit viewBox, stroke 1.6-2, round caps and joins, Lucide/Feather style, `--text-mid` stroke (white inside the violet icon box). Inline them as SVG; no icon fonts, no emoji, no logos.

## Voice

- Title: a full sentence in present tense saying what happens now ("Payment Service authorizes the card").
- Subtitle: what already happened, then what happens now and why, with concrete values (amounts, IDs).
- Labels: Title Case names; descriptions as terse noun fragments joined by ` · `.
- Code chips: realistic identifiers (`payment.authorize`, `order #A-20931`, `step 4/7 → Payment`).
- Use believable fictional names and products (Lena Hofmann, ShopNova); never real brands' logos.

## Do / Don't

**Do**
- Keep every surface on the indigo ramp; step lightness to show nesting.
- Highlight exactly one "now" element with the glow and a dashed periwinkle connector.
- Show progress through states: done (green) → working (periwinkle) → engaged (indigo) → not needed (dimmed).
- Add a legend that explains every box style and the dashed line.
- Keep copy short and concrete so boxes never overflow.

**Don't**
- Use pure grey, black or white surfaces, or light mode.
- Add drop shadows, gradients on cards, or more than one glowing element.
- Fill large areas with green, blue or violet; states stay small.
- Use curved spaghetti connectors or arrowheads everywhere; straight lines, short runs.
- Mix in other font families or emoji.

## Confidence

All colors, sizes, radii and spacing are read from `sample.html`'s CSS and match `sample.png` (3272 × 2528, ~3.54× capture). The `warn`/`error` badge backgrounds, `--accent-ink`, `--work` and every component listed as "derived" are extrapolations, not in the source.
