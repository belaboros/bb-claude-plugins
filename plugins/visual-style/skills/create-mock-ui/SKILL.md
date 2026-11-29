---
name: create-mock-ui
description: Create a mock UI screen as a self-contained HTML file plus a PNG screenshot, in one of the saved styles under design-styles/mock-UI-styles/, from a plain-language description of the screen's components. Use when the user asks for a mock UI, mockup, mock screen, wireframe-in-style or "a screen like <style>" and names or implies a saved mock-UI style.
argument-hint: "<style name or folder> <screen description>"
---

# Create mock UI

Build a new mock screen that looks like it belongs to a saved style, from the user's description of what is on the screen.

Input: $ARGUMENTS: a style (folder name under `design-styles/mock-UI-styles/`, or a path to a style folder) and a description of the screen. The description may be free text or follow [prompt-template.md](prompt-template.md). A worked example: [examples/sample-prompt.md](examples/sample-prompt.md) → [examples/sample-output.html](examples/sample-output.html) and [examples/sample-output.png](examples/sample-output.png).

## Steps

1. **Resolve the style.** Look for the folder, in order: the path as given; `design-styles/mock-UI-styles/<name>/` under the current project root. If none matches or no style was given, list the folders in `design-styles/mock-UI-styles/` and ask which one to use.

2. **Check the description.** You need at least: what the screen shows, its main regions, and the components in each. If that is missing, show the user the template in [prompt-template.md](prompt-template.md) and ask for the gaps; ask everything in one message. Fill smaller gaps yourself (fictional names, values, IDs) and say so in the report.

3. **Load the style.** Read every file the folder has: `README.md`, `design-guide.md`, `color-scheme.md`, `fonts.md`, `style.css`, and look at the sample screenshot (`sample.png` or similar) and `sample.html`. The design guide's **Do / Don't** and component list are binding. If the folder has no `style.css` (e.g. made by `/extract-design-guide`), build the stylesheet from the design guide's tokens block.

4. **Plan the screen** before writing:
   - Canvas size: what the description says, else the style's sample size.
   - Regions and how they are positioned. Prefer CSS grid/flex; use absolute positioning only for diagram boxes that connector lines must hit exactly.
   - Map each requested component to the style's existing classes. Make a new component only when none fits, and build it from the style's tokens and shape rules.
   - The style's emphasis rules (e.g. exactly one highlighted "now" element), inactive treatment and legend.
   - Copy that fits: shorten labels rather than let boxes wrap or overflow.

5. **Write the HTML** to the path the user gave, else `mocks/<screen-slug>.html` in the current project (never overwrite an existing file; add `-2`, `-3`…):
   - One self-contained file: paste the style's `style.css` verbatim into a `<style>` block, then a `/* screen-specific */` section for layout and any new components. No external CSS, JS, images or fonts.
   - Use the style's tokens (`var(--…)`) for every color; no new hex values unless the guide allows it.
   - Icons as inline SVG in the style's icon manner; no emoji, no real logos or brands.
   - All content inside the `.screen` canvas (or the style's equivalent root element).

6. **Screenshot and check:**

   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/screenshot_mock.py" <file.html>
   ```

   It writes `<file>.png` next to the HTML (2× scale; `--scale`, `--out`, `--selector` to change) and lists text that overflows its box. Read the PNG and compare it with the style's sample screenshot. Fix and re-run until none of these remain (at most 3 rounds):
   - text that wraps awkwardly, is clipped, or overflows; elements outside the canvas
   - large empty areas or crowded regions; misaligned edges
   - connectors that miss their boxes
   - anything that breaks the style's Do / Don't

   No `uv`? Use `python3` with Playwright installed. No browser at all? Say so and skip the PNG.

7. **Report** the HTML and PNG paths, the style used, which details you invented, and any component you had to add beyond the style's class list.
