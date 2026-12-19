# Visual Style

The house look of a Wardley Map in this book. It follows the Larder map
drawn in Chapter 5 (stickies for users and needs, circles for components) and
shares its palette with the Core Domain Chart author, so a reader can see a
capability's chart classification on the map at a glance. The generator encodes
all of this. Change the constants at the top of `scripts/generate_map.py`, not the
SVG.

## Canvas

- 1700 × 1320, page `#f2f2f2`, plot area white `#ffffff`.
- Font: `'Noto Sans','Open Sans','Helvetica Neue',Arial,sans-serif`, ink `#1a1a1a`.
- The legend sits in the right margin (330 px). Don't add a second legend.

## Layers, top to bottom

1. **Anchors**: yellow stickies `#fff59d` with a soft drop shadow, top row.
2. **Needs**: the same stickies, second row. Both rows are spread evenly in the
   order they appear in the spec, so their horizontal position is layout only.
   Order the needs so the links to the components below cross as little as
   possible.
3. **Plot**: components on evolution (x) × visibility (y).

## Axes

- X: **Evolution** (bold, bottom right), with stage labels *Genesis*,
  *Custom-Built*, *Product (+rental)*, *Commodity (+utility)* at 0 / 0.174 /
  0.40 / 0.70, and dashed stage boundaries.
- Y: **Value Chain** (bold, rotated), *Visible* at the top and *Invisible* at the
  bottom.

## Components

- Circle, r 13, black stroke 3, **fill = Core Domain Chart class**: core
  `#90baf9`, supporting `#d1f09f`, generic `#fff8aa`, not on the chart `#ffffff`.
- **Inferred** components (in neither input) have a dashed stroke.
- Label 19 px, placed by `label_pos`. The **method** tag (*build / buy / rent /
  outsource*) goes underneath in 15 px italic `#555`.

## Movement

- **Expected evolution**: a red `#d62728` dashed arrow running horizontally
  to a red dashed ghost circle at `evolve_to`. It only ever points right.
- **Inertia**: a solid black bar just right of the component, across the
  path the component would evolve along.

## Links

- Thin grey `#6b6b6b` lines, 1.4 px, from the upper node to the lower one,
  stopping at the circle's edge. Drawn first, so circles and labels sit on top.

## When to deviate

- **Dense maps** (over ~25 components): don't shrink the font. Split the map
  by need, or drop enabling components that don't affect a decision.
- **No Core Domain Chart classes** (Capability Map only): set every `class` to
  `"none"`. The legend still works.
- **OnlineWardleyMaps export** (`--owm`): it has no class colours, method tags
  turn into decorators (`rent` → `(buy)`), and visibility is scaled so the
  stickies fit above the components (anchors 0.97, needs 0.90, components
  `0.85 × y`).
