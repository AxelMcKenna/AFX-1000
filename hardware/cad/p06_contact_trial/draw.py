"""Compare the two constrained contacts in P06 board coordinates."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def draw(data):
    old = json.loads((HERE.parent / "engineering-06/power/contact-options.json").read_text())["options"]
    base = json.loads((HERE.parent / "engineering-06/power/envelopes.json").read_text())[
        "component_envelopes"
    ]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="690" viewBox="0 0 1080 690" font-family="DejaVu Sans,sans-serif">',
        "<title>P06 candidate · rear contact clearance</title>",
        '<rect width="1080" height="690" fill="#eff4f6"/>',
        '<rect width="1080" height="108" fill="#172d3e"/>',
    ]

    def text(x, y, words, size=16, colour="#1c3a4c", weight="400", align="start"):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{colour}" text-anchor="{align}">{words}</text>'
        )

    text(28, 42, "P06   /   Rear contact trial", 28, "#ffffff", 700)
    text(
        28,
        79,
        "Front viewpoint    ·    Board coordinates in mm    ·    Rear parts shown as inherited envelopes    ·    Trial only",
        16,
        "#cee0e8",
    )
    for i, ref in enumerate(["P_U101", "P_U22"]):
        tx = 20 + i * 530
        svg.append(f'<rect x="{tx}" y="124" width="510" height="472" rx="9" fill="white"/>')
        row = data["contacts"][ref]
        cx, cy = row["center_mm"]
        a, b, c, d = row["insulator"]["bounds_mm"]
        text(tx + 20, 160, ref, 22, "#143b4a", 700)
        text(tx + 490, 160, f"{c - a:.1f} × {d - b:.1f}   /   ±0.15 per axis", 16, "#047563", 700, "end")
        scale = 49

        def pt(x, y):
            return tx + 255 + (x - cx) * scale, 345 + (y - cy) * scale

        def rect(box, colour, extra=""):
            x, y, X, Y = box
            u, v = pt(x, y)
            svg.append(
                f'<rect x="{u:.2f}" y="{v:.2f}" width="{(X - x) * scale:.2f}" height="{(Y - y) * scale:.2f}" fill="{colour}" {extra}/>'
            )

        rect(row["window_mm"], "#e7edf0", 'stroke="#5c8095"')
        box = row["polygon"]["coordinates"][0]
        rect(
            [min(p[0] for p in box), min(p[1] for p in box), max(p[0] for p in box), max(p[1] for p in box)],
            "#b5e7da",
        )
        rect(
            (a - 0.15, b - 0.15, c + 0.15, d + 0.15),
            "none",
            'stroke="#05715f" stroke-width="1.8" stroke-dasharray="5 3"',
        )
        rect((a, b, c, d), "#048372")
        rect_bounds = old[ref]["polygon"]["coordinates"][0]
        pts = " ".join("%.2f,%.2f" % pt(*q) for q in rect_bounds)
        svg.append(
            f'<polygon points="{pts}" stroke="#c45126" stroke-dasharray="7 5" fill="none" stroke-width="2"/>'
        )
        for x, y in row["through_vias_touching_sweep"]:
            u, v = pt(x, y)
            svg.append(f'<circle cx="{u}" cy="{v}" r="7.35" fill="#334659"/>')
        shown = ["P_C101", "P_R101", "P_R102"] if not i else ["P_C254", "P_R22", "P_C241"]
        svg.append(
            f'<clipPath id="crop{i}"><rect x="{tx + 16}" y="180" width="478" height="355"/></clipPath>'
        )
        svg.append(f'<g clip-path="url(#crop{i})">')
        for name, box, z in base:
            if name not in shown:
                continue
            x, y, X, Y = box
            dy = data["moves_mm"].get(name, [0, 0])[1]
            rect([x, y + dy, X, Y + dy], "#d7e2e9", 'stroke="#7592a6"')
            if dy:
                rect(box, "none", 'stroke="#907c6c" stroke-dasharray="4 2"')
            u, v = pt((x + X) / 2, (y + Y) / 2 + dy)
            text(u, max(201, min(525, v + 5)), name, 14, "#183847", 700, "middle")
        svg.append("</g>")
        u, v = pt(cx, cy)
        svg.append(f'<path d="M{u - 7},{v}h14M{u},{v - 7}v14" stroke="#102f42" stroke-width="3"/>')
        text(
            tx + 20,
            571,
            f"Available patch     {row['before_mm2']:.2f} → {row['available_mm2']:.2f} mm²",
            17,
            "#173d51",
            700,
        )
    text(
        28,
        631,
        "Green rectangle with dashed travel limits    ·    Orange dashes show the former available patch    ·    + device center",
    )
    text(
        28,
        662,
        "Both trial pieces are offset. Verify copper potentials, insulation, pressure and heat transfer before use.",
        16,
        "#8a4216",
        700,
    )
    return "\n".join(svg + ["</svg>"]) + "\n"


def scad(data):
    lines = [
        "// 2D fit study in mm, KiCad board datum with Y reflected. No fabrication approval.",
        "travel = false; // true shows the full swept area under +/-0.15 mm placement error",
        "module p06_trial_strips(travel=false) {",
        "    t = travel ? 0.15 : 0;",
    ]
    for ref in ["P_U101", "P_U22"]:
        x, y, X, Y = data["contacts"][ref]["insulator"]["bounds_mm"]
        lines.append(f"    translate([{x:g}-t, {-Y:g}-t]) square([{X - x:g}+2*t, {Y - y:g}+2*t]); // {ref}")
    return "\n".join(lines + ["}", "p06_trial_strips(travel);", ""])


if __name__ == "__main__":
    data = json.loads((HERE / "power/audit.json").read_text())
    (HERE / "contacts.svg").write_text(draw(data))
    (HERE / "contacts.scad").write_text(scad(data))
