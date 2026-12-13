"""Viewed from the socket side with the rear edge uppermost."""

import json

from c09_mechanical import digits, pots, slides
from c10_controller import DEST, ROOT, mounts, outline


def draw():
    points = json.loads((DEST / "layout.json").read_text())["components"]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1336" height="764" viewBox="0 0 334 191"><rect width="334" height="191" fill="#101c29"/>'
    ]

    def text(x, y, caption, size=3.4, color="#f5f9fa"):
        out.append(
            f'<text x="{x}" y="{y}" text-anchor="middle" font-family="DejaVu Sans,sans-serif" font-weight="bold" font-size="{size}" fill="{color}">{caption}</text>'
        )

    def box(x, y, w, h, fill, stroke="none"):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1" fill="{fill}" stroke="{stroke}" stroke-width=".4"/>'
        )

    def circ(x, y, r, color):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    text(167, 8, "REAR   /   RCA JACKS", 3.2, "#abbdcb")
    out.append(
        '<polygon points="'
        + " ".join(f"{334 - x},{y + 10}" for x, y in outline)
        + '" fill="#155755" stroke="#49918a" stroke-width=".45"/>'
    )
    for i, (x, y) in enumerate(mounts, 1):
        circ(334 - x, y + 10, 3.3, "#498881")
        circ(334 - x, y + 10, 1.65, "#101c29")
    for x, y in pots:
        for off in (-2.5, 0, 2.5):
            circ(341 - x, y + 10 + off, 0.86, "#a8c5be")
        for off in (-4.4, 4.4):
            box(332.5 - x, y + 9 + off, 3, 2, "#a8c5be")
    for x, y in digits:
        for a in range(-2, 3):
            for b in [-7.62, 7.62]:
                circ(334 - x + a * 2.54, y + 10 + b, 0.8, "#a8c5be")
    for x, y, *_ in slides:
        box(329 - x, y + 8, 10, 4, "#498881")
    box(139.7, 49.5, 19.3, 53.2, "#101c29", "#c0d1cb")
    for a in range(20):
        for x in (141.76, 157):
            circ(x, 52 + a * 2.54, 0.92, "#ffc461" if x < 150 and a == 0 else "#9bafb8")
    box(144.7, 48, 9, 4, "#f6f7f8")
    text(149, 46, "USB ↑", 3.1)
    for i, t in enumerate(["A1", "SEED", "3"]):
        text(149.4, 71 + 6 * i, t, 3.8)
    for n, label, x, y, color in [
        (2, "DRY", 38, 53, "#fdb669"),
        (4, "DC", 187, 71, "#ff998b"),
        (5, "AUDIO", 113, 89, "#9cdef9"),
        (6, "RELAY", 102, 49, "#d6c3ff"),
    ]:
        p = points["J" + str(n)]
        a, b = 334 - p["x"], 10 + p["y"]
        w, h = ((n - 1) * 2.5, 0) if n < 5 else (0, (n - 1) * 2.5)
        out.append(
            f'<path d="M{x},{y - 1} L{a + w / 2},{b - h / 2}" stroke="{color}" stroke-width=".5" fill="none"/>'
        )
        box(a - 3, b - h - 3, w + 6, h + 6, color)
        for i in range(n):
            xx, yy = (a + 2.5 * i, b) if n < 5 else (a, b - 2.5 * i)
            if i:
                circ(xx, yy, 0.7, "#0d2130")
            else:
                out.append(f'<rect x="{xx - 1}" y="{yy - 1}" width="2" height="2" fill="#0d2130"/>')
        box(x - 14, y - 5, 28, 8, color)
        text(x, y + 0.1, f"J{n}  {label}", 3.1, "#102334")
    text(167, 132, "AFX–1000C    /    C10", 6)
    text(167, 140, "SOCKET SIDE   ·   LID FACE DOWN", 3, "#bcdfd8")
    text(167, 174, "Square pin = 1     /     Round holes = lid screws     /     USB faces the rear", 3.7)
    text(
        167,
        183,
        "J2  →  J_BYP1                J4  →  protected 5 V                J5  →  J_AUD1                J6  →  J_BP2",
        3.4,
        "#b7cbd9",
    )
    (ROOT / "underside.svg").write_text("\n".join(out + ["</svg>"]) + "\n")


if __name__ == "__main__":
    draw()
