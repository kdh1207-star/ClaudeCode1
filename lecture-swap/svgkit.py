"""Tiny helpers for drawing flow diagrams (boxes + arrows) as inline SVG."""

COLORS = {
    "fix": "#2563eb",   # fixed rate / dollar
    "flt": "#ea580c",   # floating (SOFR)
    "gbp": "#7c3aed",   # pound
    "gray": "#475569",
    "red": "#dc2626",
    "green": "#16a34a",
}


def defs():
    out = []
    for k, c in COLORS.items():
        out.append(
            f'<marker id="ah-{k}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" '
            f'markerHeight="5.5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
        )
    return "<defs>" + "".join(out) + "</defs>"


def svg(w, h, inner, cls="", style=""):
    return (f'<svg class="dia {cls}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="{style}">'
            f"{inner}</svg>")


def attrs(a):
    return " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())


def node(x, y, w, h, label, kind="node", sub="", **a):
    t = f'<g class="{kind}" {attrs(a)}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/>'
    if sub:
        t += f'<text x="{x + w / 2}" y="{y + h / 2 - 6}" class="nl">{label}</text>'
        t += f'<text x="{x + w / 2}" y="{y + h / 2 + 26}" class="ns">{sub}</text>'
    else:
        t += f'<text x="{x + w / 2}" y="{y + h / 2 + 11}" class="nl">{label}</text>'
    return t + "</g>"


def arrow(x1, y1, x2, y2, color="gray", label="", dy=-16, dx=0, size=30, dash=False, **a):
    c = COLORS[color]
    d = ' stroke-dasharray="12 8"' if dash else ""
    t = (f'<g class="arr" {attrs(a)}><line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" '
         f'stroke-width="5"{d} marker-end="url(#ah-{color})"/>')
    if label:
        mx, my = (x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy
        t += f'<text x="{mx}" y="{my}" class="al" fill="{c}" font-size="{size}">{label}</text>'
    return t + "</g>"


def text(x, y, s, size=28, color="#1f2937", weight=600, anchor="middle", **a):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {attrs(a)}>{s}</text>')


def ring(cx, cy, rx, ry, **a):
    """Red hand-drawn-ish highlight ellipse."""
    return (f'<ellipse class="ring" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" {attrs(a)}/>')


def hlbox(x, y, w, h, **a):
    return f'<rect class="hlbox" x="{x}" y="{y}" width="{w}" height="{h}" rx="16" {attrs(a)}/>'


def badge(x, y, s, color="green", w=None, **a):
    c = COLORS[color]
    w = w or (len(s) * 22 + 40)
    return (f'<g {attrs(a)}><rect x="{x - w / 2}" y="{y - 28}" width="{w}" height="50" rx="25" fill="{c}"/>'
            f'<text x="{x}" y="{y + 7}" font-size="28" font-weight="800" fill="#fff" text-anchor="middle">{s}</text></g>')
