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


def sub(b, s):
    return f'{b}<tspan baseline-shift="sub" font-size="65%">{s}</tspan>'


class Chart:
    """Payoff / profit chart in data coordinates, rendered as inline SVG."""
    COL = {"fix": "#2563eb", "flt": "#ea580c", "gbp": "#7c3aed", "gray": "#475569",
           "red": "#dc2626", "green": "#16a34a", "ink": "#1f2937"}

    def __init__(self, w, h, xr, yr, xlabel="S<tspan baseline-shift='sub' font-size='65%'>T</tspan>",
                 ylabel="", title="", pad=(70, 50, 60, 30)):
        self.w, self.h, self.xr, self.yr = w, h, xr, yr
        self.l, self.t, self.r, self.b = pad
        self.parts = []
        Chart._n = getattr(Chart, "_n", 0) + 1
        self.cid = f"cp{Chart._n}"
        self.ya = 0 if yr[0] <= 0 <= yr[1] else yr[0]   # where the x-axis sits
        x0, y0 = self.X(xr[0]), self.Y(self.ya)
        self.parts.append(f'<line x1="{x0}" y1="{self.t - 10}" x2="{x0}" y2="{h - self.b}" stroke="#334155" stroke-width="3"/>')
        self.parts.append(f'<line x1="{x0}" y1="{y0}" x2="{w - self.r + 10}" y2="{y0}" stroke="#334155" stroke-width="3"/>')
        self.parts.append(text(w - self.r + 22, y0 + 10, xlabel, 30, "#334155", 700, "start"))
        if ylabel:
            self.parts.append(text(x0, self.t - 22, ylabel, 30, "#334155", 800))
        if title:
            self.parts.append(text(w / 2, 30, title, 30, "#1f3a68", 800))

    def X(self, x):
        return round(self.l + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * (self.w - self.l - self.r), 1)

    def Y(self, y):
        return round(self.t + (self.yr[1] - y) / (self.yr[1] - self.yr[0]) * (self.h - self.t - self.b), 1)

    def line(self, pts, color="fix", width=6, dash=False, clip=False, **a):
        p = " ".join(f"{self.X(x)},{self.Y(y)}" for x, y in pts)
        d = ' stroke-dasharray="10 8"' if dash else ""
        if clip:
            d += f' clip-path="url(#{self.cid})"'
        self.parts.append(f'<polyline class="pl" points="{p}" fill="none" stroke="{self.COL[color]}" '
                          f'stroke-width="{width}" stroke-linejoin="round"{d} {attrs(a)}/>')
        return self

    def guide(self, x=None, y=None, **a):
        if x is not None:
            self.parts.append(f'<line x1="{self.X(x)}" y1="{self.Y(self.ya)}" x2="{self.X(x)}" y2="{self.t}" stroke="#94a3b8" stroke-width="2.5" stroke-dasharray="6 6" {attrs(a)}/>')
        if y is not None:
            self.parts.append(f'<line x1="{self.X(self.xr[0])}" y1="{self.Y(y)}" x2="{self.w - self.r}" y2="{self.Y(y)}" stroke="#94a3b8" stroke-width="2.5" stroke-dasharray="6 6" {attrs(a)}/>')
        return self

    def label(self, x, y, s, color="ink", size=28, dx=0, dy=0, anchor="middle", weight=800, **a):
        self.parts.append(text(self.X(x) + dx, self.Y(y) + dy, s, size, self.COL.get(color, color), weight, anchor, **a))
        return self

    def dot(self, x, y, color="red", r=9, **a):
        self.parts.append(f'<circle cx="{self.X(x)}" cy="{self.Y(y)}" r="{r}" fill="{self.COL[color]}" {attrs(a)}/>')
        return self

    def ring(self, x, y, rx=50, ry=34, **a):
        self.parts.append(ring(self.X(x), self.Y(y), rx, ry, **a))
        return self

    def raw(self, s):
        self.parts.append(s)
        return self

    def svg(self):
        cp = (f'<defs><clipPath id="{self.cid}"><rect x="{self.l - 4}" y="{self.t - 10}" '
              f'width="{self.w - self.l - self.r + 14}" height="{self.h - self.t - self.b + 14}"/></clipPath></defs>')
        return svg(self.w, self.h, cp + "".join(self.parts))
