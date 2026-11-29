# Fonts: dark blue architecture diagram

The style uses system fonts only. Nothing is downloaded, so a diagram stays a single offline file.

| Token | Stack | Used for |
|---|---|---|
| `--font` | `"Segoe UI", Inter, system-ui, sans-serif` | all text except chips |
| `--mono` | `"Cascadia Code", "JetBrains Mono", Consolas, monospace` | code chips (`▶ payment.authorize`, `step 4/7 → Payment`, `risk score 0.12 ✓`) |

**What actually renders:** Windows uses Segoe UI and Cascadia Code. macOS uses Inter if it is installed, else San Francisco via `system-ui`, and the system monospace for chips. All of these are neutral grotesques, so the look survives the swap. For identical screenshots across machines, install Inter and JetBrains Mono locally; don't link web fonts.

## Type scale (CSS px, 924 px wide canvas)

| Role | Size / line height | Weight | Color | Extra |
|---|---|---|---|---|
| Step title | 20 / 1.35 | 600 | `--text-hi` | one line |
| Subtitle | 16 / 1.45 | 400 | `--text-mid` | max 800 px wide, 1–2 lines |
| Core container name | 17 | 600 | `--text-hi` | beside the 32 px icon box |
| Service name | 16 | 600 | `--text-hi` | one line (`nowrap`), ≤ 16 characters |
| Core component title | 15.5 / 1.25 | 600 | `--text-hi`, or `--success` when highlighted | |
| Actor name | 15 / 1.3 | 600 | `--text-hi` | may wrap to 2 lines |
| Description | 13.5 / 1.4 | 400 | `--text-mid` | fragments joined by ` · ` |
| External pill label | 14 | 400 | `--text` | truncated with "…" if too long |
| Step pill | 13 | 600 | `--accent-ink` on `--accent` | "Step N" |
| Column label | 13 | 700 | `--text` | UPPERCASE, letter-spacing 0.18em |
| Code chip | 12.5 / 1.35 | 500 mono | `--text-hi` | |
| Legend | 12.5 | 400 | `--text-lo` | |
| Initials tile | 12 / 30 | 700 | state color | 2 uppercase letters |
| Status badge | 11 | 700 | state color | UPPERCASE, letter-spacing 0.06em |

`reference/sample.png` and `sample.png` are 2× captures (1848 px wide for a 924 px canvas); halve their pixel measurements to get CSS px.
