---
name: create-architecture-diagram-for-user-journey
description: Create architecture diagrams that explain a user journey step by step (who starts it, the central system, the services and external systems involved, and which one acts now), as self-contained HTML files plus PNG screenshots, in a saved style under design-styles/architectural-diagram-styles/. One diagram per step, all with the same layout. Use when the user asks for an architecture diagram, sequence-of-steps diagram or "explain this flow/user journey" picture of a system, or names a style in that folder.
argument-hint: "<style name> <journey description or filled prompt template>"
---

# Create architecture diagrams for a user journey

Turn a description of a user journey and the system behind it into one diagram per step. Each step's diagram shows the same cast in the same places; only the states, the highlighted box and the live connector change.

Input: $ARGUMENTS: a style (a folder name under `design-styles/architectural-diagram-styles/`, or a path to a style folder) and the journey description. The description may be free text or follow [prompt-template.md](prompt-template.md). [examples/sample-prompt.md](examples/sample-prompt.md) is a worked example that re-creates the `dark-blue` style's `sample.html` / `sample.png`.

## Steps

1. **Resolve the style.** Try the path as given, then `design-styles/architectural-diagram-styles/<name>/` under the project root. If neither matches, or no style was given, list the folders there and ask which one to use.

2. **Check the description.** You need:
   - **The system:** the actor, the central (core) system and its components, and the services, each with its external systems.
   - **The steps:** what happens in each one and which part acts.

   If the system or the steps are missing, show the user [prompt-template.md](prompt-template.md) and ask for all the gaps in one message. Fill smaller gaps yourself (initials, chip texts, values, states that follow from the step order, the icon) and list them in the report. If the user names no steps to make, make all of them.

3. **Load the style.** Read `README.md`, `design-guide.md`, `color-scheme.md`, `fonts.md`, `style.css` and `sample.html`, and look at `sample.png`. The design guide's **States**, **Multi-step journeys** and **Do / Don't** sections are binding. If the folder has no `sample.html`, build the page from the guide's layout section and the classes in `style.css`.

4. **Plan the journey** before writing any HTML:
   - **Cast table:** every box in display order, with a stable id: `actor`, `core`, `sub-<slug>`, `svc-<slug>`, `ext-<slug>`. Use the same ids in every step.
   - **State table:** one row per step, one column per service, with done / working / engaged / failed / retrying / not needed. Also record the active box, the live connector, the highlighted core components and every chip text.
   - **Geometry:** do the default tokens fit the longest names? If not, override `--screen-w`, `--col-lanes`, `--svc-w` or `--sub-min-h` once, and use the same values in every step.
   - **Copy:** shorten names and descriptions to the guide's limits rather than letting them wrap or overflow.

5. **Write one HTML file per step.** Put them where the user said, else in `diagrams/<journey-slug>/`, named `step-NN-<step-slug>.html` (a single output path given for a single step is used as is). Never overwrite a file the user didn't name; add `-2`, `-3`… instead.
   - Use the style's `sample.html` as the skeleton: header, frame with three `.col` columns, lanes, legend. Keep its structure and class names.
   - Make the file self-contained. Paste `style.css` verbatim into the `<style>` block and add a `/* diagram-specific */` section after it, for token overrides only.
   - After the `.screen` element, declare the connectors in a `<script>` as `const WIRES = [[fromId, toId, "now"?], …]`: actor → core, core → each service, each service → each of its external pills. Mark exactly one wire `"now"`.
   - Follow it with a `<script>` holding [assets/wires.js](assets/wires.js), pasted verbatim. Nothing in an inline script may contain a literal closing script tag.
   - Use only the style's tokens and classes. Draw icons as inline SVG symbols in the style's icon manner: no emoji, logos, external CSS, fonts or images.

6. **Screenshot and check every step:**

   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/screenshot_mock.py" <file.html>
   ```

   The script writes `<file>.png` next to the HTML at 2× scale, and lists any text that overflows its box. If `uv` is missing, run it with `python3` and Playwright. If there is no browser at all, say so and skip the PNGs.

   Read each PNG and compare it with the style's `sample.png`. Fix and re-run, at most 3 rounds, until none of these remain:
   - overflowing, clipped or awkwardly wrapped text
   - connectors that are missing (usually a wrong id; the browser console shows `wires: missing element`) or that miss their boxes
   - more than one glowing box or dashed connector
   - a canvas size or lane order that differs between steps
   - anything that breaks the guide's Do / Don't

7. **Report:** the HTML and PNG paths in step order, the style used, the details you invented, and any component or token you had to add beyond the style.
