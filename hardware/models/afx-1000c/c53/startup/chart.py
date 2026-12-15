"""Foldback exit ranges on a common time axis."""


def chart(summary):
    doc = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="530" viewBox="0 0 1100 530" role="img" aria-label="Time to 1.9 volts in the simulated 40 percent foldback cases">',
        '<rect width="1100" height="530" rx="15" fill="#111d2b"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#e8f1fa">',
    ]

    def label(x, y, s, size=15, fill="#d0deef", weight=400, align="start"):
        doc.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{align}">{s}</text>'
        )

    def x(ms):
        return 274 + ms * 5.1

    label(35, 43, "How long does the first 1.9 V take?", 26, "#ffffff", 700)
    label(35, 72, "C53 Home  /  simulated at a 901 mA ceiling  /  elapsed time from the start of slew", 16)
    label(35, 115, "Full load at", 15, "#a1bbcf", 700)
    label(35, 136, "Seed / others", 13)
    label(178, 115, "Ramp", 15, "#a1bbcf", 700)
    label(915, 115, "Exit time", 15, "#a1bbcf", 700)
    for ms in range(0, 121, 20):
        doc.append(f'<path d="M{x(ms)} 137v325" stroke="#34485f"/>')
        label(x(ms), 126, str(ms), 13, align="middle")
    line = x(67.98)
    doc.append(f'<path d="M{line} 137v325" stroke="#ffa06e" stroke-width="2" stroke-dasharray="5 5"/>')
    label(line, 102, "67.98 ms left for REG5", 14, "#ffb28c", 600, "middle")
    for n, row in enumerate(summary[:8]):
        y = 164 + n * 40
        lo, hi = row["earliest_ms"], row["latest_ms"]
        if n % 2 == 0:
            label(35, y + 23, f"{row['seed_knee_V']:.1f} / {row['other_knee_V']:.1f} V", 16, "white", 600)
        else:
            doc.append(f'<path d="M32 {y + 18}h1034" stroke="#2d4155"/>')
        label(178, y + 5, row["slew"])
        if hi < 0:
            label(292, y + 5, "Load exceeds available current", 15, "#ffae9f")
            label(915, y + 5, "Stalled", 15, "#ffae9f", 600)
            continue
        color = "#68e3ca" if row["screen"] == "crossed" else "#ffbd70"
        doc.append(
            f'<path d="M{x(lo)} {y}H{x(hi)}" stroke="{color}" stroke-width="8" stroke-linecap="round"/>'
        )
        label(
            915,
            y + 5,
            (f"{lo:.2f}–{hi:.2f}" if round(lo, 2) != round(hi, 2) else f"{lo:.2f}") + " ms",
            15,
            color,
            600,
        )
    label(
        35,
        498,
        "The 110 ms REG5 deadline includes 42.02 ms before slew. Reaching 1.9 V is only the first step.",
        16,
    )
    return "\n".join(doc + ["</g></svg>", ""])
