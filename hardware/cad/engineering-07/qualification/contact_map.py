"""Draw original and revised trial thermal contact rectangles from the audited coordinates."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def draw():
    original = json.loads((HERE / "fit.json").read_text())["thermal"]
    rows = json.loads((HERE / "receiving.json").read_text())["thermal"]
    trial = json.loads((HERE.parents[1] / "p06_contact_trial/power/audit.json").read_text())
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1220 900" width="1220" height="900">',
        '<rect width="1220" height="900" fill="#0d1721"/><g font-family="DejaVu Sans, sans-serif" fill="#f2f6fc">',
    ]

    def label(x, y, text, size=16, color="#edf3f7"):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{text}</text>')

    label(32, 43, "AFX–1000   /   P06 rear thermal contact options", 26)
    label(
        32,
        79,
        "Front coordinates in mm   ·   Local scales vary   ·   ±0.15 mm placement sweep   ·   Engineering review only",
        16,
    )
    label(32, 111, "Amber outline   Previous patch", 15, "#ffbf77")
    label(338, 111, "Green   Alternative patch", 15, "#75ecd2")
    label(625, 111, "Dashed   Swept area", 15)
    label(895, 111, "Cross   Device center", 15)
    for i, (ref, r) in enumerate(rows.items()):
        x, y = 32 + 597 * (i % 2), 133 + 144 * (i // 2)
        out.append(f'<rect x="{x}" y="{y}" width="560" height="132" rx="6" fill="#192938"/>')
        old = original[ref]["bounds_mm"]
        option = r["bore_clear_option"]
        a, b, c, d = option["bounds_mm"]
        swept = [a - 0.15, b - 0.15, c + 0.15, d + 0.15]
        cx, cy = trial["contacts"][ref]["center_mm"]
        l, t, u, v = trial["contacts"][ref]["window_mm"]
        l, t, u, v = min(l, cx), min(t, cy), max(u, cx), max(v, cy)
        scale = min(230 / (u - l), 105 / (v - t))

        def point(px, py):
            return x + 135 + (px - (l + u) / 2) * scale, y + 66 + (py - (t + v) / 2) * scale

        def rect(q, style):
            l1, t1, u1, v1 = q
            p, q = point(l1, t1)
            out.append(
                f'<rect x="{p:.2f}" y="{q:.2f}" width="{(u1 - l1) * scale:.2f}" height="{(v1 - t1) * scale:.2f}" {style}/>'
            )

        rect([a, b, c, d], 'fill="#297566" stroke="#75ecd2" stroke-width="1.5"')
        rect(old, 'fill="none" stroke="#ffbf77" stroke-width="2"')
        rect(swept, 'fill="none" stroke="#e8edf2" stroke-dasharray="3 3"')
        m, n = point(cx, cy)
        out.append(f'<path d="M{m - 6} {n}h12 M{m} {n - 6}v12" stroke="white" stroke-width="2"/>')
        label(x + 275, y + 30, ref, 19)
        label(x + 275, y + 56, " × ".join(map(str, option["size_mm"])) + " mm", 16, "#75ecd2")
        label(x + 275, y + 81, f"Bore margin   {option['bore_clearance_mm']:.3f} mm", 15)
        label(
            x + 275,
            y + 106,
            "Center covered throughout"
            if option["center_covered_at_all_offsets"]
            else "Center coverage incomplete",
            14,
            "#b6cad7",
        )
    label(
        32,
        882,
        "All ten sites need a heat path across the 5.1 mm sampled gap. Verify insulation, compression and load on hardware.",
        15,
        "#ffbf77",
    )
    return "\n".join(out + ["</g></svg>"]) + "\n"


if __name__ == "__main__":
    (HERE / "contacts.svg").write_text(draw())
