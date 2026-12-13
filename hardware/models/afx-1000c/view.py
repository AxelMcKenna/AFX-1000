"""Top view of both populated-board envelopes with selected placement detail."""

import json

from design import HERE, HW, OUT

from hardware.electronics.common.sexpr import first, read_sexpr


def render():
    s = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="788" viewBox="0 0 1200 788">
    <rect width="1200" height="788" rx="15" fill="#0b1c29"/>
    <g font-family="DejaVu Sans, sans-serif" fill="#ecf8fb">
    <text x="55" y="61" font-size="34" font-weight="bold">AFX-1000C</text>
    <text x="1140" y="56" text-anchor="end" fill="#ffbf71" font-size="18">C01   /   ENGINEERING STUDY   /   DO NOT BUILD</text>
    <path d="M55 89H1140" stroke="#386271"/>
    <text x="55" y="127" font-size="21">S06   ·   Signal and controls</text>
    <text x="1140" y="127" text-anchor="end" font-size="18" fill="#98c7d0">268 × 63 mm   /   retained</text>
    <g transform="translate(-60 -19) scale(4)">"""
    ]
    data = next(
        l
        for l in (HW / "cad/engineering-06/bench.html").read_text().splitlines()
        if l.startswith("const boards=")
    )
    sig = json.loads(data[13:-1])["signal"]
    points = " ".join(f"{x},{y}" for x, y in sig["outline"])
    s.append(f'<polygon points="{points}" fill="#134e56" stroke="#56a99f" stroke-width=".4"/>')
    for r, c in sig["parts"].items():
        x, y, u, v = c["case"]
        col = "#102332" if "_U" in r else "#8bc0b4"
        s.append(
            f'<rect x="{x}" y="{y}" width="{u - x:.2f}" height="{v - y:.2f}" fill="{col}" opacity=".8"><title>{r}</title></rect>'
        )
    s.append("""<rect x="116" y="108" width="160" height="70" fill="#14523d" stroke="#7cdeb0" stroke-width=".4"/>
    <path d="M116 133H276" stroke="#7cdeb0" stroke-dasharray="1,1" stroke-width=".3"/>
    <rect x="30" y="108" width="81" height="70" fill="#342c27" stroke="#d89546" stroke-width=".5" stroke-dasharray="2,1"/>
    <g fill="#f9bc74" font-size="4.6" text-anchor="middle">
    <text x="70.5" y="136">Reserved for protection</text>
    <text x="70.5" y="143">and startup control</text>
    <text x="70.5" y="155" font-size="3.8">Circuit and fit unresolved</text></g>""")
    for line in (OUT / "afx1000c.kicad_pcb").read_text().splitlines():
        if not line.startswith("(footprint "):
            continue
        f = read_sexpr(line)
        x, y = map(float, first(f, "at")[1:3])
        r = first(f, "property")[2]
        if r[0] == "H":
            s.append(
                f'<circle cx="{x + 16}" cy="{y + 33}" r="1.2" fill="#081924" stroke="#d1c397" stroke-width=".35"/>'
            )
            continue
        w, h, fill = {"U": (4, 4, "#091a22"), "J": (3, 2, "#ffcf7f"), "L": (5, 5, "#8eb5ac")}.get(
            r[0], (1.9, 0.85, "#89bf96")
        )
        s.append(
            f'<rect x="{x + 16 - w / 2}" y="{y + 33 - h / 2}" width="{w}" height="{h}" fill="{fill}"><title>{r}</title></rect>'
        )
    s.append("""</g><text x="60" y="741" font-size="20">C01   ·   Power and monitoring   /   160 × 70 mm   /   4 layers</text>
    <text x="60" y="770" font-size="15" fill="#95b6be">Board outlines and placement markers from CAD. Both faces shown together. No wiring or enclosure fit implied.</text>
    </g></svg>""")
    (HERE / "overview.svg").write_text("\n".join(s) + "\n")


if __name__ == "__main__":
    render()
