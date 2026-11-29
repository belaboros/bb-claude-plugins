# Fonts: dark blue web app

The sample uses system fonts only; nothing is downloaded.

| Token | Stack | Used for |
|---|---|---|
| `--font` | `"Segoe UI", Inter, system-ui, sans-serif` | all UI text |
| `--mono` | `"Cascadia Code", "JetBrains Mono", Consolas, monospace` | code chips (`▶ payment.authorize`, `step 4/7 → Payment`) |

**What actually renders:** Segoe UI on Windows; on macOS (where `sample.png` was taken) Inter if installed, otherwise San Francisco via `system-ui`, and Menlo/monospace for the chips. All of these are neutral grotesques, so the look survives the swap. For pixel-identical screenshots across machines, add Inter and JetBrains Mono from Google Fonts and put them first in the stacks.

## Type scale (CSS px, screen 924 × 728)

| Role | Size / line height | Weight | Color | Extra |
|---|---|---|---|---|
| Screen title | 20 px | 600 | `--text-hi` | |
| Subtitle / lead | 16 px / 1.45 | 400 | `--text-mid` | max ~800 px wide |
| Container title (core head) | 17 px | 600 | `--text-hi` | next to 32 px icon box |
| Card name | 16 px | 600 | `--text-hi` | single line, `nowrap` |
| Sub-card title | 15.5 px | 600 | `--text-hi` / `--success` when highlighted | |
| Person name | 15 px | 600 | `--text-hi` | |
| Body / description | 13.5 px / 1.4 | 400 | `--text-mid` | items separated by ` · ` |
| Pill label | 14 px | 400 | `--text` | |
| Step pill | 13 px | 600 | `#0B0E2E` on `--accent` | |
| Column label | 13 px | 700 | `--text` | UPPERCASE, letter-spacing 0.18em |
| Code chip | 12.5 px / 1.35 | 500 mono | `--text-hi` | |
| Legend | 12.5 px | 400 | `--text-lo` | |
| Initials tile | 12 px | 700 | state color | 2 uppercase letters |
| Status badge | 11 px | 700 | state color | UPPERCASE, letter-spacing 0.06em |

The sample PNG is a ~3.5× retina capture (3272 px wide for a 924 px screen); divide pixel measurements by 3.54 to get CSS px.
