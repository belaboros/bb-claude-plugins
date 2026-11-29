# Color scheme: dark blue architecture diagram

Source: [reference/sample.html](reference/sample.html) and [reference/sample.png](reference/sample.png), extracted 2026-11-29. Hex values come from the original's CSS custom properties. I checked them against the screenshot with `palette.py`: the top measured colors were `#0E112E` 21 %, `#141739` 17 %, `#191D43` 15 % and `#0C0F24` 10 %, all at hue 232–236°.

## Character

- **Temperature:** cool. Every neutral is indigo/navy at hue ~234°. There is no neutral grey.
- **Saturation:** dark surfaces are moderately saturated (S ~50 %). Text is a desaturated lavender-white.
- **Value range:** everything structural is very dark (L 9–19). Only text and the few accents are light.
- **Harmony:** monochrome indigo with one periwinkle accent. Green, blue and violet appear only as small role or state signals.
- **Finish:** mostly flat. The exceptions are a soft radial glow at the top of the canvas, a faint vertical gradient in the header band and a periwinkle glow around the one active box.

## Surfaces (darkest → lightest)

| Token | Hex | Role in the diagram |
|---|---|---|
| `--bg-0` | `#0A0C24` | canvas (radial glow `#1A1C4A` at the top) |
| `--bg-3` | `#0C0E26` | boxes: actor card, core components, service cards |
| `--bg-1` | `#0E1030` | frame panel, external-system pills |
| `--bg-hl` | `#10133A` | core component that takes part in this step |
| `--bg-2` | `#14163A` | core container, service lanes |
| header | `#191B4A → #12143A` | header band gradient, bottom border `#23265A` |
| `--bg-active` | `#1B2258` | the one "now" box |
| `--chip` | `#23264F` | code chips |

## Lines

| Token | Hex | Role |
|---|---|---|
| `--line-soft` | `#1E2150` | borders of quiet core components |
| `--line` | `#262A5E` | default borders: frame, service cards, pills |
| `--conn` | `#34387A` | connector lines |
| `--accent` | `#8EA2FF` | the live connector (dashed, 2.5 px) |

## Text

| Token | Hex | Role |
|---|---|---|
| `--text-hi` | `#F3F4FF` | titles, names, chip text |
| `--text` | `#D5D8F0` | column labels, pill labels |
| `--text-mid` | `#A9ADD0` | subtitle, descriptions, icon strokes |
| `--text-lo` | `#8A8EB8` | legend |
| `--text-off` | `#4A4E78` | "Not needed" |

## Roles

| Token | Hex | Marks |
|---|---|---|
| `--user` | `#2F7FE6` | the human actor (avatar gradient `#5A9BF0 → #2F7FE6 → #2468C4`, legend swatch) |
| `--core` | `#6F6BE8` | 2 px border of the central system |
| `--core-icon` | `#7C5CFF` | violet icon box of the central system |
| `--accent` | `#8EA2FF` | "now": active border and glow, step pill, WORKING badge, actor card border, highlighted component border |
| `--accent-glow` | `rgba(142,162,255,.35)` | 18 px glow around the active box |
| `--accent-ink` | `#0B0E2E` | text on periwinkle fills |

## States

| State | Tile | Badge | Meaning |
|---|---|---|---|
| done | `#173F2E` / `#6EE7A0` | same | finished its part earlier in the journey |
| working | `#3B57D9` / `#FFFFFF` | `#8EA2FF` / `#0B0E2E` | acting now (the active box) |
| engaged | `#2A2D4A` / `#A9ADD0` | `#262E6E` / `#A5B4FC` | part of the journey but not finished (waiting or later) |
| retrying *(derived)* | `#3D2E17` / `#F5B455` | same | retrying or compensating |
| failed *(derived)* | `#3F1D25` / `#F87171` | same | failed and the saga rolls back |
| not needed | `#1E2040` / `#4A4E78` | text only `#4A4E78` | not used by this journey; whole lane at 35 % opacity |

The green `--success` `#4ADE80` is used only for the title of a highlighted core component.

## Usage rules

- Keep the mix at roughly 85 / 10 / 5: navy surfaces, lavender text, then accent and state colors.
- Show depth by stepping surface lightness (`bg-0` → `bg-3/1` → `bg-2` → `bg-active`), not with shadows.
- Exactly **one** box per diagram gets `--bg-active` plus the glow, and exactly one connector is periwinkle.
- Put state colors only on small things: tiles, badges, a component title. Never fill a large area with green, red or blue.
- Don't recolor inactive lanes; drop the whole lane and its connectors to 35 % opacity.
