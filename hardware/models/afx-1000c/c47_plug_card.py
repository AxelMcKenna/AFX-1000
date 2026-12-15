"""A4 connector trial sheet. Project gauge pins and the J4.1 dressing line at 1:1."""

from html import escape

from c47_plugs import HEADERS, supply_trial

INK = "#153344"
GREEN = "#00695f"
BLUE = "#255da1"
GREY = "#b4c9d1"
PALE = "#edf4f7"
AMBER = "#ac460f"


def sheet(title):
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
        f"<title>{escape(title)}</title>",
        '<rect width="210" height="297" fill="white"/><g font-family="DejaVu Sans,sans-serif" stroke-linejoin="round">',
    ]

    def text(x, y, t, h=3.3, c=INK, bold=False, anchor="start"):
        s.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{h}" fill="{c}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(t))}</text>'
        )

    def line(points, col=INK, w=0.4, dash="none"):
        coords = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
        s.append(
            f'<polyline points="{coords}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}" fill="none"/>'
        )

    def rect(x, y, w, h, fill, col="none"):
        s.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" stroke="{col}" stroke-width=".3"/>'
        )

    def dot(x, y, first):
        s.append(
            f'<circle cx="{x:g}" cy="{y:g}" r="{1 if first else 0.7}" fill="{AMBER if first else INK}"/>'
        )

    return s, text, line, rect, dot


def drawing(entries, turns, service):
    s, text, line, rect, dot = sheet("C47B six plug gauges and J4.1 service check")

    def block(i, x, y):
        e = entries[i]
        ref = list(HEADERS)[i]
        row = [r for r in turns if r["header"] == ref]
        w, h = e["x_mm"], e["y_mm"]
        rect(x - w / 2, y - h / 2, w, h, PALE, INK)
        pitch = 2 if ref.startswith("W") else 2.5
        n, axis = HEADERS[ref]
        for r in row:
            offset = ((n + 1) / 2 - int(r["pin"])) * pitch
            if ref == "W.J3":
                offset = -offset
            dot(x + (offset if axis == "Y" else 0), y + (offset if axis == "X" else 0), r["pin"] == "1")

    text(11, 14, "AFX-1000C   /   C47B    •    CONNECTOR FIT", 3.55, GREEN, True)
    text(199, 14, "UNPOWERED TRIAL", 3.5, AMBER, True, "end")
    text(11, 25, "Six plug gauges and the lid lift", 6.7, INK, True)
    text(
        11,
        33,
        "Top view through the lid   /   Rear edge at top   /   Orange marks pin 1   /   All dimensions in mm",
    )
    for i, ref in enumerate(HEADERS):
        x = 25 + 32 * i
        text(x, 45, ref, 4, GREEN, True, "middle")
        block(i, x, 58)
        text(x, 74, ["Front", "30° left*", "Right", "Right", "Front", "Right"][i], 3.5, INK, True, "middle")
    text(
        11, 83, "Directions show the first bend. *At P.J4 start toward the front and angle 30° to your left."
    )
    text(11, 89, "Match the wider bore to the pin 1 recess. Keep W.J24 centre solid. Use soft cord up to Ø1.")
    text(11, 101, "J4 pin 1   /   Tray plan", 4.25, INK, True)
    ox, oy = -27, 76
    rect(11, oy + 30, 68, 31, PALE)
    rect(117 + ox, oy + 36, 28, 19, "#fff1d7", "#daaf71")
    rect(120 + ox, oy + 39.75, 13, 8.5, "#e8bc78")
    text(126.5 + ox, oy + 45, "470 µF", 2.65, INK, True, "middle")
    block(1, ox + 159.75, oy + 46)
    block(4, ox + 64, oy + 43)
    block(5, ox + 102, oy + 46.7)
    for x in [49, 51.5, 54, 56.5]:
        dot(ox + x, oy + 38.7, x == 49)
    text(ox + 49, oy + 36, "W.J4", 3.3, INK, True)
    text(ox + 159.75, oy + 39, "P.J4", 3.3, INK, True, "middle")
    text(ox + 71, oy + 38, "J3", 2.9)
    text(ox + 92, oy + 44, "J24", 2.9)
    for diagonal, col, dash in [(False, AMBER, "2 1"), (True, GREEN, "none")]:
        path, _ = supply_trial(0, diagonal)
        line([(ox + x, oy + y) for x, y, z in path], col, 0.86, dash)
    text(150, 111, "Try the green path", 3.55, GREEN, True)
    for i, msg in enumerate(
        [
            "Keep the vent to the left.",
            "Allow 3.5 straight at pin 1",
            "before the 6 radius bend.",
            "Orange runs short when",
            "the lid is raised.",
        ]
    ):
        text(150, 117 + i * 4.8, msg, 3.12)
    text(11, 151, "J4 pin 1   /   Side view from the front", 4.25, INK, True)
    base = 225
    rect(11, base - 8, 68, 1.6, INK)
    text(11, base - 10, "W", 3.3, INK, True)
    for lift, col in [(40, BLUE), (0, GREEN)]:
        path, _ = supply_trial(lift)
        top = base - 29.4 - lift
        rect(ox + 142, top - 1.6, 29, 1.6, col)
        rect(ox + 153, top, 13.5, 10, PALE, col)
        line([(ox + x, base - z) for x, y, z in path], col, 0.92)
        text(ox + 173, top + 3.5, "Lift 40" if lift else "Closed", 3.5, col, True)
    text(11, 165, "Wire centreline", 3.4, INK, True)
    text(11, 171, "2 straight at other exits", 3.1)
    text(11, 176, "5 straight above W.J4", 3.1)
    text(11, 181, "Hold the lid parallel", 3.1)
    rect(11, 228, 188, 18, PALE)
    for i, (key, label, col) in enumerate([("diagonal_mm", "Angled", GREEN), ("square_mm", "Square", AMBER)]):
        t = service[-1][key]
        text(16 + i * 92, 235, f"{label} at 40 mm lift", 3.45, col, True)
        text(
            16 + i * 92,
            241,
            f"{t:.1f} mm used   /   {abs(170 - t):.1f} mm " + ("left" if t < 170 else "short"),
            3.3,
        )
    text(
        11,
        254,
        "Length estimates cover one lead. Test all four together with the restrained capacitor and other cables.",
    )
    text(
        11,
        261,
        "Keep both USB leads out. Stop at the first sign of tension. Never lift the lid by its harness.",
        3.4,
        AMBER,
        True,
    )
    text(11, 268, "Print at actual size. Check the scale and all gauge holes before using the sheet.")
    line([(11, 280), (111, 280)])
    for i in range(11):
        line([(11 + 10 * i, 280), (11 + 10 * i, 276 if i % 5 == 0 else 278)])
    text(116, 281, "100 mm", 3.4, INK, True)
    text(199, 281, "ENGINEERING HOLD", 3.3, AMBER, True, "end")
    return "\n".join(s + ["</g></svg>"]) + "\n"


def bundle_drawing(rows, *, onboard=False):
    from c47_bundle import ENDS, MAX_LIFT, STEP, TAPS, measure

    s, text, line, rect, dot = sheet("C47B J4 alternative four-cord trial only")
    colours = [GREEN, BLUE, AMBER, "#803c82"]
    text(11, 14, "AFX-1000C   /   C47B    •    J4", 3.6, GREEN, True)
    text(199, 14, "SOFT CORD ONLY", 3.6, AMBER, True, "end")
    text(11, 25, "Four fixed lengths through the lift", 6.6, INK, True)
    text(
        11, 33, "Trial B   /   Mark the free spans below. Leave both ends long. Do not cut real wires.", 3.55
    )
    text(11, 44, "P.J4", 3.4, INK, True)
    text(30, 44, "Plug exit", 3.3, INK, True)
    text(199, 44, "W.J4 board surface", 3.3, INK, True, "end")
    for i, col in enumerate(colours):
        length = 170 - i * STEP - ENDS
        y = 52 + 9 * i
        x = 30 + length
        text(12, y + 1.1, f"{i + 1}", 3.7, col, True)
        line([(30, y), (x, y)], col, 0.55)
        for xx in [30, x]:
            line([(xx, y - 2.7), (xx, y + 2.7)], col, 0.55)
        rect(92, y - 3.5, 27, 7, "white")
        text(105.5, y + 1.15, f"{length:.1f} mm", 3.35, col, True, "middle")
    text(11, 89, "Seat the two marks at the indicated faces. Keep the same marks at every height.", 3.4)
    for lift, base in [(0, 108), (MAX_LIFT, 169)]:
        paths, ys, _ = measure(lift)
        text(11, base - 6, "Closed" if not lift else f"Lid raised {MAX_LIFT} mm", 4.3, INK, True)
        text(199, base - 6, "Top view   /   Rear at top   /   1:1", 3.3, INK, False, "end")
        ox, oy = -26, base - 31
        rect(11, base, 95 - 26, 29.7, PALE)
        if onboard:
            s.append(
                f'<circle cx="{146.66256 + ox}" cy="{40.63744 + oy}" r="4.75" fill="#f2d699" stroke="{AMBER}" stroke-width=".2"/>'
            )
            text(138 + ox, 41.5 + oy, "C26", 3, INK, True, "end")
        else:
            rect(120 + ox, 39.75 + oy, 13, 8.5, "#f2d699", AMBER)
            text(126.5 + ox, 45 + oy, "470 µF", 2.7, INK, True, "middle")
        rect(156 - 3 + ox, 42 + oy, 13.5, 8, PALE, INK)
        rect(60.5 + ox, 40 + oy, 7, 6, PALE, INK)
        rect(99 + ox, 42.2 + oy, 6, 9, PALE, INK)
        text(49 + ox, 36 + oy, "W.J4", 3.2, INK, True)
        text(159.75 + ox, 39 + oy, "P.J4", 3.2, INK, True, "middle")
        for i, (path, col) in enumerate(zip(paths, colours, strict=True)):
            assert abs(ys[i] - rows[lift][f"w{i + 1}_corner_y_mm"]) < 0.001
            line([(ox + x, oy + y) for x, y, z in path], col, 1.2)
            for x, y, z in [path[0], path[-1]]:
                s.append(f'<circle cx="{ox + x}" cy="{oy + y}" r=".95" fill="{col}"/>')
            if not onboard and i + 1 in TAPS:
                a, b = TAPS[i + 1]
                rect(ox + a, oy + 64 - 3 * i - 1.6, b - a, 3.2, "none", INK)
        for i, msg in enumerate(
            (
                [
                    "From W, aim 30° right",
                    "of straight toward you.",
                    "From P, aim 30° left.",
                    "Keep pin 1 outside.",
                    "Boxes show mock taps.",
                ]
                if not lift
                else [
                    "Support the lid.",
                    "Keep it parallel.",
                    "Check at each step.",
                    "Stop at any tension.",
                    "Never pull on a joint.",
                ]
            )
        ):
            text(149, base + 5 + i * 6, msg, 3.25, INK, i == 0)
    rect(11, 218, 188, 25, PALE)
    text(16, 226, "Check the actual fit", 3.85, GREEN, True)
    text(16, 233, "Try four cords together with the dummy capacitor and two insulated joint gauges.", 3.4)
    text(16, 239, "Check wire diameter, bend limits, plug access and clearance to the other cables.", 3.4)
    text(
        11,
        253,
        "This experiment uses staggered marks. It does not change the 170 mm wire order.",
        3.45,
        AMBER,
        True,
    )
    text(
        11,
        261,
        "Disconnect both USB leads. Use trial plates only. Print A4 at actual size. Verify both scales.",
        3.28,
    )
    for i in range(11):
        line([(11 + 10 * i, 280), (11 + 10 * i, 276 if i % 5 == 0 else 278)])
    line([(11, 280), (111, 280)])
    text(115, 281, "100 mm", 3.4, INK, True)
    line([(191, 270), (191, 290)])
    for i in (270, 280, 290):
        line([(189, i), (193, i)])
    text(186, 281, "20 mm", 3.4, INK, True, "end")
    if onboard:
        s = [
            t.replace("C47B", "C48")
            .replace("Boxes show mock taps.", "No cable splices.")
            .replace(
                "Try four cords together with the dummy capacitor and two insulated joint gauges.",
                "Try all four cords with the C26 gauge against the back of the controller plate.",
            )
            for t in s
        ]
    return "\n".join(s + ["</g></svg>"]) + "\n"
