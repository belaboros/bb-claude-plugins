# Architecture diagram style: dark blue

A dark indigo-navy style for explaining one step of a user journey through a system. A "Step N" header says what happens. Below it, a framed diagram is read left to right: the customer, the central system with its internal components, the domain services, and the external systems each service uses. Exactly one box glows periwinkle as "happening now".

![sample](sample.png)

- **Source:** [reference/sample.html](reference/sample.html) / [reference/sample.png](reference/sample.png), step 4 of a fictional checkout
- **Extracted:** 2026-11-29
- **Use with:** `/create-architecture-diagram-for-user-journey` (plugin `bb-visual-style`)

## Files

| File | Contents |
|---|---|
| [color-scheme.md](color-scheme.md) | every color with its token, role and state meaning; usage rules |
| [fonts.md](fonts.md) | font stacks and the type scale |
| [design-guide.md](design-guide.md) | layout, components, states, multi-step rules, icons, voice, do / don't |
| [style.css](style.css) | tokens, grid layout and component classes; paste into new diagrams |
| [sample.html](sample.html) / [sample.png](sample.png) | the original re-created with the skill from [this prompt](../../../plugins/bb-visual-style/skills/create-architecture-diagram-for-user-journey/examples/sample-prompt.md) |
| [reference/](reference/) | the original diagram the style was extracted from |

## At a glance

**Colors.** Every structural color is navy at hue ~234°, stepped by lightness: `#0A0C24` canvas, `#0C0E26` boxes, `#0E1030` frame, `#14163A` lanes and core, `#1B2258` the active box. Text is lavender-white (`#F3F4FF` / `#D5D8F0` / `#A9ADD0`). There is one accent, periwinkle `#8EA2FF`, for "now". Violet `#6F6BE8` borders the central system and blue `#2F7FE6` is the human. States: green = done, periwinkle = working, indigo = engaged, dimmed = not needed.

**Fonts.** System sans (`Segoe UI`, Inter, `system-ui`) and a system monospace for code chips. Title 20/600, subtitle 16, names 15–17/600, descriptions 13.5, uppercase column labels 13/700 with wide tracking, tiny uppercase badges 11/700.

**Shape.** Nested rounded boxes: radius 4 (badges) → 6 (chips, tiles) → 10 (cards) → 12 (lanes) → 14 (frame) → 16 (core); pills are fully round. Borders are 1 px indigo, with no shadows except the glow on the active box.

**Connectors.** Straight, thin `#34387A` lines from edge to edge. The one live connector is dashed periwinkle, and connectors into unused lanes are dimmed.

## Reuse

Run `/create-architecture-diagram-for-user-journey` with a prompt written from its [prompt template](../../../plugins/bb-visual-style/skills/create-architecture-diagram-for-user-journey/prompt-template.md), or paste:

> Build a single self-contained HTML architecture diagram in the style in `design-styles/architectural-diagram-styles/dark-blue/`. Start from `sample.html` as the skeleton, paste `style.css` into a `<style>` block, and follow `design-guide.md`. Show step N of the journey: header with "Step N" pill, title and subtitle; frame with columns actor | core system with its components | services in lanes with their external systems; one active box with the periwinkle glow, one dashed live connector, and a legend. Content: <describe the journey step>.
