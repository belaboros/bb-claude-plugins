---
name: extract-color-scheme
description: Extract a reusable color scheme and visual mood from one or more pictures, so new images can be generated in a similar style. Use when the user shares photos, illustrations or artwork and asks for their palette, color scheme, color mood or "style" for image generation.
argument-hint: "<image paths or folder> [scheme name]"
---

# Extract color scheme

Turn reference pictures into a color scheme that can be reused when generating new images.

Input: $ARGUMENTS (image files, a folder of images, or images attached to the chat; optionally a name for the scheme).

## Steps

1. **Collect the images.** Expand folders to `*.png *.jpg *.jpeg *.webp`. If no image is given, ask for them.

2. **Measure** the colors instead of guessing hex values:

   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/palette.py" <images...> --colors 12
   ```

   No `uv`? Use `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/palette.py"` (needs Pillow). If neither works, estimate from the images and mark the values as estimates.

3. **Look at the images yourself** (Read each one) to judge what numbers can't: which colors are subject vs. background, the lighting, contrast, texture and finish.

4. **Write the scheme** to `design-styles/picture-styles/<name>/color-scheme.md`, where `<name>` is the given scheme name or a short kebab-case description of the look (e.g. `misty-teal-dusk`). Never overwrite an existing folder; append `-2`, `-3`, … instead:

   - **Palette table**: hex, role (dominant / secondary / accent / shadow / highlight / neutral), approximate share, short name ("dusty teal").
   - **Character**: temperature (warm/cool), saturation level, value range and contrast, harmony type (analogous, complementary, triadic, monochrome…).
   - **Light and finish**: light direction and quality, time of day, grain/texture, medium (photo, watercolor, flat vector, 3D render…).
   - **Usage rules**: proportions (e.g. 60/30/10), which colors never touch, where accents appear.
   - **Generation prompt**: a ready-to-paste paragraph for an image model describing the palette and mood in words, with hex codes listed, plus a short negative prompt (colors and looks to avoid).
   - **Sources**: the image paths used.

5. **Report** the file path and show the palette table and the generation prompt in the reply.
