# Mock UI prompt template

Fill in the `<…>` parts and pass the result to `/create-mock-ui`, or paste it into any chat. Delete lines you don't need; only **Style** and **Components** are required.

```text
Style: <style folder name under design-styles/mock-UI-styles/, e.g. dark-blue-webapp-UI>
Output: <path/to/file.html>            (default: mocks/<screen-slug>.html)
Canvas: <width × height CSS px>        (default: the style's sample size)

Screen: <one sentence: what this screen is and the moment it shows>
Header: <step label, e.g. "Step 2">, title "<present-tense sentence>",
        subtitle "<what already happened, what happens now, concrete values>"

Layout: <columns / regions from left to right or top to bottom,
         e.g. "sidebar | main content (stats row, then table) | right panel">

Components:
- <region or column>: <component> "<label>" — <state: done / active / engaged / off>
  <details: description, code chip text, badge, icon, values>
- <…>

Highlight: <the one element that is "happening now">
Connections: <A → B, B → C; which one is the live (dashed) one>   (diagrams only)
Dimmed: <elements not involved in this moment>
Legend: <entries, or "auto">

Content: <names, products, IDs and numbers to use; fictional, no real brands>
Notes: <anything else: density, things to avoid>
```

## How each field maps to the style

| Field | Becomes |
|---|---|
| Header | header band with step pill, title, subtitle |
| Layout | frame + column labels (diagram) or sidebar / grid regions (app screen) |
| Components | cards, lanes, pills, chips, badges, tables, stats from the style's `style.css` |
| Highlight | the single active element (glow, accent border, accent badge) |
| Connections | straight connector lines; the live one dashed in the accent color |
| Dimmed | the style's inactive treatment (e.g. 35 % opacity, "Not needed") |
| Legend | the legend row at the bottom of the frame |
