# Architecture diagram prompt template

Fill in the `<…>` parts and pass the result to `/create-architecture-diagram-for-user-journey`. Delete lines you don't need.

The prompt has two halves. **The system** describes the cast: who and what appears in every diagram of the journey, in a fixed order. **The steps** describe each moment: what happens, and the state of each part. One diagram is made per step, all with the same layout, so a reader can flip through them and see only the states move.

```text
Style:   <folder under design-styles/architectural-diagram-styles/, e.g. dark-blue>
Output:  <folder for the files>            (default: diagrams/<journey-slug>/)
Make:    <all steps | step 4 | steps 2-4>  (default: all steps)

Journey: <name of the user journey, e.g. "Checkout of order #A-20931">
Context: <one or two sentences: product, what the journey achieves; fictional names>

# The system (same in every step, listed in display order)
Columns: <labels, left to right>          (default: Customer | <Core name> | Domain Services | External Systems)
Actor:   <name> (<2 initials>), via <channel>
Core:    <name of the central system>, icon <orchestrator | gateway | queue | database | other: …>
  - <Component> — <what it does, 2-3 fragments joined by " · ">
  - <…>                                    (2-6 components; laid out 2 per row)
Services:
  - <Service> (<2 initials>) — external: <System A>, <System B>
  - <Service> (<2 initials>) — external: <System C>
  - <…>                                    (up to ~7; one lane each)
Legend:  <auto | entries>

# The steps
Step <n>: <title: present-tense sentence of what happens now>
  Subtitle: <what already happened; what happens now and why; concrete values>
  Now:      <the one element that acts in this step: the actor, a core component or a service>
  Live:     <the connector that carries the call, e.g. Core → Payment Service>
  Actor:    chip "<▶ the action that started it>"
  Core:     highlight <components that take part>; chips <Component: "<state text>">
  Services: <Service>=<done | working | engaged | failed | retrying | not needed>, …
            chip on the working service: "<▶ call.name>"
Step <n+1>: …
```

## Field reference

| Field | Becomes |
|---|---|
| Header (Step, title, Subtitle) | the header band: "Step N" pill, title, subtitle |
| Columns | the uppercase column labels in the frame |
| Actor | the person card on the left: avatar with initials, name, "via …", action chip |
| Core | the central container: violet icon box, name, a 2-column grid of component cards |
| Services | one lane per service: card with initials tile, name, state badge; external systems as pills to its right |
| Now | the single element with the periwinkle border and glow |
| Live | the single dashed periwinkle connector |
| Core: highlight / chips | components with an accent border and green title; a mono chip at the card's bottom |
| Services states | `done` green · `working` periwinkle (use for Now) · `engaged` indigo (involved, not finished) · `failed` red · `retrying` amber · `not needed` dimmed row |
| Legend | the legend row; `auto` lists the box styles used plus the dashed line |

## Tips

- Write the system once and keep its order: lanes never move between steps.
- A service that is not part of this journey at all stays `not needed` in every step; it shows the reader the system is bigger than this flow.
- Put values in subtitles and chips (`€149.90`, `risk score 0.12 ✓`, `step 4/7 → Payment`); they make the step concrete.
- Keep names short: service names ≤ 16 characters, external systems ≤ 18, component descriptions ≤ 6 words.
