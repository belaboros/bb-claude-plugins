# Mock UI style: dark blue web app

A dark indigo-navy web-app look for explanatory mock screens: a "Step N" header that tells what is happening, a framed diagram or app view below it, and exactly one element glowing periwinkle as "happening now".

![sample](sample.png)

- **Source:** `sample.html` and its screenshot `sample.png` (an order-orchestration step screen)
- **Extracted:** 2026-11-29
- **Use with:** `/create-mock-ui` (plugin `bb-visual-style`)

## Files

| File | Contents |
|---|---|
| [sample.html](sample.html) | the original mock, 924 × 728 px canvas, self-contained |
| [sample.png](sample.png) | screenshot of the original (3272 × 2528, ~3.5× retina) |
| [color-scheme.md](color-scheme.md) | every color with its token and role, usage rules |
| [fonts.md](fonts.md) | font stacks and the full type scale |
| [design-guide.md](design-guide.md) | layout, shapes, components, icons, voice, do / don't |
| [style.css](style.css) | tokens and component classes; paste into new mocks |

## At a glance

**Colors.** Everything structural is navy at hue ~234°, stepped by lightness to show nesting:

| | | | | | |
|---|---|---|---|---|---|
| `#0A0C24` canvas | `#0C0E26` cards | `#0E1030` frame | `#14163A` lanes | `#1B2258` active | `#23264F` chips |

Text is lavender-white (`#F3F4FF` titles, `#D5D8F0` body, `#A9ADD0` secondary, `#8A8EB8` captions, `#4A4E78` disabled). One accent, periwinkle `#8EA2FF`, marks the active thing; violet `#6F6BE8` borders the central system; green (`#173F2E` / `#6EE7A0`) means done, indigo (`#262E6E` / `#A5B4FC`) means engaged, blue `#2F7FE6` is the human user.

**Fonts.** System sans (`Segoe UI`, Inter, `system-ui`) for all UI text; monospace (`Cascadia Code`, `JetBrains Mono`, Consolas) for code chips. Title 20/600, body 13.5-16, uppercase column labels 13/700 with 0.18em tracking, tiny uppercase badges 11/700.

**Shape.** Rounded boxes nested inside each other: radius 4 (badges) → 6 (chips) → 10 (cards) → 12 (lanes) → 14 (frame) → 16 (core), pills fully round. 1 px indigo borders, no drop shadows. The one active element gets a periwinkle border and an 18 px glow.

**Layout.** Fixed canvas (924 × 728 by default). Header band on top, framed area below with columns read left to right (actor → central system → services → external systems), straight thin connector lines between boxes, a dashed periwinkle connector into the active box, dimmed rows for things not involved, and a legend at the bottom.

**Voice.** Title is a present-tense sentence of what happens now; subtitle gives context with concrete values. Labels are short noun fragments joined by ` · `; code chips hold realistic identifiers like `▶ payment.authorize`.

## Reuse

Run `/create-mock-ui dark-blue-webapp-UI <describe the screen>`, or paste:

> Build a single self-contained HTML mock screen in the style in `design-styles/mock-UI-styles/dark-blue-webapp-UI/`: paste `style.css` into a `<style>` block and use only its tokens and classes (see `design-guide.md`). Fixed `.screen` canvas, header band with a "Step N" pill, title and subtitle, a framed area below, one active element with the periwinkle glow, a legend at the bottom. Screen content: <describe the components>.
