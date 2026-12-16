"""A4, millimetres, top views with rear at top. Trial cord only."""

from c47_plug_card import AMBER, BLUE, GREEN, INK, PALE, sheet

from .fit import ANGLE, FREE, SPANS, solve


def drawing():
    svg, text, line, rect, dot = sheet("C53 Home 129k • J4 unpowered 40 mm trial")
    colors = [GREEN, BLUE, AMBER, "#823765"]
    names = ["SEED +", "SEED GND", "LED +", "LED GND"]
    text(11, 13, "AFX-1000C   /   C53 HOME 129k     •     J4", 3.5, GREEN, True)
    text(199, 13, "UNPOWERED   /   SOFT CORD ONLY", 3.4, AMBER, True, "end")
    text(11, 25, "Four marks for a 40 mm lid lift", 6.5, INK, True)
    text(
        11,
        33,
        "Print A4 at 100%. Check both scales first. Mark four loose cords. Leave the actual wires uncut.",
        3.25,
    )
    rect(11, 40, 188, 54, PALE)
    text(29, 47, "P.J4   /   Plug exit", 3.2, INK, True)
    text(195, 47, "W.J4   /   Top of power board", 3.2, INK, True, "end")
    for i, (length, color) in enumerate(zip(FREE, colors, strict=True)):
        y = 56 + 10 * i
        text(15, y + 1.2, i + 1, 3.8, color, True)
        line([(29, y), (29 + length, y)], color, 0.65)
        for x in (29, 29 + length):
            line([(x, y - 3), (x, y + 3)], color, 0.55)
        rect(81, y - 3.3, 47, 6.6, "white")
        text(84, y + 1.15, names[i], 3.1, color, True)
        text(125, y + 1.15, f"{length} mm", 3.3, INK, True, "end")
    for base, lift in [(106, 0), (169, 40)]:
        text(11, base, "Lid closed" if not lift else "Lid raised 40 mm", 4.25, INK, True)
        text(199, base, "Plan view   /   Rear at top   /   1:1", 3.15, INK, False, "end")
        dx, dy = -21, base - 26
        rect(11, base + 6, 74, 28.7, PALE)
        for x, y, r, name in [(92.75, 38.95, 5.25, "C8"), (146.66, 40.64, 4.76, "C26")]:
            svg.append(
                f'<circle cx="{x + dx}" cy="{y + dy}" r="{r}" fill="#fde6b6" stroke="{AMBER}" stroke-width=".3"/>'
            )
            text(x + dx, y + dy + 1, name, 2.85, INK, True, "middle")
        for x, y, w, h in [(60.5, 40, 7, 6), (99, 42.2, 6, 9), (153, 42, 13.5, 8)]:
            rect(x + dx, y + dy, w, h, "#d5e5eb", INK)
        text(31.75, base + 10, "W.J4", 3.2, INK, True, "middle")
        text(138.75, base + 14, "P.J4", 3.2, INK, True, "middle")
        for i, color in enumerate(colors):
            path, _ = solve(i + 1, lift, SPANS[i])
            line([(x + dx, y + dy) for x, y, z in path], color, 1.35)
            for x, y, _ in (path[0], path[-1]):
                svg.append(f'<circle cx="{x + dx}" cy="{y + dy}" r=".95" fill="{color}"/>')
        text(25, base + 14, "1", 3, GREEN, True, "end")
        text(147, base + 21, "1", 3, GREEN, True)
        for j, t in enumerate(
            ["Exit toward you", f"W   {ANGLE}° right", f"P    {ANGLE}° left", "6 mm bend radius"]
        ):
            text(158, base + 15 + j * 6, t, 3.2, INK, j == 0)
    line([(11, 226), (199, 226)], GREEN, 0.6)
    text(11, 235, "Hold the lid level. Stop at the first tug.", 4.3, GREEN, True)
    for j, t in enumerate(
        [
            "Seat the marks at the two faces. Leave 5 mm straight above W and 2 mm below the plug.",
            "Use the J4 and C26 gauges. Support the lid separately and lift slowly. Never pull on the cords.",
            "Check the housing can be gripped by 40 mm. Close gently and inspect for snags or scuffs.",
            "This trial uses different lengths from the wire order. Do not use it as a cutting template.",
        ]
    ):
        text(11, 244 + j * 6.2, t, 3.25, AMBER if j == 3 else INK, j == 3)
    line([(11, 281), (111, 281)])
    for i in range(11):
        line([(11 + 10 * i, 281), (11 + 10 * i, 277 if i % 5 == 0 else 279)])
    text(115, 282, "100 mm", 3.4, INK, True)
    line([(189, 270), (189, 290)])
    for y in [270, 280, 290]:
        line([(187, y), (191, y)])
    text(183, 281, "20 mm", 3.4, INK, True, "end")
    return "\n".join(svg + ["</g></svg>"]) + "\n"
