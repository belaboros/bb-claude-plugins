# Design guide: dark blue architecture diagram

How to draw one step of a user journey through a system: who started it, which central system coordinates it, which services and external systems take part, and which one acts right now. A multi-step journey becomes a series of these diagrams with an identical layout.

Colors: [color-scheme.md](color-scheme.md). Fonts: [fonts.md](fonts.md). Tokens and classes: [style.css](style.css). Example: [sample.html](sample.html) / [sample.png](sample.png).

## What a diagram says

Each diagram answers three questions, in this reading order:

1. **What happens now?** The header: "Step N", a present-tense title and a subtitle with concrete values.
2. **Who is involved?** The frame, read left to right: actor → core system → services → external systems.
3. **Where is the action?** One glowing box and one dashed periwinkle connector. Everything else shows its state: done, engaged, or dimmed because this journey doesn't need it.

## Canvas and layout

```
┌ .screen (924 px wide, height follows content) ─────────────────────────────┐
│ .header   [Step 4]  Title                                                   │
│                     Subtitle, 1–2 lines                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│ ┌ .frame ─────────────────────────────────────────────────────────────────┐ │
│ │ CUSTOMER    ORDER ORCHESTRATOR      DOMAIN SERVICES   EXTERNAL SYSTEMS  │ │
│ │                                   ┌ .lane ──────────────────────────┐   │ │
│ │           ┌ .core ──────────┐  ╱──│ .svc [CS] Cart Service  ──( pill )│ │
│ │ ┌.actor┐  │ ▣ Name          │ ╱   └─────────────────────────────────┘   │ │
│ │ │ (LH) │──│ .sub   .sub     │╌╌╌╌ .lane with .svc.active (glow)         │ │
│ │ │ name │  │ .sub   .sub     │ ╲   .lane …                                │ │
│ │ └──────┘  └─────────────────┘  ╲─ .lane.off (35 %)                       │ │
│ │ ■ legend  □ legend  □ legend  ▪ legend  ╌ Triggered now                  │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

- **Canvas** `.screen`: 924 px wide (`--screen-w`). Its height follows the content, so add lanes freely; 4–7 lanes fit best. Background is `--bg-0` with a radial glow at the top left.
- **Header** `.header`: a vertical gradient band with a 1 px bottom border. Step pill on the left, title and subtitle to its right.
- **Frame** `.frame`: inset 16 px below the header and 14 px from the sides, `--bg-1`, 1 px `--line` border, 14 px radius. A three-column grid: `--col-actor` (122) · core (rest) · `--col-lanes` (406), with a legend row below.
- **Columns** `.col`: each has its uppercase `.col-label` on top. The lanes column has two labels (`.lane-labels`): one over the service cards and one over the external pills. The actor card and the core are vertically centered against the lanes.
- **Core** `.core`: a 2-column grid of components (`.subs`). Their minimum height `--sub-min-h` (176 px for 4 components with 6 lanes) is tuned so the core is about 85 % as tall as the lanes. With 6 components use ~110 px; with 2, ~240 px.
- **Lanes** `.lanes`: stacked with 8 px gaps. Each `.lane` is a `--bg-2` strip holding the service card (`--svc-w` 190 px) and, 36 px to its right, its external-system pills.
- **Connectors**: straight lines drawn by the wires script from the boxes' real edges. They run actor → core, core → each service card, and service card → each of its pills. Lines fan gently toward their target; the live line runs straight across.
- **Legend** `.legend`: the last row of the frame. It shows one swatch per box kind used, plus the dashed line.

To fit long names, override the geometry tokens in a second `:root{}` block (e.g. `--screen-w:1040px; --col-lanes:460px; --svc-w:210px`). Don't edit the pasted stylesheet.

## Components (class names in style.css)

| Component | Markup | Notes |
|---|---|---|
| Step pill | `.step-pill` | "Step N". Periwinkle fill, dark ink text. |
| Title / subtitle | `h1.title`, `p.subtitle` | see Voice |
| Actor card | `.actor#actor` > `.avatar`, `.actor-name`, `.actor-via`, `.chip` | 1.5 px periwinkle border. The chip holds the action that started the journey (`▶ place order #A-20931`). |
| Core container | `.core#core` > `.core-head` (`.icon-box` + name), `.subs` | 2 px violet border. Exactly one core per diagram. |
| Core component | `.sub` > `h4`, `p`, optional `.chip` | The chip sits at the bottom. Add `.hl` when the component takes part in this step: accent border and green title. |
| Service lane | `.lane` > `.svc`, `.ext` | Add `.off` to the lane for "not needed". |
| Service card | `.svc#svc-xx` > `.svc-row` (`.tile.<state>` + `.svc-name`), `.badge.<state>`, optional `.chip` | The working service carries a chip naming the call (`▶ payment.authorize`). |
| External pill | `.ext-pill#ext-xx` > icon `svg` + `span` | Outline icon in `--text-mid`. Two or more pills in a lane shrink to 30 px automatically. |
| Active box | add `.active` to `.svc`, `.sub` or `.actor` | `--bg-active`, periwinkle border, 18 px glow. **One per diagram.** |
| Code chip | `.chip` | Monospace on `--chip`. `▶` starts an action, `✓` ends a passed check, `→` points to a next step. |
| Connectors | `<svg class="wires">` + `WIRES` list | `.wire` normal, `.wire.off` dimmed (automatic), `.wire-now` dashed periwinkle. |
| Legend swatches | `.sw.sw-actor`, `.sw-core`, `.sw-svc`, `.sw-ext` (+ `.sw-warn`, `.sw-error`) | plus an inline dashed-line SVG for "Triggered now" |

## States

| State | Tile + badge | When |
|---|---|---|
| **Done** | `.tile.done` + `.badge.done` | finished its part in an earlier step |
| **Working** | `.tile.work` + `.badge.working` + `.svc.active` | the service acting in this step |
| **Engaged** | `.tile.eng` + `.badge.engaged` | part of this journey but not finished: waiting for its turn, or holding something open |
| **Retrying** *(derived)* | `.tile.warn` + `.badge.warn` | retrying, or compensating during a rollback |
| **Failed** *(derived)* | `.tile.error` + `.badge.error` | failed; the next step usually shows the rollback |
| **Not needed** | `.tile.off` + `.badge.off` on a `.lane.off` | never used by this journey; dimmed in every step |

## Multi-step journeys

A journey is a series of diagrams, one per step, meant to be flipped through like slides.

- **Same cast, same places.** Every step shows the same actor, core components, services and external systems, in the same order and at the same canvas size. Only states, highlights, chips, the header and the live connector change.
- **States move forward.** A service is `engaged` before its turn, `working` (active) in its step and `done` afterwards. On failure it shows `failed`; the following step shows rollback work as `retrying` and puts the active glow on the compensating service.
- **The live connector follows the action.** It runs actor → core in a step the actor starts, core → service while a service works, and core → actor when the journey reports back. In that last case, put `.active` on the actor card.
- **When the core itself acts** (e.g. validation before any service is called), put `.active` on that core component instead of a service. The live connector is then the one leading into the core.
- **Chips carry the thread.** The Saga-Manager-style chip counts the steps (`step 4/7 → Payment`). The actor chip keeps the original action in every step.
- **File names** sort in order: `step-01-place-order.html`, `step-02-…`.

## Iconography

Use outline icons only: 24-unit viewBox, stroke 1.6–2, round caps and joins, Lucide/Feather style. Strokes are `--text-mid` on dark, white inside the violet core icon box. Define each icon once as an SVG `<symbol>` and `<use>` it. The core icon matches its role: a node graph for an orchestrator, a shield for a gateway, stacked bars for a queue, a cylinder for a database. External pills use a wrench by default, or a fitting icon (database, cloud, credit card). No emoji, logos or icon fonts.

## Voice

- **Title:** a present-tense sentence of what happens now, naming the actor ("Payment Service authorizes the card").
- **Subtitle:** what already happened, then what happens now and why, with concrete values (€149.90, order IDs, timeouts).
- **Names:** Title Case nouns. Services ≤ 16 characters, external systems ≤ 18.
- **Descriptions:** 2–3 terse noun fragments joined by ` · ` ("Fraud rules · spend limits · audit").
- **Chips:** realistic identifiers (`payment.authorize`, `stock.reserve`, `order #A-20931`).
- **Names of people and products** are fictional (Lena Hofmann, ShopNova). Use technology names (Redis, Stripe) only as plain text labels, never as logos.

## Do / Don't

**Do**
- Keep every surface on the indigo ramp, and show nesting by stepping lightness.
- Give exactly one box the glow and exactly one connector the dashed periwinkle line.
- Keep the layout identical across the steps of a journey.
- Keep lanes for services the journey doesn't use, dimmed. They show the system is bigger than this flow.
- Make every box style that appears show up in the legend.
- Keep copy short so nothing wraps awkwardly or overflows.

**Don't**
- Use grey, black or white surfaces, or a light mode.
- Add drop shadows, gradients on boxes, or a second glowing element.
- Draw curved, crossing or arrow-headed connectors. Lines are straight, short and edge to edge.
- Fill large areas with state colors.
- Mix in other font families, emoji or logos.

## Confidence

All colors, sizes, radii and spacing come from the original's CSS and match its screenshot. These parts were added to make the style reusable and are not in the original:

- the grid/flex layout, geometry tokens and wires script, which replace the original's absolute coordinates
- the `retrying` and `failed` states and their colors
- the `--bg-hl` token, which the original used as an inline value
- `.active` on actor or core components, and the multi-step rules
