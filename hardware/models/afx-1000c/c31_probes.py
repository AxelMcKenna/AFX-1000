"""C31 relay probe sheet from the front copper pad coordinates."""

import json

from c31_build import ROOT


def draw(root=ROOT, revision="C31", gain=False, feedback=False, monitor=False, thermal=False):
    assert sum((gain, feedback, monitor, thermal)) <= 1
    audio = json.JSONDecoder().raw_decode((root / "assembly.html").read_text().split("const boards=")[1])[0][
        1 if monitor else 0
    ]
    assert (audio["w"], audio["h"]) == ((94, 58) if monitor else (100, 100))
    pads = {ref + "." + p[0]: p[1:] for ref, part in audio["parts"].items() for p in part["pads"] if p[0]}
    groups = [
        ("U24   /   Permission latch", 49, 77, 42, "U24.14 U24.7 U24.1 U24.3 U24.5 U24.9"),
        ("U35   /   Relay logic", 69.8, 64, 40, "U35.5 U35.3 U35.2 U35.4 C33.1 C33.2"),
        ("U27   /   Reset clamp", 82, 62, 70, "U27.6 U27.2 U27.5 U27.1"),
        ("Q1   /   Coil switch", 82, 14, 75, "Q1.1 Q1.2 Q1.3"),
    ]
    if gain:
        groups = [
            ("Q1   /   Bypass relay", 81, 14, 60, "Q1.1 Q1.2 Q1.3 C34.1 C34.2"),
            ("Q2   /   Range relays", 44, 43, 33, "Q2.1 Q2.2 Q2.3 C35.1 C35.2"),
            ("R30   /   Bypass drive", 76, 44, 33, "R30.1 R30.2 R31.1 R31.2"),
            ("R55   /   Range drive", 39, 46, 46, "R55.1 R55.2 R56.1 R56.2"),
        ]
    if feedback:
        groups = [
            ("U24   /   Local latch", 49, 77, 42, "U24.14 U24.7 U24.1 U24.9"),
            ("U38   /   D28 driver", 71.3, 67.3, 56, "U38.2 U38.3 U38.4 U38.5 C36.1 C36.2"),
            ("R73, R74   /   Feedback network", 79.9, 70.4, 24, "R73.1 R73.2 R74.1 R74.2"),
            ("J_BP2   /   Cable end", 89, 80.62, 21, "J_BP2.2 J_BP2.3 J_BP2.4 J_BP2.5 J_BP2.6"),
        ]
    if monitor:
        groups = [
            ("U16   /   Gain 200", 42.05, 41.35, 58, "U16.1 U16.2 U16.3 U16.4 U16.5 U16.6"),
            ("R39   /   Current shunt", 46, 41.2, 64, "R39.1 R39.2"),
            ("U17   /   Open drain", 30.95, 53.45, 60, "U17.1 U17.2 U17.3 U17.4 U17.5"),
            ("R40, C38   /   Filter", 26.5, 52.6, 52, "R40.1 R40.2 C38.1 C38.2"),
        ]
    if thermal:
        groups = [
            ("K1   /   Bypass winding", 83.81, 34, 32, "K1.1 K1.16"),
            ("K3   /   Gain winding", 55, 40, 36, "K3.1 K3.8"),
            ("R541   /   Current through K3", 46.5, 45, 46, "R541.1 R541.2 Q2.3 Q2.2"),
            ("U39   /   Local supply", 14, 14.9, 61, "U39.5 U39.2 U39.1"),
        ]
        assert [
            pads[p][-1] for p in "K1.1 K1.16 K3.1 K3.8 R541.1 R541.2 Q2.3 Q2.2 U39.5 U39.2 U39.1".split()
        ] == [
            "+5V",
            "COIL_LOW",
            "+5V",
            "K3_RETURN",
            "K3_RETURN",
            "GAIN_LOW",
            "GAIN_LOW",
            "GND",
            "+5V",
            "GND",
            "FUSED5",
        ]
    ink = "#182b40"
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 1414 1000"><title>C31 insert relay probes</title><rect width="1414" height="1000" fill="white"/><g font-family="DejaVu Sans,sans-serif">'
    ]

    def text(x, y, val, size=18, col=ink, w=400, anchor="start"):
        s.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{col}" text-anchor="{anchor}">{val}</text>'
        )

    def rect(x, y, width, h, col, r=2):
        s.append(f'<rect x="{x}" y="{y}" width="{width}" height="{h}" fill="{col}" rx="{r}"/>')

    text(38, 51, "AFX-1000C   /   C31 stereo insert", 34, w=700)
    text(1376, 50, "RELAY PROBES     •     ENGINEERING HOLD", 18, "#ad420c", 700, "end")
    text(
        40,
        88,
        "Component side. X right and Y down from the upper left of the 100 mm board. Each view has a different scale.",
        20,
    )
    num = 0
    for i, (title, cx, cy, scale, refs) in enumerate(groups):
        x = 40 + 680 * (i % 2)
        y = 156 + 390 * (i // 2)
        color = "#00716f" if i in (0, 3) else "#a74514"
        text(x, y - 15, title, 22, color, 700)
        rect(x, y, 332, 258, ink, 8)
        for px, py, a, b, _ in pads.values():
            u = 166 + (px - cx - a / 2) * scale
            v = 129 + (py - cy - b / 2) * scale
            if 0 <= u <= 332 - a * scale and 0 <= v <= 258 - b * scale:
                rect(x + u, y + v, a * scale, b * scale, "#adbed0")
        for off, label in [(347, "Pad"), (506, "X mm"), (587, "Y mm")]:
            text(x + off, y + 14, label, 15, color, 700)
        marks = []
        for j, ref in enumerate(refs.split()):
            num += 1
            px, py, _, _, net = pads[ref]
            u = x + 166 + (px - cx) * scale
            v = y + 129 + (py - cy) * scale
            assert x + 14 <= u <= x + 318 and y + 14 <= v <= y + 244
            assert all((u - a) ** 2 + (v - b) ** 2 > 26**2 for a, b in marks)
            marks.append((u, v))
            s.append(f'<circle cx="{u}" cy="{v}" r="12" fill="{color}" stroke="white" stroke-width="2"/>')
            text(u, v + 5, num, 14, "white", 700, "middle")
            ty = y + 38 + 41 * j
            if j % 2 == 0:
                rect(x + 343, ty - 17, 310, 40, "#edf3f7")
            text(x + 347, ty, f"{num:02}   {ref}", 15, color, 700)
            for off, value in [(506, px), (587, py)]:
                text(x + off, ty, f"{value:.4f}", 14)
            text(x + 347, ty + 17, net, 14)
    text(
        40,
        882,
        "Differential readings     K1   01 − 02      /      K3   03 − 04      /      R541   05 − 06      /      U39 output   09 − 10"
        if thermal
        else "D28 is a readback of U24.9. Verify both K1 poles separately. Measure Q1.1 relative to Q1.2, including switching transients.",
        18,
        w=700,
    )
    text(
        40,
        922,
        "K3 current in mA = R541 drop in mV ÷ measured Ω. Use K3 pin 8 for winding voltage. Q2 pin 3 includes the resistor."
        if thermal
        else "U26 pin 5 senses the 5 V divider. J_BP2 pin 3 carries permission to P.J6 pin 3. See assembly.html for other pads.",
        18,
    )
    text(
        40,
        964,
        "See HEAT.md. Remove all power and verify discharge before fitting insulated probes. Never measure resistance live."
        if thermal
        else "Disconnect W.J1, USB and audio sources. Verify discharge before attaching insulated leads. Review TEST.md before use.",
        18,
        "#a74514",
        700,
    )
    svg = "\n".join(s + ["</g></svg>"]) + "\n"
    if gain:
        svg = svg.replace("RELAY PROBES", "GATE PROBES").replace("relay probes", "gate probes")
        svg = svg.replace(
            "D28 is a readback of U24.9. Verify both K1 poles separately. Measure Q1.1 relative to Q1.2, including switching transients.",
            "Measure each gate relative to its source. Check both K1 poles and the actual range contacts on K2 and K3.",
        )
        svg = svg.replace(
            "U26 pin 5 senses the 5 V divider. J_BP2 pin 3 carries permission to P.J6 pin 3. See assembly.html for other pads.",
            "Use AO3400A at Q1 and Q2. R30 3.9 kΩ, R55 1.5 kΩ, R31 and R56 34 kΩ. C34 and C35 both 10 nF.",
        )
    if feedback:
        svg = svg.replace("RELAY PROBES", "FEEDBACK PROBES").replace("relay probes", "feedback probes")
        svg = svg.replace(
            "D28 is a readback of U24.9. Verify both K1 poles separately. Measure Q1.1 relative to Q1.2, including switching transients.",
            "U24.9 feeds U35.2 and U38.2. D28 is downstream of U38.4 and R73. Verify K1 contacts separately.",
        )
        svg = svg.replace(
            "U26 pin 5 senses the 5 V divider. J_BP2 pin 3 carries permission to P.J6 pin 3. See assembly.html for other pads.",
            "J_BP2 pin 3 goes to P.J6.3. Compare both ends relative to their own returns. Do not force an active output.",
        )
    if monitor:
        svg = (
            svg.replace("RELAY PROBES", "CURRENT MONITOR")
            .replace("relay probes", "current monitor")
            .replace("stereo insert", "power board")
        )
        svg = (
            svg.replace("100 mm board", "94 × 58 mm board")
            .replace(
                "D28 is a readback of U24.9. Verify both K1 poles separately. Measure Q1.1 relative to Q1.2, including switching transients.",
                "R39.1 receives LIMITED5 from U15.6. R39.2 feeds J3.1. Measure U16.4 to U16.5 directly with a differential input.",
            )
            .replace(
                "U26 pin 5 senses the 5 V divider. J_BP2 pin 3 carries permission to P.J6 pin 3. See assembly.html for other pads.",
                "Compare U17.4 and U17.3 at the comparator. BAD_N is shared with U9. Record both voltages, CUT and J3.1 together.",
            )
        )
    if thermal:
        svg = svg.replace("RELAY PROBES", "WINDING TEMPERATURE").replace("relay probes", "thermal probes")
    return svg.replace("C31", revision)


if __name__ == "__main__":
    (ROOT / "relay.svg").write_text(draw())
