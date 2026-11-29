# Color scheme: dark blue web app

Source: `sample.html` / `sample.png` (an order-orchestration "step" screen), extracted 2026-11-29.
Hex values come from the sample's CSS custom properties and were checked against the screenshot with `palette.py` (top measured colors `#0E112E` 20 %, `#141739` 14 %, `#0C0F24` 10 %, `#1B1F46` 8 %, all hue 232-236°).

## Character

- **Temperature:** cool. Every neutral is an indigo/navy at hue ~234°; there is no neutral grey.
- **Saturation:** dark surfaces are moderately saturated (S ~50 %), text is a desaturated lavender-white.
- **Value range:** very dark (L 9-19) for everything structural; light only for text and the few accents.
- **Harmony:** monochrome indigo plus one periwinkle accent; green, blue, violet only as small state signals.
- **Finish:** mostly flat. Exceptions: a soft radial glow at the top of the canvas, a faint vertical gradient in the header band, and a periwinkle glow around the one active element.

## Surfaces (darkest → lightest)

| Token | Hex | Role |
|---|---|---|
| `--bg-0` | `#0A0C24` | page / canvas background |
| `--bg-3` | `#0C0E26` | inner cards (services, sub-components, user card) |
| `--bg-1` | `#0E1030` | outer frame panel, tool pills |
| `--bg-2` | `#14163A` | lanes, core container |
| `--header` | `#161843` | header band (gradient `#191B4A → #12143A`) |
| `--bg-active` | `#1B2258` | the active / working card |
| `--chip` | `#23264F` | code chips, raised inline elements |

## Lines

| Token | Hex | Role |
|---|---|---|
| `--line-soft` | `#1E2150` | borders of quiet cards |
| `--line` | `#262A5E` | default borders, frame border, pill borders |
| `--conn` | `#34387A` | connector lines between boxes |

## Text

| Token | Hex | Role |
|---|---|---|
| `--text-hi` | `#F3F4FF` | titles, names, chip text |
| `--text` | `#D5D8F0` | default text, column labels, pill labels |
| `--text-mid` | `#A9ADD0` | descriptions, subtitles, icons |
| `--text-lo` | `#8A8EB8` | legend, captions |
| `--text-off` | `#4A4E78` | disabled / "not needed" |

## Accents and states

| Token | Hex | Role |
|---|---|---|
| `--accent` | `#8EA2FF` | periwinkle: active border, step pill, "working" badge, active connector |
| `--accent-glow` | `rgba(142,162,255,.35)` | glow around the active card |
| `--core` | `#6F6BE8` | border of the central / core container |
| `--core-icon` | `#7C5CFF` | violet icon box of the core container |
| `--user` | `#2F7FE6` | the human actor (avatar, legend swatch) |
| `--work` | `#3B57D9` | initials tile of the working item |
| `--success` | `#4ADE80` | highlighted sub-component titles |
| `--success-bg` / `--success-fg` | `#173F2E` / `#6EE7A0` | "done" badge and tile |
| `--info-bg` / `--info-fg` | `#262E6E` / `#A5B4FC` | "engaged" badge |
| `--warn` | `#F5B455` | warnings (defined, unused in the sample) |
| `--danger` | `#F87171` | errors (defined, unused in the sample) |

## Usage rules

- Roughly 85 / 10 / 5: navy surfaces, lavender text, accent and state colors.
- Depth comes from stepping surface lightness (`bg-0` → `bg-3/1` → `bg-2` → `bg-active`), not from shadows.
- Exactly **one** element per screen gets the periwinkle glow: the thing happening "now".
- State colors only on small things: badges, initials tiles, a sub-card title. Never fill a large area with green or blue.
- Inactive items are not recolored; the whole row drops to 35 % opacity.
