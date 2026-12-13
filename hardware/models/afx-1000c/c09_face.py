"""1:1 face graphics and assembly illustration share the enclosure coordinates."""

import csv
import json
import math

from c09_mechanical import OUT, angles, digits, keys, labels, leds, potnames, pots, radial, screws, slides


def draw(preview):
    out = OUT
    base = "#141b22"
    panel = "#212a33"
    text = "#edf3ef"
    accent = "#ff9545"
    mint = "#55d7b6"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="334mm" height="157mm" viewBox="0 0 334 157">',
        '<defs><linearGradient id="cap" x2=".1" y2="1"><stop stop-color="#566571"/><stop offset="1" stop-color="#1d262f"/></linearGradient><linearGradient id="pad" x2=".2" y2="1"><stop stop-color="#f6f3ea"/><stop offset="1" stop-color="#a7b6bc"/></linearGradient></defs>',
    ]

    def rect(x, y, w, h, c, r=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')

    def circ(x, y, r, c):
        svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

    def t(x, y, s, z=2.45, c=text):
        svg.append(
            f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Liberation Sans" font-size="{z}" fill="{c}" font-weight="bold" letter-spacing=".17">{s}</text>'
        )

    rect(0, 0, 334, 157, base, 5)
    for x, y, w, h in [
        (5, 10, 126, 34),
        (133, 10, 51, 30),
        (190, 10, 20, 34),
        (5, 45, 178, 54),
        (5, 100, 178, 47),
        (283, 30, 46, 84),
        (271, 6, 57, 20),
    ]:
        rect(x, y, w, h, panel, 2)
    t(36, 7.3, "A F X – 1 0 0 0 C", 4.1)
    t(91, 7.1, "STEREO EFFECTS     /     C09", 2.5, mint)
    t(158, 8, "BPM", 2.6, accent)
    t(244, 14, "SCENE FX", 4)
    t(41, 52, "ISOLATE FX", 3.2)
    t(19, 105, "X-PAD", 2.65, mint)
    t(61, 14, "IN", 2.25, mint)
    t(61, 29, "OUT", 2.25, mint)
    rect(28, 15.4, 67, 8, "#0c1117", 1)
    rect(28, 29.4, 67, 8, "#0c1117", 1)
    if preview:
        svg.append('<g id="tempo">')
        t(158, 31, "128", 17, accent)
        svg.append("</g>")
    else:
        for x, y in digits:
            rect(x - 6.6, y - 9.75, 13.2, 19.5, "white")
    for i, a in enumerate(angles):
        pts = [radial(a + j, r) for r, js in [(30, range(-12, 13)), (54, range(12, -13, -1))] for j in js]
        svg.append('<polygon fill="#27313a" points="' + " ".join(f"{x},{y}" for x, y in pts) + '"/>')
        x, y = radial(a, 52.0)
        svg.append(f'<g transform="rotate({a + 90 if i < 5 else a - 90} {x} {y})">')
        t(x, y + 0.9, labels[19 + i], 2.07, accent if i < 5 else mint)
        svg.append("</g>")
    for i, ((x, y), name) in enumerate(zip(pots, potnames)):
        r = 14.8 if 2 <= i <= 5 else 9.8
        t(x, y + r + 4.15, name, 2.52)
        for j in range(-7, 8):
            a = math.radians(19 * j)
            circ(
                x + (r + 1.8) * math.sin(a),
                y - (r + 1.8) * math.cos(a),
                0.5 if j == 0 else 0.32,
                accent if j == 0 else "#80909a",
            )
        if preview:
            circ(x, y + 0.55, r + 0.75, "#090f13")
            circ(x, y, r, "url(#cap)")
            circ(x, y, r - 1.35, "#303b46")
            rect(x - 0.55, y - r + 0.45, 1.1, r * 0.59, accent, 0.38)
        else:
            circ(x, y, 4.15, "white")
    for i, ((x, y), name) in enumerate(zip(keys, labels)):
        if preview:
            svg.append(f'<g id="key{i}" aria-label="{name}">')
            circ(x, y + 0.4, 5.94, "#090f13")
            circ(x, y, 5.5, "url(#pad)" if i >= 13 else "url(#cap)")
            if i >= 19:
                t(x, y + 0.96, f"{i - 18:02}", 2.7, base)
            svg.append("</g>")
        else:
            circ(x, y, 2.75, "white")
        if i >= 19:
            continue
        if i in (3, 4):
            t(x, 30.6, name, 3.5, mint)
        elif i == 2:
            t(x - 8.9, y + 0.9, name, 2.2)
        elif i in (7, 8, 9, 10):
            t(x, y + 8.5, name, 2.25)
        else:
            t(x, y + 8.6, name, 2.15, mint if 11 <= i <= 18 else text)
    for i, (x, y) in leds.items():
        if preview:
            on = i in [1, 10, 14, 17, 20, 21, 65, 94] or 25 <= i < 40 or 45 <= i < 57
            circ(x, y, 1.87, "#080d10")
            svg.append(f'<g id="lamp{i}">')
            circ(x, y, 1.5, accent if on else "#5f3d2b")
            if on:
                circ(x - 0.24, y - 0.24, 0.83, "#ffdb95")
            svg.append("</g>")
        else:
            circ(x, y, 1.625, "white")
    for (x, y, _, _, w, h), name in zip(slides, ["PRESET", "RANGE", "BYPASS", "RELEASE"]):
        t(x, y - 4.7, name, 2.2, mint)
        rect(x - w / 2, y - h / 2, w, h, "#060b11" if preview else "white", 0.3)
        if preview:
            rect(x - 1, y - 1.3, 2, 2.6, text, 0.2)
    for x, s in [(281, "DEF   USER"), (301, "HI     LO"), (321, "DRY   FX")]:
        t(x, 21, s, 1.85)
    t(312, 48, "SPIN   ECHO   VINYL", 1.86)
    rect(71, 126.5, 76, 17, "#0a1014", 1.4)
    for i in range(8):
        x = 77.5 + 9 * i
        rect(x - 4, 128.5, 8, 13, "#364850", 0.6)
        t(x, 136, str(i + 1), 2.7, mint)
    t(306, 106, "RELEASE FX", 3, accent)
    t(244, 144, "SUB PARAMETERS", 2.45, mint)
    for x, y, r in [(292, 78, 5.05), (308, 53, 1.9)] + [
        (292 + 25.5 * math.cos(math.radians(a)), 78 + 25.5 * math.sin(math.radians(a)), 2.5)
        for a in [-39, 39]
    ]:
        circ(x, y, r, "#65727d" if preview else "white")
    if preview:
        svg.append(
            '<g id="lever" transform="translate(292,78) rotate(-20)"><rect x="0" y="-5.5" width="26" height="11" fill="#a84419"/><circle r="8" fill="#ff9545"/><circle cx="25.5" r="6" fill="#ff9545"/></g>'
        )
    for x, y in screws:
        circ(x, y, 2.7 if preview else 1.7, "#36414a" if preview else "white")
        if preview:
            rect(x - 1.6, y - 0.25, 3.2, 0.5, base)
    svg.append("</svg>")
    (out / ("assembly.svg" if preview else "legends.svg")).write_text("\n".join(svg) + "\n")


if __name__ == "__main__":
    draw(True)
    draw(False)
    with (OUT.parent / "panel.csv").open() as f:
        channels = [r for r in csv.DictReader(f) if r["function"] == "LED"]
    page = (OUT.parent / "viewer.template.html").read_text()
    page = page.replace("@PANEL@", (OUT / "assembly.svg").read_text()).replace(
        "@CHANNELS@", json.dumps(channels, separators=(",", ":"))
    )
    (OUT.parent / "viewer.html").write_text(page)
