"""Matched illustrative cold-start traces. All times measured from first slew."""

import numpy as np


def chart(records, trace):
    ink, direct, shared = "#113948", "#bc4c18", "#006e72"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 450" width="1000" height="450">',
        "<title>Cold starts with direct feed and shared enable, two simulated cases</title>",
        '<rect width="1000" height="450" fill="#ffffff"/><g font-family="DejaVu Sans, sans-serif">',
    ]

    def text(x, y, s, size=14, color=ink, anchor="start", weight=400):
        svg.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>'
        )

    def line(x, y, xx, yy, color="#d6dfe1", width=1):
        svg.append(f'<path d="M{x:.1f} {y:.1f} L{xx:.1f} {yy:.1f}" stroke="{color}" stroke-width="{width}"/>')

    text(32, 37, "C53   /   Processor power at startup", 23, ink, weight=700)
    for x, label, color in [(588, "Direct feed", direct), (764, "Shared enable", shared)]:
        line(x, 30, x + 30, 30, color, 4)
        text(x + 39, 35, label, 15, color, weight=700)
    for idx, (fold, key, title, subtitle, xt, yt, threshold) in enumerate(
        [
            (
                "0.4",
                "star",
                "Supply at the main switch",
                "40% early current   /   STAR5 (V)",
                [0, 5, 10, 15, 20],
                [0, 1, 2, 3, 4, 5],
                1.9,
            ),
            (
                "0.6",
                "seed",
                "Voltage at the processor",
                "60% early current   /   VIN (V), enlarged",
                [18, 19, 20, 21, 22],
                [3.4, 3.6, 3.8, 4, 4.2, 4.4, 4.6],
                4,
            ),
        ]
    ):
        x0 = 72 + 493 * idx

        def x(v):
            return x0 + (v - xt[0]) * 405 / (xt[-1] - xt[0])

        def y(v):
            return 345 - (v - yt[0]) * 211 / (yt[-1] - yt[0])

        text(x0, 83, title, 19, weight=700)
        text(x0, 107, subtitle, 14)
        for t in yt:
            line(x0, y(t), x0 + 405, y(t))
            text(x0 - 10, y(t) + 5, f"{t:g}", anchor="end")
        for t in xt:
            line(x(t), 345, x(t), 350, ink)
            text(x(t), 369, t, anchor="middle")
        svg.append(
            f'<path d="M{x0} {y(threshold)} h405" stroke="#5a6e75" stroke-width="1.5" stroke-dasharray="4 3"/>'
        )
        for m, color in [("3", shared), ("0", direct)]:
            (r,) = [
                r
                for r in records
                if [
                    r[k]
                    for k in (
                        "mode",
                        "enable",
                        "knee",
                        "top",
                        "ramp",
                        "bus",
                        "regCap",
                        "fold",
                        "wind",
                        "wait",
                        "corner",
                    )
                ]
                == [m, "4.05", "1.7", "4.55", "21", "408", "108", fold, "2000", "0", "1"]
            ]
            assert r["status"] == ("clear" if m == "3" else "dip" if idx else "timeout")
            t, v = np.array([(float(a["ms"]), float(a[key])) for a in trace(r["id"])]).T
            assert t[-1] > xt[-1]
            times = np.linspace(xt[0], xt[-1], 501)
            values = np.interp(times, t, v, left=0)
            pts = " ".join(
                f"{a:.1f},{b:.1f}"
                for a, b, val in zip(x(times), y(values), values, strict=True)
                if val >= yt[0]
            )
            svg.append(
                f'<polyline points="{pts}" stroke="{color}" fill="none" stroke-width="3.3" stroke-linejoin="round"/>'
            )
        text(x0 + 202, 396, "Time from start of ramp (ms)", 14, anchor="middle")
    text(
        32,
        434,
        "Simulated cold starts   /   Dashed lines mark 1.90 V at the main switch and 4.00 V at the processor.",
        14,
    )
    return "\n".join(svg + ["</g></svg>"]) + "\n"
