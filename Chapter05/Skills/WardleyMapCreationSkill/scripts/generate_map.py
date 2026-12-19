#!/usr/bin/env python3
"""
generate_map.py — render a Wardley Map as SVG (and OnlineWardleyMaps text)
from a JSON spec.

The visual style matches the bundled gold-standard
(assets/example-wardley-map.svg): anchors and user needs as yellow stickies
above the map, components as circles on visibility x evolution, each circle
filled with its Core Domain Chart classification (core / supporting /
generic), inferred components dashed, expected evolution as a red dashed
arrow to a ghost circle, inertia as a black bar.

Usage:
    python generate_map.py SPEC.json -o OUTPUT.svg [--owm OUTPUT.owm]

Spec format (evolution x and visibility y are 0..1; x 0 = Genesis,
x 1 = Commodity; y 0 = invisible, y 1 = visible):

{
  "title": "Larder",
  "anchors": [ { "label": "Home cook" } ],
  "needs":   [ { "label": "Support cooking" } ],
  "components": [
    { "label": "Meal Chooser", "x": 0.42, "y": 0.80, "class": "core",
      "method": "build", "evolve_to": 0.60, "inertia": false,
      "inferred": false, "label_pos": "right" }
  ],
  "links": [ ["Home cook", "Support cooking"],
             ["Support cooking", "Meal Chooser"] ]
}

Per component:
  x, y        -> evolution and visibility of the component.
  class       -> "core" | "supporting" | "generic" | "none"  (circle fill).
  method      -> optional "build" | "buy" | "rent" | "outsource" (tag).
  evolve_to   -> optional evolution the market pushes it to (must be > x).
  inertia     -> optional true: a bar on the evolution path.
  inferred    -> optional true: not in either input; dashed circle.
  label_pos   -> "right" | "left" | "above" | "below" (default "right").

Anchors and needs are laid out evenly in the order given; their horizontal
placement is layout only. Links are [upper, lower] pairs by label.
"""
import argparse
import html
import json
import math

# ---- House palette (shared with the Core Domain Chart author) ---------------
C_PAGE      = "#f2f2f2"
C_PLOT      = "#ffffff"
C_STICKY    = "#fff59d"   # anchors and needs (sticky notes)
C_CORE      = "#90baf9"   # blue
C_SUPPORT   = "#d1f09f"   # green
C_GENERIC   = "#fff8aa"   # yellow
C_NONE      = "#ffffff"   # not on the Core Domain Chart
C_INK       = "#1a1a1a"   # axes, text, circle strokes
C_LINK      = "#6b6b6b"   # value-chain links
C_EVOLVE    = "#d62728"   # expected evolution
C_TAG       = "#555555"   # method tag
FONT        = "'Noto Sans','Open Sans','Helvetica Neue',Arial,sans-serif"

CLASS_FILL = {"core": C_CORE, "supporting": C_SUPPORT,
              "generic": C_GENERIC, "none": C_NONE}
METHODS = {"build", "buy", "rent", "outsource"}

# ---- Canvas geometry --------------------------------------------------------
W, H        = 1700, 1320
M_LEFT      = 140     # y-axis title + Visible / Invisible
M_RIGHT     = 330     # legend lives here
PLOT_L      = M_LEFT
PLOT_R      = W - M_RIGHT
PLOT_W      = PLOT_R - PLOT_L
ANCHOR_T    = 30      # anchor sticky row
NEED_T      = 160     # need sticky row
STICKY_W    = 128
STICKY_H    = 92
PLOT_T      = 300
PLOT_B      = H - 130
PLOT_H      = PLOT_B - PLOT_T

# Stage boundaries (OnlineWardleyMaps defaults)
STAGES      = [("Genesis", 0.0), ("Custom-Built", 0.174),
               ("Product (+rental)", 0.40), ("Commodity (+utility)", 0.70)]

R           = 13      # component radius
SW          = 3       # component stroke width
FS          = 19      # component label font size
FS_STICKY   = 17


def px(nx, ny):
    """Map normalized evolution/visibility (origin bottom-left) to pixels."""
    return PLOT_L + nx * PLOT_W, PLOT_B - ny * PLOT_H


def esc(s):
    return html.escape(str(s), quote=True)


def wrap(text, width=13):
    lines, cur = [], ""
    for word in str(text).split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


def spread(n):
    """Centres for n stickies spread evenly across the plot width."""
    if n == 0:
        return []
    step = PLOT_W / n
    return [PLOT_L + step * (i + 0.5) for i in range(n)]


def validate(spec):
    labels = [a["label"] for a in spec.get("anchors", [])]
    labels += [n["label"] for n in spec.get("needs", [])]
    labels += [c["label"] for c in spec.get("components", [])]
    dupes = {l for l in labels if labels.count(l) > 1}
    if dupes:
        raise SystemExit(f"Duplicate labels: {sorted(dupes)}")
    for c in spec.get("components", []):
        cls = c.get("class", "none")
        if cls not in CLASS_FILL:
            raise SystemExit(f"{c['label']}: unknown class '{cls}'")
        if c.get("method") and c["method"] not in METHODS:
            raise SystemExit(f"{c['label']}: unknown method '{c['method']}'")
        if "evolve_to" in c and c["evolve_to"] <= c["x"]:
            raise SystemExit(f"{c['label']}: evolve_to must be right of x "
                             "(evolution only moves towards commodity)")
    for upper, lower in spec.get("links", []):
        for end in (upper, lower):
            if end not in labels:
                raise SystemExit(f"Link endpoint not found: '{end}'")


def build(spec):
    validate(spec)
    anchors = spec.get("anchors", [])
    needs = spec.get("needs", [])
    comps = spec.get("components", [])

    # node -> geometry used for links: ("sticky", cx, top, bottom) | ("comp", cx, cy)
    nodes = {}
    for a, cx in zip(anchors, spread(len(anchors))):
        nodes[a["label"]] = ("sticky", cx, ANCHOR_T, ANCHOR_T + STICKY_H)
    for n, cx in zip(needs, spread(len(needs))):
        nodes[n["label"]] = ("sticky", cx, NEED_T, NEED_T + STICKY_H)
    for c in comps:
        cx, cy = px(c["x"], c["y"])
        nodes[c["label"]] = ("comp", cx, cy)

    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="{FONT}">'
    )
    out.append(f'<title>{esc(spec.get("title", "Wardley Map"))}</title>')
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{C_PAGE}"/>')
    out.append(
        '<defs>'
        f'<marker id="axis" markerWidth="14" markerHeight="14" refX="9" refY="5" '
        f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{C_INK}"/></marker>'
        f'<marker id="evolve" markerWidth="12" markerHeight="12" refX="8" refY="4.5" '
        f'orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="{C_EVOLVE}"/></marker>'
        '</defs>'
    )

    # ---- plot area + stage boundaries ----
    out.append(f'<rect x="{PLOT_L}" y="{PLOT_T}" width="{PLOT_W}" height="{PLOT_H}" fill="{C_PLOT}"/>')
    for name, sx in STAGES:
        x = PLOT_L + sx * PLOT_W
        if sx > 0:
            out.append(
                f'<line x1="{x:.1f}" y1="{PLOT_B}" x2="{x:.1f}" y2="{PLOT_T}" '
                f'stroke="{C_INK}" stroke-width="1.5" stroke-dasharray="8 6"/>'
            )
        out.append(
            f'<text x="{x+8:.1f}" y="{PLOT_B+36}" font-size="22" fill="{C_INK}">{esc(name)}</text>'
        )

    # ---- axes ----
    out.append(
        f'<line x1="{PLOT_L}" y1="{PLOT_B}" x2="{PLOT_R+24}" y2="{PLOT_B}" '
        f'stroke="{C_INK}" stroke-width="3" marker-end="url(#axis)"/>'
    )
    out.append(
        f'<line x1="{PLOT_L}" y1="{PLOT_B}" x2="{PLOT_L}" y2="{PLOT_T-14}" '
        f'stroke="{C_INK}" stroke-width="3" marker-end="url(#axis)"/>'
    )
    out.append(
        f'<text x="{PLOT_R}" y="{PLOT_B+86}" text-anchor="end" font-size="30" '
        f'font-weight="700" fill="{C_INK}">Evolution</text>'
    )
    yt_x, yt_y = PLOT_L - 80, (PLOT_T + PLOT_B) / 2
    out.append(
        f'<text x="{yt_x}" y="{yt_y:.1f}" text-anchor="middle" font-size="30" font-weight="700" '
        f'fill="{C_INK}" transform="rotate(-90 {yt_x} {yt_y:.1f})">Value Chain</text>'
    )
    for text, ty in (("Visible", PLOT_T + 60), ("Invisible", PLOT_B - 60)):
        out.append(
            f'<text x="{PLOT_L-28}" y="{ty}" text-anchor="middle" font-size="20" '
            f'fill="{C_INK}" transform="rotate(-90 {PLOT_L-28} {ty})">{text}</text>'
        )

    # ---- links (drawn first) ----
    links = []
    for upper, lower in spec.get("links", []):
        u, l = nodes[upper], nodes[lower]
        if u[0] == "sticky":
            x1, y1 = u[1], u[3]
        else:
            x1, y1 = u[1], u[2]
        if l[0] == "sticky":
            x2, y2 = l[1], l[2]
        else:
            x2, y2 = l[1], l[2]
        # stop at circle edges, not centres
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy) or 1.0
        ux, uy = dx / d, dy / d
        if u[0] == "comp":
            x1, y1 = x1 + ux * R, y1 + uy * R
        if l[0] == "comp":
            x2, y2 = x2 - ux * R, y2 - uy * R
        links.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{C_LINK}" stroke-width="1.4"/>'
        )
    out += links

    # ---- stickies ----
    def sticky(cx, top, text):
        x = cx - STICKY_W / 2
        parts = [
            f'<rect x="{x+3:.1f}" y="{top+4}" width="{STICKY_W}" height="{STICKY_H}" fill="#000" opacity="0.08"/>',
            f'<rect x="{x:.1f}" y="{top}" width="{STICKY_W}" height="{STICKY_H}" fill="{C_STICKY}"/>',
        ]
        lines = wrap(text)
        lh = FS_STICKY * 1.25
        y0 = top + STICKY_H / 2 - lh * (len(lines) - 1) / 2 + FS_STICKY * 0.35
        for i, line in enumerate(lines):
            parts.append(
                f'<text x="{cx:.1f}" y="{y0 + i*lh:.1f}" text-anchor="middle" '
                f'font-size="{FS_STICKY}" fill="{C_INK}">{esc(line)}</text>'
            )
        return "".join(parts)

    for label, (_, cx, top, _b) in [(k, v) for k, v in nodes.items() if v[0] == "sticky"]:
        out.append(sticky(cx, top, label))

    # ---- components ----
    def circle(cx, cy, fill, dashed=False, stroke=C_INK):
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        return (
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{SW}"{dash}/>'
        )

    def label(cx, cy, text, tag, pos):
        pos = pos or "right"
        if pos == "right":
            x, y, anchor = cx + R + 8, cy + FS * 0.35, "start"
        elif pos == "left":
            x, y, anchor = cx - R - 8, cy + FS * 0.35, "end"
        elif pos == "above":
            x, y, anchor = cx, cy - R - 10 - (18 if tag else 0), "middle"
        else:
            x, y, anchor = cx, cy + R + 22, "middle"
        s = (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
             f'font-size="{FS}" fill="{C_INK}">{esc(text)}</text>')
        if tag:
            s += (f'<text x="{x:.1f}" y="{y+19:.1f}" text-anchor="{anchor}" '
                  f'font-size="15" font-style="italic" fill="{C_TAG}">{esc(tag)}</text>')
        return s

    evolves, bars, circles, labels = [], [], [], []
    for c in comps:
        cx, cy = px(c["x"], c["y"])
        if "evolve_to" in c:
            gx, _ = px(c["evolve_to"], c["y"])
            evolves.append(
                f'<line x1="{cx+R:.1f}" y1="{cy:.1f}" x2="{gx-R-6:.1f}" y2="{cy:.1f}" '
                f'stroke="{C_EVOLVE}" stroke-width="2" stroke-dasharray="7 5" '
                f'marker-end="url(#evolve)"/>'
            )
            circles.append(circle(gx, cy, "none", dashed=True, stroke=C_EVOLVE))
        if c.get("inertia"):
            bx = cx + R + 14
            bars.append(
                f'<rect x="{bx:.1f}" y="{cy-R*1.4:.1f}" width="7" height="{R*2.8:.1f}" fill="{C_INK}"/>'
            )
        circles.append(circle(cx, cy, CLASS_FILL[c.get("class", "none")], c.get("inferred", False)))
        labels.append(label(cx, cy, c["label"], c.get("method"), c.get("label_pos")))
    out += evolves + bars + circles + labels

    # ---- legend ----
    lx, ly = PLOT_R + 60, PLOT_T + 10
    out.append(f'<text x="{lx-R}" y="{ly}" font-size="21" font-weight="700" fill="{C_INK}">Core Domain Chart</text>')
    rows = [("Core", C_CORE), ("Supporting", C_SUPPORT), ("Generic", C_GENERIC),
            ("Not on the chart", C_NONE)]
    y = ly + 40
    for text, fill in rows:
        out.append(circle(lx, y, fill))
        out.append(f'<text x="{lx+R+14}" y="{y+7}" font-size="19" fill="{C_INK}">{text}</text>')
        y += 40
    y += 24
    out.append(f'<text x="{lx-R}" y="{y}" font-size="21" font-weight="700" fill="{C_INK}">Map</text>')
    y += 40
    out.append(circle(lx, y, C_NONE, dashed=True))
    out.append(f'<text x="{lx+R+14}" y="{y+7}" font-size="19" fill="{C_INK}">Inferred component</text>')
    y += 44
    out.append(
        f'<line x1="{lx-R}" y1="{y}" x2="{lx+34}" y2="{y}" stroke="{C_EVOLVE}" '
        f'stroke-width="2" stroke-dasharray="7 5" marker-end="url(#evolve)"/>'
    )
    out.append(f'<text x="{lx+48}" y="{y+7}" font-size="19" fill="{C_INK}">Expected evolution</text>')
    y += 44
    out.append(f'<rect x="{lx-3}" y="{y-R*1.4:.1f}" width="7" height="{R*2.8:.1f}" fill="{C_INK}"/>')
    out.append(f'<text x="{lx+R+14}" y="{y+7}" font-size="19" fill="{C_INK}">Inertia</text>')
    y += 44
    out.append(f'<text x="{lx-R}" y="{y+6}" font-size="16" font-style="italic" fill="{C_TAG}">build</text>')
    out.append(f'<text x="{lx+48}" y="{y+7}" font-size="19" fill="{C_INK}">Method: build /</text>')
    out.append(f'<text x="{lx+48}" y="{y+31}" font-size="19" fill="{C_INK}">buy / rent / outsource</text>')

    out.append('</svg>')
    return "\n".join(out)


def owm_name(label):
    """OnlineWardleyMaps reserves [ ] ( ) and -> in names."""
    s = str(label)
    for ch in "[]()":
        s = s.replace(ch, "")
    return " ".join(s.replace("->", "to").split())


def build_owm(spec):
    """OnlineWardleyMaps text: coordinates are [visibility, maturity]."""
    lines = [f'title {spec.get("title", "Wardley Map")}',
             "evolution Genesis->Custom-Built->Product (+rental)->Commodity (+utility)",
             ""]
    anchors = spec.get("anchors", [])
    needs = spec.get("needs", [])
    for a, cx in zip(anchors, spread(len(anchors))):
        lines.append(f'anchor {owm_name(a["label"])} [0.97, {(cx-PLOT_L)/PLOT_W:.2f}]')
    for n, cx in zip(needs, spread(len(needs))):
        lines.append(f'component {owm_name(n["label"])} [0.90, {(cx-PLOT_L)/PLOT_W:.2f}]')
    lines.append("")
    for c in spec.get("components", []):
        line = f'component {owm_name(c["label"])} [{0.85*c["y"]:.2f}, {c["x"]:.2f}]'
        if c.get("inertia"):
            line += " inertia"
        method = c.get("method")
        if method:
            line += " (outsource)" if method == "outsource" else (
                " (build)" if method == "build" else " (buy)")
        lines.append(line)
    lines.append("")
    for c in spec.get("components", []):
        if "evolve_to" in c:
            lines.append(f'evolve {owm_name(c["label"])} {c["evolve_to"]:.2f}')
    lines.append("")
    for upper, lower in spec.get("links", []):
        lines.append(f"{owm_name(upper)}->{owm_name(lower)}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("-o", "--output", default="wardley-map.svg")
    ap.add_argument("--owm", help="also write OnlineWardleyMaps text to this file")
    args = ap.parse_args()
    with open(args.spec) as f:
        spec = json.load(f)
    svg = build(spec)
    with open(args.output, "w") as f:
        f.write(svg)
    print(f"Wrote {args.output} ({len(svg)} bytes)")
    if args.owm:
        with open(args.owm, "w") as f:
            f.write(build_owm(spec))
        print(f"Wrote {args.owm}")


if __name__ == "__main__":
    main()
