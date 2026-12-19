# From Core Domain Chart and Capability Map to Wardley Map

How to turn the two inputs into a spec for `scripts/generate_map.py`. Each
input answers some of the questions a Wardley Map asks and leaves others open.
Fill the gaps you can infer, mark what you inferred, and ask about the rest.
Grounded in Simon Wardley, *Wardley Maps*, and Millett & Tune, *Patterns,
Principles, and Practices of DDD*.

| Wardley Map needs | Capability Map gives | Core Domain Chart gives | Gap |
|---|---|---|---|
| Anchor (users) | — | — | **Always a gap.** Ask, or take it from a Business Model Canvas. |
| User needs | Value-stream stages hint at them | — | Derive from the stages, then confirm. |
| Components | The capabilities | The capabilities, renamed and added to by the critique | Enabling components (data, AI, payment, identity, hosting) are in neither input. |
| Value chain (y) | Grouping, not dependencies | — | Infer the "needs" edges. |
| Evolution (x) | — | Differentiation × complexity, a **prior** only | Check every stage against the market. |
| Movement | — | Arrows from the old to the new position | Each arrow has to be read before it can become a Wardley arrow. |

---

## 1. Anchor and needs: no anchor, no map

Neither input names the users. A map without an anchor is just a diagram, and
it is the first thing the `wardley-map-critic` will object to. So:

- Take the anchors from what the user gave you: a Business Model Canvas's
  customer segments, personas, or a list the user names. If there are none,
  **ask**. Never make up a user group without saying so.
- Derive the **needs** from the Capability Map's value-stream stages
  (*Onboarding, Cooking, Cooking Support, Sharing, Rating* become *Become a
  member, Search recipes, Support cooking, Create content, Rate content*) and
  write them in the user's words. A need is what the user wants done, not what
  the system does.
- A capability that serves **no user need** is an orphan (for example *Ads
  management*, which serves the business and not the cook). Don't invent a link
  to hide it. Either add the anchor it really serves (an *Advertiser*) if the
  user agrees, or leave it off the map and list it as an orphan.

## 2. Components

- **One component for each capability on the Core Domain Chart**, using the
  chart's spelling. The chart is the later artifact, so its renames win (e.g.
  *Proposals based on larder* became *AI proposals*). Mention the rename once in
  the rationale.
- A capability that is on the **Capability Map but not on the chart** is drawn
  with `"class": "none"` (white), or folded into the capability that replaced
  it (*Cooking aids* became *Timer*). Say which you did.
- **Enabling components** come from neither input. Add only the ones that the
  strategy depends on, usually the commodity a core capability stands on (*Gen
  AI* under *AI proposals*), shared data (*Recipe database*), payment, identity,
  storage and hosting. Mark each one `"inferred": true`. Around eight is enough;
  the map is meant to support a decision, not to be a full system inventory.

## 3. Value chain: visibility (y)

The Capability Map groups capabilities but doesn't say what depends on what.
Infer the "needs" edges:

- A capability the user **directly experiences** in meeting a need goes high
  (`y` 0.75–0.95) and links from that need.
- A capability **used by other capabilities** goes below them
  (*Cookbook publishing* → *Content Creation*).
- Shared data and platform services go low (`y` 0.25–0.45), and hosting goes at
  the bottom (`y` ≈ 0.05).
- Every link points **down** (`[upper, lower]`). Every component must have a
  path up to an anchor.

Don't spend too long getting the edges perfect (Wardley's own advice). Draw the
edges that a build/buy decision depends on.

## 4. Evolution (x): the chart is a prior, the market decides

Differentiation is **not** evolution. Differentiation asks whether a
capability sets *us* apart. Evolution asks how widespread and well understood
the activity is *across the market*. The two are correlated, since commodities
rarely differentiate, but they are not the same thing. Use the Core Domain
Chart to get a starting position, then test it against the market.

**Prior from the chart** (stage boundaries 0.174 / 0.40 / 0.70):

| Chart class | Model complexity | Prior stage | Prior `x` |
|---|---|---|---|
| Core | high | Genesis to early Custom-Built | 0.08–0.25 |
| Core | low / medium | Custom-Built | 0.25–0.40 |
| Supporting | high | late Custom-Built to early Product | 0.35–0.50 |
| Supporting | low / medium | Product (+rental) | 0.50–0.65 |
| Generic | high | late Product (+rental) | 0.62–0.75 |
| Generic | low | Commodity (+utility) | 0.75–0.95 |

**Market test, which overrides the prior.** For each component, ask: *could
three competitors buy or rent this as a product or service tomorrow?* Also look
at the cheat-sheet characteristics in `wardley-map-critic` →
`references/evolution-and-patterns.md` (market, knowledge, failure, focus of
value). If the market test disagrees with the prior, **the market test sets
`x`**, and you record the disagreement as a finding:

- **Core, but the market sells it** (Product or Commodity): the differentiation
  has to come from somewhere other than the component itself, such as data, the
  way it is combined with other things, or the experience. Otherwise it is a
  vanity build. Example: *Meal Chooser* is core on the chart, but recipe
  recommendation is a product category.
- **Generic, but nobody sells it** (Genesis or Custom-Built): the market isn't
  mature yet. You'll have to build it even though it doesn't differentiate, so
  build it cheaply and plan to switch.
- **Supporting at Genesis**: check whether it is really a hidden core.

## 5. Chart arrows → Wardley movement

A Core Domain Chart arrow means "the critic says it belongs here." A Wardley
evolution arrow means "the market will push it here." Only some chart arrows
are evolution arrows. Read the critique to find out **why** each one moved:

| Why the chart arrow moved | On the Wardley Map |
|---|---|
| **Re-classification**: the earlier reading was wrong ("this was never core") | Place it at the corrected stage. **No arrow.** One line in the rationale. |
| **Demotion because the market caught up** (rentable now or soon; Tune's *Short-term core*, core turning commodity) | Place it at today's stage, with `evolve_to` further right. Usually `buy`/`rent` follows. Often `inertia` too (see §7). |
| **Promotion: invest, partner, or new capability** | **Never an arrow to the left**, because evolution only moves right. Record `method: build`. A new capability (*Community Engagement (new)*) becomes a new component in Genesis or Custom-Built. |
| **Static** (endorsed) | Prior plus market test, no arrow. |

If the critique doesn't say why an arrow moved, ask **one** question that covers
all the unclear arrows, rather than guessing.

You may also add `evolve_to` where there was no chart arrow, if the market test
shows the component is clearly on its way to commodity. Say in the rationale
that this came from you and not from the inputs.

## 6. Method (build / buy / rent / outsource)

| Stage | Default | Note |
|---|---|---|
| Genesis / Custom-Built, core | `build` | Where the money and the best people should go. |
| Custom-Built, generic or supporting | `build` cheaply | Plan to switch once a product appears. |
| Product | `buy` | A supporting capability may build a thin layer on a bought product. |
| Commodity | `rent` | Never build something bespoke here. |
| A whole capability a partner runs end to end | `outsource` | Never outsource across the whole evolution axis in one contract (the outsourcing trap). |

Leave `method` out if the inputs don't support a decision, rather than making
one up.

## 7. Inertia

Set `inertia: true` where something will resist the movement: a former core
that the team still believes in (it was demoted on the chart), a large
custom build on a component that is evolving, or an existing business model.
Inertia only makes sense on a component that has `evolve_to`, or that should
move and isn't.

## 8. Self-check before rendering

- [ ] Every anchor came from the user or a provided artifact, or is marked as assumed.
- [ ] Every component has a path up to an anchor. Orphans are listed, not hidden.
- [ ] Every Core Domain Chart capability appears, or there is a reason it doesn't.
- [ ] Every `x` passed the market test. Disagreements between class and stage are listed.
- [ ] No arrow points left. Every `evolve_to` has a reason.
- [ ] Inferred components have `"inferred": true`.
- [ ] Labels don't collide (`label_pos`). The generator doesn't resolve overlaps.
