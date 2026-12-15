"""Print a front-side test index from the audited C24 board map."""

import json

from c24_design import ROOT

POINTS = [
    ("C9", "1", "STAR5"),
    ("R9", "2", "FAULT_N"),
    ("R11", "1", "BOOST_EN"),
    ("A1", "3", "RAW24"),
    ("C7", "1", "BOOST5"),
    ("C9", "2", "GND"),
    ("R14", "2", "TIME_IN"),
    ("R20", "1", "TIME_REF"),
    ("U5", "1", "CLEAR_N"),
    ("C11", "2", "HOLD"),
    ("C11", "1", "STAR5"),
    ("C19", "2", "GND"),
]


def guide():
    data = json.JSONDecoder().raw_decode((ROOT / "assembly.html").read_text().split("const boards=")[1])[0][1]
    assert (data["w"], data["h"]) == (94, 58)
    pads = {(ref, p[0]): p[1:] for ref, part in data["parts"].items() for p in part["pads"] if p[0]}
    ink = "#16273b"
    teal = "#00716f"
    red = "#a74514"
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 1414 1000">',
        "<title>C24 power board measurement points, component side</title>",
        '<rect width="1414" height="1000" fill="white"/><g font-family="DejaVu Sans,sans-serif">',
    ]

    def text(x, y, value, size=18, color=ink, bold=False, anchor="start"):
        s.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{value}</text>'
        )

    def rect(x, y, w, h, r, fill):
        s.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}"/>')

    def dot(x, y, r, fill):
        s.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>')

    def badge(x, y, num, color):
        dot(x, y, 14, "white")
        dot(x, y, 12, color)
        text(x, y + 5, num, 14, "white", True, "middle")

    text(37, 53, "AFX-1000C    /    C24 power board", 32, ink, True)
    text(1375, 49, "BENCH REVIEW     •     HOLD FABRICATION", 18, red, True, "end")
    text(
        38,
        88,
        "Component side, USB-C at top. Cross-check the pad and net before attaching any leads. Enlarged for clarity.",
        19,
    )
    for i, (title, ox, oy, scale, left, top, w, h) in enumerate(
        [
            ("01    Supply and startup", 40, 159, 8, 0, 0, 94, 58),
            ("02    Comparator detail", 40, 684, 23, 4, 38.8, 19.7, 10.8),
        ]
    ):
        tint = red if i else teal
        text(ox, oy - 19, title, 22, tint, True)
        rect(ox, oy, scale * w, scale * h, 10, ink)
        for (r, n), (x, y, dx, dy, net) in pads.items():
            if x - dx / 2 < left or y - dy / 2 < top or x + dx / 2 > left + w or y + dy / 2 > top + h:
                continue
            rect(
                ox + (x - left - dx / 2) * scale,
                oy + (y - top - dy / 2) * scale,
                dx * scale,
                dy * scale,
                2,
                "#a7bacd",
            )
        if not i:
            for x in (4, 90):
                for y in (4, 54):
                    dot(ox + x * scale, oy + y * scale, 12, "white")
            s.append(
                '<rect x="72" y="469.4" width="157.6" height="86.4" rx="4" stroke="#ffb78b" stroke-width="2" stroke-dasharray="5 3" fill="none"/>'
            )
            text(245, 546, "02", 15, "#ffb78b", True)
            text(228, 190, "USB-C", 14, "white", True, "middle")
            text(240, 508, "U3", 13, "white", True, "middle")
        else:
            text(210, 779, "U5", 13, "white", True, "middle")
            text(550, 737, "Timer measurement", 19, ink, True)
            for line, txt in enumerate(
                [
                    "Measure C11 across 11 and 10.",
                    "Neither end is ground.",
                    "Check U5 pin 1 at marker 9.",
                    "Use low-capacitance probes.",
                ]
            ):
                text(550, 777 + line * 30, txt, 16, red if line == 1 else ink, line == 1)
        t = oy + 18
        for x, label in [(841, "ID"), (893, "Pad"), (999, "Signal"), (1166, "X mm"), (1284, "Y mm")]:
            text(x, t, label, 16, tint, True)
        for j in range(6):
            index = j + 6 * i
            r, n, signal = POINTS[index]
            x, y, dx, dy, net = pads[r, n]
            assert net == signal and left <= x <= left + w and top <= y <= top + h
            px, py = ox + (x - left) * scale, oy + (y - top) * scale
            pos = t + 39 + 38 * j
            if j % 2 == 0:
                rect(828, pos - 25, 544, 36, 3, "#f0f4f7")
            badge(850, pos - 7, index + 1, tint)
            for at, label in [(893, r + "." + n), (999, signal), (1166, f"{x:.4f}"), (1284, f"{y:.4f}")]:
                text(at, pos, label, 17)
            if i == 0:
                a, b = [(-35, -23), (32, 32), (34, 28), (38, 6), (-27, -33), (33, -23)][j]
                s.append(f'<path d="M{px:g},{py:g} l{a},{b}" stroke="white" stroke-width="2"/>')
                dot(px, py, 5, "#67fbda")
                badge(px + a, py + b, index + 1, tint)
            else:
                badge(px, py, index + 1, tint)
    text(833, 470, "Scope capture order", 20, teal, True)
    for line, txt in enumerate(
        [
            "Use markers 1–4 for the four recorded signals.",
            "Measure boost input and current on another run.",
            "Reference voltages locally with differential probes.",
            "Connect with power removed and rails discharged.",
            "Protect against probe slips and unintended shorts.",
        ]
    ):
        text(833, 502 + line * 27, txt, 17)
    text(
        38,
        974,
        "X increases right, Y down from the upper-left board corner. Coordinates differ from the assembly shop’s lower-left origin. See TEST.md.",
        17,
    )
    return "\n".join(s + ["</g></svg>"]) + "\n"


if __name__ == "__main__":
    (ROOT / "probes.svg").write_text(guide())
