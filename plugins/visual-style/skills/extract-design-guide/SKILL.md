---
name: extract-design-guide
description: Extract a design guide (colors, typography, spacing, components, layout) from application screenshots or UI mockups, so new mock screens can be generated or built in the same style. Use when the user shares app or web UI screenshots and asks for a design guide, style guide, design tokens or "make new screens look like this".
argument-hint: "<screenshot paths or folder> [guide name]"
---

# Extract design guide

Turn UI screenshots into a design guide precise enough to produce new screens that look like they belong to the same product.

Input: $ARGUMENTS (screenshot files, a folder, or images attached to the chat; optionally a name for the guide).

## Steps

1. **Collect the screenshots.** Expand folders to `*.png *.jpg *.jpeg *.webp`. If none are given, ask for them. Note each one's pixel size: measurements are relative to it, and a 2x (retina) capture means halving pixel values to get CSS px.

2. **Measure the colors:**

   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/palette.py" <screenshots...> --colors 16
   ```

   No `uv`? Use `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/palette.py"` (needs Pillow). Small accents (links, badges, focus rings) cover few pixels and may be missing; pick them up by looking at the images.

3. **Study each screenshot** (Read it) and capture:
   - **Color roles**: background, surface/card, border/divider, text primary/secondary/disabled, primary action, hover/active if visible, success/warning/error/info. Map each to a measured hex.
   - **Typography**: font family (or nearest common match: Inter, Roboto, SF Pro…), the type scale (sizes for display, headings, body, caption), weights, line height, letter case.
   - **Spacing and shape**: base grid unit (4 or 8 px), common paddings and gaps, corner radii, border widths, shadow/elevation levels.
   - **Layout**: page structure (sidebar, top bar, content width, columns), alignment, density.
   - **Components**: buttons (variants, sizes), inputs, cards, tables, lists, tabs, nav, badges, modals: one line each on what they look like.
   - **Iconography and imagery**: icon style (outline/filled, stroke width, likely set), illustration or photo style.
   - **Voice**: tone of labels and copy (terse, friendly, formal), capitalization.

4. **Write the guide** to `design-styles/mock-UI-styles/<name>/design-guide.md`, where `<name>` is the given guide name or a short kebab-case description of the look. Never overwrite an existing folder; append `-2`, `-3`, … instead. Use sections matching step 3, then:
   - **Design tokens** as a CSS custom-properties block (`--color-*`, `--font-*`, `--space-*`, `--radius-*`, `--shadow-*`).
   - **Mock-generation prompt**: a ready-to-paste paragraph describing the visual style for an image model or for an HTML mock, with key hex values and fonts.
   - **Do / Don't**: 4-6 rules each that keep new screens on-style.
   - **Confidence**: which values were measured vs. estimated, and the screenshots used.

5. **Report** the file path and a short summary (palette, fonts, grid, radius). Offer to build a sample HTML screen (`sample.html` with a `style.css` in the same folder) with the tokens to check the guide against the originals.
