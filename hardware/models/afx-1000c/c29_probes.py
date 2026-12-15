"""Print a front-side test index from the audited C29 board map."""

import json

from c29_design import ROOT

POINTS = [
    ("C9", "1", "STAR5"),
    ("R9", "2", "FAULT_N"),
    ("R11", "1", "BOOST_EN"),
    ("A1", "3", "RAW24"),
    ("C7", "1", "BOOST5"),
    ("C9", "2", "GND"),
    ("R8", "2", "READY"),
    ("U5", "6", "ARMED"),
    ("U6", "4", "CLEAR_N"),
    ("R21", "1", "UV"),
    ("C11", "1", "STAR5"),
    ("C19", "2", "GND"),
]


def guide(protection=False, root=ROOT):
    data = json.JSONDecoder().raw_decode((root / "assembly.html").read_text().split("const boards=")[1])[0][1]
    assert (data["w"], data["h"]) == (94, 58)
    pads = {(ref, p[0]): p[1:] for ref, part in data["parts"].items() for p in part["pads"] if p[0]}
    ink = "#16273b"
    teal = "#00716f"
    red = "#a74514"
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 1414 1000">',
        "<title>C29 power board measurement points, component side</title>",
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

    if protection:
        text(37, 49, "AFX-1000C    /    C29 protection probes", 30, ink, True)
        text(1375, 47, "BENCH REVIEW     •     HOLD FABRICATION", 17, red, True, "end")
        text(
            38,
            80,
            "Front view, USB-C at top. Enlarged detail. X right and Y down in mm from the upper left of the whole board.",
            18,
        )
        groups = [
            (
                "01    Supply and shutdown",
                13,
                16.5,
                15.5,
                [
                    ("R37.2", "ARM_KEEP"),
                    ("C20.1", "PROTECTED"),
                    ("R32.1", "RUN"),
                    ("C24.1", "RESET_N"),
                    ("R36.2", "MAIN_EN"),
                    ("C1.1", "ON"),
                    ("R31.2", "DUMP"),
                    ("U12.2", "KILL"),
                ],
            ),
            (
                "02    Arming",
                9,
                22.5,
                15,
                [
                    ("R33.1", "CUT"),
                    ("U13.4", "ARM_N"),
                    ("U13.6", "READY_N"),
                    ("R8.2", "READY"),
                    ("R35.2", "DEADLINE"),
                    ("C34.1", "FILTERED_RUN"),
                    ("C9.1", "STAR5"),
                    ("C9.2", "GND"),
                ],
            ),
            (
                "03    Voltage detection and cutoff",
                40,
                39,
                13,
                [
                    ("C23.1", "REF25"),
                    ("R23.1", "OV_IN"),
                    ("R22.1", "REG5"),
                    ("R25.1", "UV_IN"),
                    ("R28.1", "UV_REF"),
                    ("R27.1", "UV_ARM"),
                    ("R29.2", "BAD_N"),
                    ("R30.2", "REG_EN"),
                    ("J3.1", "INSERT5"),
                ],
            ),
        ]
        for i, (title, left, top, scale, points) in enumerate(groups):
            tint = teal if i != 1 else red
            oy = 127 + 285 * i
            text(40, oy - 12, title, 20, tint, True)
            rect(40, oy, 495, 238, 8, ink)
            for x, y, dx, dy, net in pads.values():
                ax = (x - dx / 2 - left) * scale
                ay = (y - dy / 2 - top) * scale
                if 0 <= ax <= 495 - dx * scale and 0 <= ay <= 238 - dy * scale:
                    rect(40 + ax, oy + ay, dx * scale, dy * scale, 2, "#a7bacd")
            for x, label in [
                (573, "ID"),
                (622, "Pad"),
                (750, "Signal"),
                (991, "X mm"),
                (1118, "Y mm"),
                (1230, "Group"),
            ]:
                text(x, oy - 10, label, 15, tint, True)
            locations = []
            for j, (ref, signal) in enumerate(points):
                x, y, dx, dy, net = pads[tuple(ref.split("."))]
                assert net == signal
                xp, yp = 40 + (x - left) * scale, oy + (y - top) * scale
                ax, ay = {
                    "U13.4": (-24, -16),
                    "U13.6": (-24, 16),
                    "R28.1": (-23, 5),
                    "R29.2": (23, -6),
                    "R27.1": (22, 7),
                }.get(ref, (0, 0))
                if ax:
                    s.append(f'<path d="M{xp:g},{yp:g} l{ax},{ay}" stroke="white" stroke-width="2"/>')
                    dot(xp, yp, 3, "#67fbda")
                xp += ax
                yp += ay
                assert 54 <= xp <= 521 and oy + 14 <= yp <= oy + 224, (ref, xp, yp - oy)
                assert all((xp - a) ** 2 + (yp - b) ** 2 >= 28**2 for a, b in locations), ref
                locations.append((xp, yp))
                code = 1 + j + 8 * i
                badge(xp, yp, code, tint)
                pos = oy + 15 + 26 * j
                if j % 2 == 0:
                    rect(566, pos - 13, 807, 26, 3, "#f0f4f7")
                text(581, pos + 6, code, 16, tint, True, "middle")
                for x0, txt in [
                    (622, ref),
                    (750, signal),
                    (991, f"{x:.4f}"),
                    (1118, f"{y:.4f}"),
                    (1230, ["Power", "Arming", "Window"][i]),
                ]:
                    text(x0, pos + 6, txt, 16)
        text(
            40,
            975,
            "Disconnect W.J1 and verify discharge before attaching insulated leads. Use local differential returns and observe the loading limits in TEST.md.",
            16,
            red,
            True,
        )
        return "\n".join(s + ["</g></svg>"]) + "\n"

    text(37, 53, "AFX-1000C    /    C29 power board", 32, ink, True)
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
            ("02    Timer and reset", 40, 684, 15, 2, 32, 25, 16.5),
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
                '<rect x="56" y="415" width="200" height="132" rx="4" stroke="#ffb78b" stroke-width="2" stroke-dasharray="5 3" fill="none"/>'
            )
            text(270, 546, "02", 15, "#ffb78b", True)
            text(228, 190, "USB-C", 14, "white", True, "middle")
            text(240, 508, "U3", 13, "white", True, "middle")
        else:
            text(122, 869, "U5", 13, "white", True, "middle")
            text(550, 737, "Timer measurement", 19, ink, True)
            for line, txt in enumerate(
                [
                    "Use pin 6 for U5 output.",
                    "Avoid loading DIV and SET.",
                    "Marker 9 goes to U3 pin 5.",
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
    (ROOT / "protection.svg").write_text(guide(True))
