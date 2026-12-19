---
name: wardley-map-author
description: >-
  Create (render) a Wardley Map as an SVG, plus OnlineWardleyMaps text, from a
  Core Domain Chart and a Capability Map. The Capability Map supplies the
  capabilities and the value-stream stages the user needs come from. The Core
  Domain Chart supplies each capability's core / supporting / generic class and
  complexity, which give a first guess at its evolution stage
  (Genesis / Custom-Built / Product / Commodity), and its critic-derived arrows,
  which become evolution, inertia and build/buy decisions. Every stage is checked
  against the market, so a "core" capability the market already sells shows up
  as a finding instead of being drawn as Genesis. Use whenever someone wants to
  build, draw, generate, derive or render a Wardley Map, a value-chain-over-
  evolution map or a build-vs-buy landscape from a Core Domain Chart, a
  Capability Map, or core/supporting/generic subdomains, e.g. "turn our core
  domain chart into a Wardley Map", "map these capabilities on evolution",
  "where should we build, buy or rent", even if they don't name the technique.
  Pairs with core-domain-chart-author (upstream) and wardley-map-critic
  (downstream). Grounded in Simon Wardley, Wardley Maps, and Millett & Tune,
  Patterns, Principles, and Practices of DDD.
author: Annegret Junker
---

# Wardley Map Author

This skill **renders a Wardley Map as an SVG** in the style of the bundled
gold-standard (`assets/example-wardley-map.svg`). It is the next step after the
Core Domain Chart in the chain. The **Capability Map** says *what* the business
can do. The **Core Domain Chart** says *which* of those capabilities set the
business apart and where the critic wants them moved. The Wardley Map adds the
two things neither input has: the **user need** everything hangs from, and
**evolution**, which is how far the market has turned each component into a
commodity. That decides what to build, buy, rent or outsource.

The key point: **differentiation is not evolution.** The chart tells you where a
component *probably* sits, and the market tells you where it *does* sit. Where
they disagree you have found something worth reporting, so don't resolve it
quietly.

Don't hand-write the SVG. Use the generator, which takes care of the palette,
stage layout, stickies, markers and legend.

## Workflow

### 1. Gather the inputs

- **Core Domain Chart**: an SVG or picture (ideally from `core-domain-chart-author`)
  or a list. For each capability you need its class, its complexity, and any
  arrow with the reason behind it (from the critique, if you have it).
- **Capability Map**: the capabilities grouped by value-stream stage, with
  their classes.
- **Anchor (users)**: neither input contains this. Take it from a Business
  Model Canvas, personas or the user. If you can't, **ask**, because without an
  anchor you don't have a map.

Get everything you can from what the user has already given you, and ask only
about what you really can't infer. When you do ask, ask once, grouped: the
anchors, plus why any arrows moved if the critique doesn't say.

### 2. Read the references

- `references/chart-and-map-to-wardley.md`: **read this first.** It covers which
  input answers which question, how to derive anchors and needs, the evolution
  table (class × complexity → stage), the market test that can override that
  table, how to read the chart's arrows (a re-classification gets no arrow, a
  demotion because the market caught up gets an evolution arrow, a promotion
  becomes `build`), method, inertia, and the self-check.
- `references/visual-style.md`: the house look and when to deviate from it.

### 3. Derive the map

Write a derivation table **before** the spec. Show it to the user when you
are working interactively. It's the part they will want to argue with:

| Component | Chart class | Prior stage | Market test → `x` | `y` | Method | Move | Inferred? |
|---|---|---|---|---|---|---|---|

Then go through the self-check in §8 of the method reference.

### 4. Write the spec

See `assets/example-spec.json` for the complete Larder example.

```json
{
  "title": "Larder",
  "anchors": [ { "label": "Home cook" } ],
  "needs":   [ { "label": "Search recipes" } ],
  "components": [
    { "label": "Meal Chooser", "x": 0.40, "y": 0.86, "class": "core",
      "method": "build", "evolve_to": 0.58, "label_pos": "left" },
    { "label": "Gen AI", "x": 0.78, "y": 0.30, "class": "none",
      "inferred": true, "method": "rent" }
  ],
  "links": [ ["Home cook", "Search recipes"], ["Search recipes", "Meal Chooser"] ]
}
```

- `x` is evolution (0 = Genesis, 1 = Commodity) and `y` is visibility
  (1 = visible to the user).
- `class` is `core` / `supporting` / `generic` / `none` and sets the circle
  fill, which links the map back to the chart.
- `evolve_to` must be greater than `x`. The generator rejects arrows that point
  left.
- `links` are `[upper, lower]` pairs given by label, from anchor → need →
  component → component.

### 5. Generate

```bash
python scripts/generate_map.py SPEC.json -o wardley-map.svg --owm wardley-map.owm
```

This needs only Python 3. Render the SVG to PNG (for example with
`rsvg-convert`) and check for label collisions and tangled links. Adjust
`label_pos`, `y`, or the order of the needs, then run it again.

### 6. Present

Hand over the `.svg` and `.owm`, along with:

1. **The derivation table** from step 3.
2. **Findings**: where the class and the stage disagree (*core, but the market
   sells it*; *generic, but nobody sells it*), orphans, and which chart arrows
   became evolution, `build`, or nothing, with the reason for each.
3. **Assumptions to confirm**: inferred components, inferred links, and any
   anchors you assumed.

Finish by suggesting `wardley-map-critic` for an independent review.

## House style at a glance

- Stickies `#fff59d` for anchors and needs. Components are circles filled by
  chart class: core `#90baf9`, supporting `#d1f09f`, generic `#fff8aa`, not on
  the chart white.
- Inferred components have a dashed outline. Evolution is a red dashed arrow to
  a ghost circle and only points right. Inertia is a black bar. The method tag
  sits under the label in italics.
- Stage boundaries are at 0.174 / 0.40 / 0.70. Page `#f2f2f2`, plot white.

## Bundled resources

- `scripts/generate_map.py`: spec → SVG, optionally also OnlineWardleyMaps text.
  Validates labels, links, classes and arrow direction.
- `assets/example-spec.json`: the Larder spec, derived from the Chapter 5
  Core Domain Chart and Capability Map.
- `assets/example-wardley-map.svg` / `.owm`: the gold-standard output.
- `references/chart-and-map-to-wardley.md`: the derivation method.
- `references/visual-style.md`: the full visual specification.

## References

Simon Wardley, *Wardley Maps: Topographical Intelligence in Business* (CC BY-SA 4.0).
https://medium.com/wardleymaps

Scott Millett with Nick Tune, *Patterns, Principles, and Practices of
Domain-Driven Design*. Indianapolis: Wrox / Wiley, 2015.

Nick Tune, "Core Domain Patterns."
https://medium.com/nick-tune-tech-strategy-blog/core-domain-patterns-941f89446af5

OnlineWardleyMaps. https://onlinewardleymaps.com
