"""Draw three diagnostic waveforms for identical load and capacitance parameters."""

import csv
import subprocess


def chart(exe):
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="480" viewBox="0 0 1050 480">',
        "<title>Modelled regulator start under the same heavy load</title>",
        '<rect width="1050" height="480" fill="#10212b"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#e7f3f5">',
    ]

    def label(x, y, s, size=14, color="#e7f3f5", anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-size="{size}">{s}</text>'
        )

    def line(x, y, right, color="#35505a", dash=""):
        out.append(f'<path d="M{x} {y} H{right}" stroke="{color}" {dash}/>')

    label(30, 37, "C52  /  What happens when the regulator starts?", 24)
    label(
        30,
        66,
        "4.55 V supply target     ·     58.46 ms ramp     ·     901 mA load allocation     ·     376 µF bus     ·     108 µF regulator bank",
        15,
        "#b3cbd2",
    )
    label(
        30,
        94,
        "Modeled voltages in V against milliseconds after U4 begins charging. Each panel has its own scales.",
        14,
        "#b3cbd2",
    )
    for col, (ident, title, signal, threshold, lower, upper, span, note) in enumerate(
        [
            (2379, "Direct start at 1.90 V", "star_V", 1.8, 1.76, 1.94, 0.18, "Input leaves operating range"),
            (25419, "4.20 V supervisor", "vana_V", 4.2, 3.65, 4.45, 6, "Sense falls through reset"),
            (36939, "Wide window at 4.05 V", "vana_V", 3.4, 3.2, 4.4, 10, "Sense stays above 3.40 V"),
        ]
    ):
        data = subprocess.check_output([exe, "0.25", str(ident)], text=True)
        rows = list(csv.DictReader(data.splitlines()))
        start = next(float(r["ms_from_slew"]) for r in rows if float(r["u4_mA"]) > 0)
        left = 75 + col * 344
        label(left, 143, title, 17)

        def y(v):
            return round(333 - 162 * (v - lower) / (upper - lower), 2)

        for value in [lower, upper, threshold]:
            color = "#ffc16c" if value == threshold else "#9ab3bc"
            label(left - 10, y(value) + 5, f"{value:.2f}", 13, color, "end")
            line(left, y(value), left + 259, color, 'stroke-dasharray="5 4"' if value == threshold else "")
        pts = []
        for r in rows:
            t = float(r["ms_from_slew"]) - start
            if 0 <= t <= span:
                pts.append((round(left + 259 * t / span, 2), y(float(r[signal]))))
        # Preserve both extrema in each horizontal pixel column.
        keep = set()
        for x in range(left, left + 260):
            here = [i for i, (px, _) in enumerate(pts) if int(px) == x]
            if here:
                keep.update(
                    [
                        here[0],
                        here[-1],
                        min(here, key=lambda i: pts[i][1]),
                        max(here, key=lambda i: pts[i][1]),
                    ]
                )
        poly = " ".join(f"{pts[i][0]},{pts[i][1]}" for i in sorted(keep))
        out.append(f'<polyline points="{poly}" stroke="#74e4c4" fill="none" stroke-width="2.8"/>')
        for j in range(4):
            label(left + 259 * j / 3, 356, f"{span * j / 3:.2f}", 12, "#b3cbd2", "middle")
        label(left, 389, "U4 input" if not col else "Filtered supply", 15, "#74e4c4")
        label(left, 413, note, 15)
    label(
        30,
        456,
        "SIMULATION ONLY    /    The two delayed starts are hypothetical. Traces continue through the supervisor crossing to show the dip.",
        13,
        "#ffc16c",
    )
    return "\n".join(out + ["</g></svg>", ""])
