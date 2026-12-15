"""A4 inspection card generated from top-side lands, looking down on C47B."""

import json
from html import escape

from c47_design import BASE, REFS, ROOT


def drawing():
    data = (ROOT / "assembly.html").read_text().split("const boards=")[1]
    parts = json.JSONDecoder().raw_decode(data)[0][0]["parts"]
    pads = {r + "." + n: (x, y, w, h, net) for r, p in parts.items() for n, x, y, w, h, net in p["pads"] if n}
    ink = "#112d3c"
    green = "#08695f"
    amber = "#9e400c"
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 1414 1000"><title>C47B relay resistor inspection</title><g font-family="DejaVu Sans,sans-serif">'
    ]

    def rect(x, y, w, h, fill, r=0):
        s.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" rx="{r}"/>')

    def text(x, y, msg, size=20, color=ink, bold=False, anchor="start"):
        s.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{anchor}">{escape(msg)}</text>'
        )

    rect(0, 0, 1414, 1000, "white")
    text(44, 49, "AFX-1000C    /    C47B    /    STEREO INSERT", 19, green, True)
    text(1370, 49, "ENGINEERING HOLD", 19, amber, True, "end")
    text(44, 108, "Four resistors share the K3 load", 41, ink, True)
    text(
        44,
        153,
        "Component side   •   Rear edge at top   •   Pad centres in mm from the upper left   •   Enlarged view",
        21,
    )
    rect(44, 187, 625, 548, ink, 12)

    def xy(x, y):
        return (356.5 + 31 * (x - 50.2), 461 + 31 * (y - 39))

    # Local locator only. Omit copper and all unrelated components.
    for ref in ["K3", "Q2", "C35", "R415", "R414", *REFS]:
        for n, x, y, w, h, net in parts[ref]["pads"]:
            u, v = xy(x, y)
            if not 50 < u - w * 15.5 < u + w * 15.5 < 661 or not 192 < v - h * 15.5 < v + h * 15.5 < 729:
                continue
            rect(u - w * 15.5, v - h * 15.5, w * 31, h * 31, "#84e4ce" if ref in REFS else "#839caf", 3)
    for ref in REFS:
        a, b = pads[ref + ".1"], pads[ref + ".2"]
        u, v = xy(a[0], (a[1] + b[1]) / 2)
        rect(u - 28, v - 38, 56, 76, "#ecf3f4", 4)
        text(u, v + 5, ref, 16, ink, True, "middle")
    x, y = xy(55, 42)
    rect(x - 93, y - 155, 186, 310, "#264959", 6)
    text(x, y - 6, "K3", 34, "white", True, "middle")
    text(x, y + 26, "IM21GR", 19, "#c7e8ed", False, "middle")
    for pin in ("1", "8"):
        px, py = xy(*pads["K3." + pin][:2])
        text(px + (32 if pin == "1" else -32), py + 6, pin, 18, "white", True, "middle")
    text(*xy(42.15, 40.72), "C35", 16, "white", True, "middle")
    text(*xy(45, 43.4), "Q2", 17, "white", True, "middle")
    marks = [
        ("A", "R541.1", "Bank +"),
        ("B", "R543.2", "Bank −"),
        ("C", "K3.1", "Coil +"),
        ("D", "K3.8", "Coil −"),
    ]
    for i, (label, ref, role) in enumerate(marks):
        px, py = xy(*pads[ref][:2])
        s.append(f'<circle cx="{px:g}" cy="{py:g}" r="16" fill="#ffca79" stroke="{ink}" stroke-width="2"/>')
        text(px, py + 6, label, 17, ink, True, "middle")
        v = 277 + 44 * i
        text(710, v, label, 20, amber, True)
        text(764, v, ref, 20, ink, True)
        text(896, v, role)
        for j, value in enumerate(pads[ref][:2]):
            text(1182 + 152 * j, v, f"{value:.4f}", 20, ink, False, "end")
    text(710, 215, "Differential measurements", 24, green, True)
    for col, msg in [(1182, "X mm"), (1334, "Y mm")]:
        text(col, 215, msg, 18, green, True, "end")
    text(710, 475, "A − B    Whole bank, including both strings", 21, ink, True)
    text(710, 511, "C − D    K3 winding only", 21, ink, True)
    rect(701, 551, 669, 184, "#e9f4f1", 9)
    text(721, 592, "Fit all four 82 Ω parts", 25, green, True)
    text(721, 635, "R541 + R543     in parallel with     R544 + R545", 21, ink, True)
    text(721, 675, "Each column is 164 Ω. Together they give 82 Ω.", 20)
    text(721, 708, "R542 is a separate 1.50 kΩ part near the fuse.", 19)
    text(44, 800, "Before assembly", 25, green, True)
    text(44, 841, "Verify each loose part and retain its position.", 20)
    text(44, 875, "Use Vishay CRCW120682R0FKEAHP throughout.", 20)
    text(710, 800, "After reflow", 25, green, True)
    text(710, 841, "Inspect all eight joints. Check A to B at low bias.", 20)
    text(710, 875, "About 164 Ω suggests an open, 55 Ω a short.", 20)
    rect(44, 915, 1326, 55, "#ffefdc", 7)
    text(
        66,
        949,
        "Disconnect every source and verify discharge before attaching leads. Never measure resistance on a live board.",
        20,
        amber,
        True,
    )
    return "\n".join(s + ["</g></svg>"]) + "\n"


def check(save=False):
    relay = (
        (BASE / "c44/relays.svg")
        .read_text()
        .replace("C44", "C47B")
        .replace(
            "K3 pin 8 returns via R541 (82 Ω) to Q2. Never bypass R541.",
            "K3 pin 8 returns via both resistor strings to Q2. See probes.svg.",
        )
    )
    assert "R541" not in relay and "probes.svg" in relay
    for name, content in (("probes.svg", drawing()), ("relays.svg", relay)):
        if save:
            (ROOT / name).write_text(content)
        assert content == (ROOT / name).read_text()
