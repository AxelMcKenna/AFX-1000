"""Plot the two deliberate pulse-train stresses. Values in ms, µC and mA."""

import math
from pathlib import Path

from recharge import BASE, CAP, FILTER, RAIL, TRIP, cycles


def render():
    lim = 456
    amp = lim - BASE
    width = CAP * RAIL / amp

    def x(t):
        return 86 + (t - 10) * 13

    def y(i):
        return 412 - (i - 145) * 3.35

    def peak(ms, gap):
        return BASE + amp * math.expm1(-ms / FILTER) / math.expm1(-(ms + gap) / FILTER)

    a, b = peak(3, 30), peak(width, 30)
    assert a > TRIP > b and abs(b - cycles(lim, BASE, RAIL, CAP, 0, 30, FILTER)[2]) < 1e-8
    dark, amber, teal = "#153148", "#a34519", "#006e68"
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 516" role="img" aria-labelledby="title desc">',
        '<title id="title">C37D S2 repeated charging pulses</title>',
        '<desc id="desc">At a 30 ms gap the imposed three millisecond pulse exceeds the earliest trip level. The shorter pulse carrying the full capacitor charge stays below it. These calculations assume no credit for discharge.</desc>',
        '<rect width="1050" height="516" fill="#fff"/>',
        f'<g font-family="DejaVu Sans, sans-serif" font-size="15" fill="{dark}">',
        '<text x="34" y="40" font-size="24" font-weight="bold">C37D S2  /  Repeated charging pulses</text>',
        '<text x="1014" y="38" text-anchor="end" fill="#954315" font-weight="bold">CALCULATED   ·   UNVERIFIED</text>',
        '<text x="34" y="71">456 mA peak   /   125.03 mA between pulses   /   24.67 ms filter   /   no credit for discharge</text>',
        '<text x="86" y="111" font-weight="bold">Steady peak at filter  (mA equivalent)</text>',
        f'<rect x="86" y="{y(188)}" width="650" height="{y(172) - y(188)}" fill="#f9ecdd"/>',
    ]
    for i in [150, 160, 172, 188, 200, 215, 230]:
        colour = "#ac7858" if i in (172, 188) else "#cbd6de"
        s.append(
            f'<path d="M86 {y(i)} h650" stroke="{colour}"/><text x="72" y="{y(i) + 5}" text-anchor="end">{i}</text>'
        )
    for gap in range(10, 61, 10):
        s.append(
            f'<path d="M{x(gap)} 122 V412" stroke="#7d8e9e" stroke-dasharray="3 5"/><text x="{x(gap)}" y="436" text-anchor="middle">{gap}</text>'
        )
    s.extend(
        [
            '<text x="410" y="469" text-anchor="middle" font-weight="bold">Time between end of pulse and next start  (ms)</text>',
            '<text x="714" y="300" text-anchor="end" fill="#80411c">172–188 mA trip window</text>',
            '<path d="M760 106 V450" stroke="#cbd6de"/>',
            '<text x="786" y="135" font-size="18" font-weight="bold">At a 30 ms gap</text>',
        ]
    )
    for ms, col, label, offset in (
        (3, amber, "Fixed 3 ms pulse", 174),
        (width, teal, "Full recharge pulse", 300),
    ):
        points = " ".join(f"{x(t / 10):.2f},{y(peak(ms, t / 10)):.2f}" for t in range(100, 601))
        s.append(f'<polyline fill="none" stroke="{col}" stroke-width="3.2" points="{points}"/>')
        s.append(
            f'<circle cx="{x(30)}" cy="{y(peak(ms, 30))}" r="6" fill="{col}" stroke="white" stroke-width="2"/>'
        )
        s.append(
            f'<g fill="{col}"><text x="786" y="{offset}" font-weight="bold">{label}</text><text x="786" y="{offset + 27}">{ms:.3f} ms   /   {amp * ms:.2f} µC</text><text x="786" y="{offset + 66}" font-size="28" font-weight="bold">{peak(ms, 30):.2f} mA</text></g>'
        )
    s.append(
        '<text x="34" y="500" font-size="14">Both curves impose fresh charge on every cycle. Actual current depends on discharge, load and the supply path.</text></g></svg>'
    )
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    target = Path(__file__).with_name("recharge.svg")
    if not __debug__ or target.read_text() != render():
        raise SystemExit("Recharge plot differs from the charge model")
