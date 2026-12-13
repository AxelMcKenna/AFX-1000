"""Plot P06 rear contact options in plan view and export trial rectangles."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
POWER = HERE.parent / "engineering-06" / "power"


def draw():
    data = json.loads((HERE / "fit.json").read_text())
    patches = json.loads((POWER / "contact-options.json").read_text())
    regions = json.loads((POWER / "thermal-regions.json").read_text())
    assert data["power_sha256"] == patches["board_sha256"] == regions["board_sha256"]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 1168" width="1140" height="1168" font-family="DejaVu Sans,sans-serif" fill="#122e3b">',
        "<title>Power P06 rear contact study at ±0.15 mm</title>",
        '<rect width="1140" height="1168" fill="#eef3f6"/>',
        '<rect width="1140" height="132" fill="#112d3b"/>',
    ]

    def label(x, y, text, sz=16, color="#163446", weight=400):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{weight}" fill="{color}">{text}</text>'
        )

    label(29, 46, "P06   /   Rear contact study", 30, "white", 700)
    label(
        29,
        81,
        "Trial placement ±0.15 mm in X and Y    ·    1.50 mm minimum side    ·    Dimensions in mm    ·    View from above",
        17,
        "#c3dbe4",
    )
    label(
        29,
        111,
        "Gray = original window      Pale blue = available area      Dashes = travel limits      + = device center      Scales vary",
        16,
        "#c3dbe4",
    )
    scad = [
        "// P06 rear contacts. XY fit candidates only. No thermal or electrical approval.",
        "// KiCad coordinates, Y reflected. Pass travel=true to show the full motion envelope.",
        "module rear_contacts(travel=false) {",
        "  g = travel ? 0.15 : 0;",
    ]

    def rank(ref):
        item = data["contacts"][ref]
        return (item["cases"]["0.15"] is None, item["centered_015"] is None, int(ref[3:]))

    for i, ref in enumerate(sorted(data["contacts"], key=rank)):
        row = data["contacts"][ref]
        w = regions["projected_regions"][ref]["projection_bounds_mm"]
        x0, y0, x1, y1 = w
        scale = min(235 / (x1 - x0), 134 / (y1 - y0))
        tx, ty = 20 + (i % 2) * 557, 150 + (i // 2) * 192
        svg.append(
            f'<g transform="translate({tx} {ty})"><rect width="543" height="178" rx="10" fill="white"/>'
        )

        def point(x, y):
            return 139 + (x - (x0 + x1) / 2) * scale, 89 + (y - (y0 + y1) / 2) * scale

        def rect(box, attrs):
            a, b, c, d = box
            x, y = point(a, b)
            svg.append(
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{(c - a) * scale:.2f}" height="{(d - b) * scale:.2f}" {attrs}/>'
            )

        rect(w, 'fill="#f1f4f5" stroke="#93a6b3"')
        patch = patches["options"][ref]["polygon"]["coordinates"]
        path = "".join("M" + " ".join("%.2f,%.2f" % point(*pt) for pt in ring) + "Z" for ring in patch)
        svg.append(f'<path d="{path}" fill="#b6dfea" fill-rule="evenodd"/>')
        trial = row["cases"]["0.15"]
        label(278, 42, ref, 23, weight=700)
        if trial:
            centered = trial["center_covered_at_all_offsets"]
            color = "#007567" if centered else "#965007"
            a, b, c, d = trial["bounds_mm"]
            rect(
                [a - 0.15, b - 0.15, c + 0.15, d + 0.15],
                f'fill="none" stroke="{color}" stroke-width="1.5" stroke-dasharray="4 3"',
            )
            rect([a, b, c, d], f'fill="{color}" fill-opacity=".82"')
            width, height = trial["size_mm"]
            label(278, 78, "Center covered" if centered else "Off center", 18, color, 700)
            label(278, 111, f"{width:.1f} × {height:.1f}   /   {trial['area_mm2']:.2f} mm²")
            label(
                278,
                141,
                f"{trial['area_mm2'] / ((x1 - x0) * (y1 - y0)):.1%} of original window",
                15,
                "#496373",
            )
            scad.append(f"  translate([{a}-g, {-d}-g]) square([{width}+2*g, {height}+2*g]); // {ref}")
        else:
            color = "#bb3d38"
            rect(row["cases"]["0.00"]["bounds_mm"], f'fill="none" stroke="{color}" stroke-width="3"')
            label(278, 78, "Too narrow", 18, color, 700)
            width, height = row["cases"]["0.00"]["size_mm"]
            label(278, 111, f"{width:.1f} × {height:.1f} before travel")
            label(278, 141, "1.80 required across strip", 15, "#496373")
        x, y = point(*row["center_mm"])
        for stroke, width in [("white", 5), ("#112d3b", 2.5)]:
            svg.append(
                f'<path d="M{x - 8:.2f},{y:.2f}h16 M{x:.2f},{y - 8:.2f}v16" stroke="{stroke}" stroke-width="{width}"/>'
            )
        svg.append("</g>")
    label(
        29,
        1144,
        "Geometric study only. Verify heat spreading, compression, insulation and installed clearances before use.",
        16,
        "#445e6f",
        700,
    )
    svg.append("</svg>")
    scad.extend(["}", "rear_contacts();"])
    return "\n".join(svg) + "\n", "\n".join(scad) + "\n"


if __name__ == "__main__":
    for name, body in zip(("contacts.svg", "contacts.scad"), draw()):
        (HERE / name).write_text(body)
