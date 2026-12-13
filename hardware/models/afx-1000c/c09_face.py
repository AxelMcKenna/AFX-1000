"""1:1 face graphics and assembly illustration share the enclosure coordinates."""

import csv
import json
import math

from c09_mechanical import (
    ANCHOR,
    BEATS,
    CAP_TEXT,
    LIMIT,
    OUT,
    PEG,
    angles,
    digits,
    keys,
    labels,
    leds,
    potnames,
    pots,
    radial,
    screws,
    slides,
)


def draw(preview):
    out = OUT
    base = "#141b22"
    panel = "#212a33"
    text = "#edf3ef"
    accent = "#ff9545"
    mint = "#76e4cc"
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
            f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Liberation Sans" font-size="{z}" fill="{c}" font-weight="bold" letter-spacing=".12">{s}</text>'
        )

    rect(0, 0, 334, 157, base, 5)
    for x, y, w, h in [
        (5, 10, 126, 34),
        (133, 10, 51, 30),
        (189, 10, 21, 34),
        (5, 45, 178, 54),
        (5, 100, 178, 49),
        (286, 28, 43, 86),
        (271, 6, 57, 20),
    ]:
        rect(x, y, w, h, panel, 2)

    # Mark the four playable groups and keep the switch legends clear of the lever.
    def heading(x, y, name, size, colour):
        rect(x, y - size * 0.82, 1.1, size * 0.88, colour, 0.21)
        svg.append(
            f'<text x="{x + 2.9}" y="{y}" font-family="Liberation Sans" font-weight="bold" font-size="{size}" letter-spacing=".22" fill="{text}">{name}</text>'
        )

    heading(14, 7.5, "AFX–1000C", 5, accent)
    t(80, 7, "STEREO EFFECTS    /    C09", 2.7, mint)
    t(158, 8, "BPM", 2.8, accent)
    heading(230.5, 16, "SCENE FX", 4.3, accent)
    heading(28, 53, "ISOLATE FX", 3.7, mint)
    heading(9, 105.7, "X-PAD", 3.3, mint)
    heading(294, 107, "RELEASE FX", 3.5, accent)
    rect(28, 15.4, 67, 8, "#0c1117", 1)
    rect(28, 29.4, 67, 8, "#0c1117", 1)
    # The last meter cell is 0 dBFS. One step = 2 dB.
    for index in (1, 4, 7, 10, 13, 16, 19):
        x = 31 + 3.2 * index
        t(x, 27.4, str(2 * (index - 19)).replace("-", "−"), 2.5, accent if index >= 16 else text)
    t(61, 13.7, "IN    /    dBFS", 2.4, mint)
    t(61, 41.8, "OUT    /    dBFS", 2.4, mint)
    for y in [15.4, 29.4]:
        rect(81.2, y, 13.6, 8, "#422a20", 1)
    if preview:
        svg.append('<g id="tempo">')
        t(158, 31, "128", 17, accent)
        svg.append("</g>")
    else:
        for x, y in digits:
            rect(x - 6.6, y - 9.75, 13.2, 19.5, "white")
    for i, a in enumerate(angles):
        pts = [radial(a + j, r) for r, js in [(30, range(-12, 13)), (56, range(12, -13, -1))] for j in js]
        svg.append('<polygon fill="#27313a" points="' + " ".join(f"{x},{y}" for x, y in pts) + '"/>')
        x, y = radial(a + 2 if i == 0 else a, 52.4 if i == 0 else 53.0)
        svg.append(f'<g transform="rotate({a + 90 if i < 5 else a - 90} {x} {y})">')
        t(x, y + 0.9, labels[19 + i], 2.65, accent if i < 5 else mint)
        svg.append("</g>")
    for i, ((x, y), name) in enumerate(zip(pots, potnames)):
        r = 14.8 if 2 <= i <= 5 else 9.8
        t(102.8 if i == 1 else x, y + r + 4.15, name, 2.78)
        # Omit tick marks next to the tempo keys and mode legends.

        for j in range(-7, 8):
            if (i == 1 and j > 4) or (2 <= i <= 4 and 1 <= abs(j) <= 3):
                continue
            a = math.radians(19 * j)
            circ(
                x + (r + 1.8) * math.sin(a),
                y - (r + 1.8) * math.cos(a),
                0.62 if j == 0 else 0.36,
                accent if j == 0 else "#80909a",
            )
        if preview:
            if i == 5:
                svg.append('<g id="depthDial">')
            circ(x, y + 0.55, r + 0.75, "#090f13")
            circ(x, y, r, "url(#cap)")
            circ(x, y, r - 1.35, "#303b46")
            rect(x - 0.55, y - r + 0.45, 1.1, r * 0.59, accent, 0.38)
            if i == 5:
                svg.append("</g>")
        else:
            circ(x, y, 4.15, "white")
    for i, ((x, y), name) in enumerate(zip(keys, labels)):
        if preview:
            svg.append(f'<g id="key{i}" aria-label="{name}">')
            circ(x, y + 0.4, 5.94, "#090f13")
            circ(x, y, 5.5, "url(#pad)" if i >= 13 else "url(#cap)")
            if CAP_TEXT[i]:
                t(x, y + 1, CAP_TEXT[i], 2.9, base if i >= 13 else text)
            svg.append("</g>")
        else:
            circ(x, y, 2.75, "white")
        if i >= 19:
            continue
        if i in (3, 4):
            t(x, 30.6, name, 3.65, mint)
        elif i == 2:
            t(x - 9.1, y + 0.9, name, 2.35)
        elif i in (7, 8, 9, 10):
            t(x, y + 8.7, name, 2.42)
        else:
            if i == 12:
                t(x + 9.9, y + 1, name, 2.25, mint)
            elif i == 0:
                t(123, 26.5, "QUANT", 2.33)
            else:
                t(x, y + 8.8, name, 2.48, mint if 11 <= i <= 18 else text)
    for i, (x, y) in leds.items():
        if preview:
            on = i in [1, 10, 14, 17, 20, 21, 65, 93, 94] or 25 <= i < 40 or 45 <= i < 57
            circ(x, y, 1.87, "#080d10")
            svg.append(f'<g id="lamp{i}">')
            circ(x, y, 1.5, accent if on else "#5f3d2b")
            if on:
                circ(x - 0.24, y - 0.24, 0.83, "#ffdb95")
            svg.append("</g>")
        else:
            circ(x, y, 1.625, "white")
    for (x, y, _, _, w, h), name in zip(slides, ["PRESET", "RANGE", "BYPASS", "RELEASE"]):
        t(x, y - 4.2, name, 2.42, mint)
        rect(x - w / 2, y - h / 2, w, h, "#060b11" if preview else "white", 0.3)
        if preview:
            rect(x - 1, y - 1.3, 2, 2.6, text, 0.2)
    for x, s in [(281, "DEF   USER"), (301, "HI     LO"), (321, "DRY   FX")]:
        t(x, 21.5, s, 2.14)
    t(309, 47.8, "SPIN · ECHO · VINYL", 2.48)
    t(165, 147.7, "0.7 s   MUTE", 2.18, accent)
    t(153.7, 103.8, "0.7 s   CLEAR", 2.18, accent)
    rect(71, 126.5, 76, 17, "#0a1014", 1.4)
    for i in range(8):
        x = 77.5 + 9 * i
        rect(x - 4, 128.5, 8, 13, "#364850", 0.6)
        t(x, 136, BEATS[i], 2.68, text)
    t(109, 147.3, "ROLL    /    BEATS", 2.36, mint)
    t(244, 144, "SUB PARAMETERS", 2.65, mint)
    for x, y, r in [(292, 78, 5.05), (*ANCHOR, 2.6)] + [
        (292 + 25.5 * math.cos(math.radians(a)), 78 + 25.5 * math.sin(math.radians(a)), 2.5)
        for a in [-39, 39]
    ]:
        circ(x, y, r, "#65727d" if preview else "white")
    if preview:
        x, y = 292 + PEG * math.cos(math.radians(LIMIT)), 78 - PEG * math.sin(math.radians(LIMIT))
        svg.append(
            f'<g id="lever" transform="translate(292,78) rotate(-{LIMIT})"><path d="M0,-8 L25.5,-6 V6 L0,8Z" fill="#ed732b"/><circle r="8" fill="#ff9545"/><circle cx="25.5" r="6" fill="#ffac63"/><circle cx="{PEG}" r="2.6" fill="#b84418"/></g>'
            f'<g id="band" stroke="#080e15" stroke-width="0.9" pointer-events="none" data-radius="{PEG}">'
        )
        for side in (-1, 1):
            svg.append(
                f'<line x1="{ANCHOR[0] + side * 2.35}" y1="{ANCHOR[1]}" x2="{x + side * 2.35}" y2="{y}"/>'
            )
        svg.append("</g>")
    for x, y in screws:
        circ(x, y, 2.7 if preview else 1.7, "#36414a" if preview else "white")
        if preview:
            rect(x - 1.6, y - 0.25, 3.2, 0.5, base)
    if not preview:
        # A narrow offcut of the same adhesive sheet supplies the numbered caps.
        sheet = ['<svg xmlns="http://www.w3.org/2000/svg" width="121mm" height="37mm" viewBox="0 0 121 37">']
        for i, name in enumerate(CAP_TEXT):
            x, y = 6.5 + 12 * (i % 10), 6.5 + 12 * (i // 10)
            bg, fg = (text, base) if i >= 13 else (panel, text)
            sheet.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{bg}" stroke="#8899a4" stroke-width=".15"/>')
            if name:
                sheet.append(
                    f'<text x="{x}" y="{y + 1}" text-anchor="middle" font-family="Liberation Sans" font-weight="bold" font-size="2.9" fill="{fg}">{name}</text>'
                )
        (out / "caps.svg").write_text("\n".join(sheet + ["</svg>"]) + "\n")
    svg.append("</svg>")
    (out / ("assembly.svg" if preview else "legends.svg")).write_text("\n".join(svg) + "\n")


def coupon():
    # Same upper-left origin as fit() in chassis.scad. The two sample
    # switches use the pitch of the closest pair on the finished panel.
    openings = [
        (8, 31, 2.75),
        (8 + keys[4][0] - keys[3][0], 31, 2.75),
        (51, 31, 5.05),
        (ANCHOR[0] - 241, ANCHOR[1] - 47, 2.6),
    ]
    openings.extend(
        (51 + 25.5 * math.cos(math.radians(a)), 31 + 25.5 * math.sin(math.radians(a)), 2.5) for a in (-39, 39)
    )
    face = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="88mm" height="55mm" viewBox="0 0 88 55">',
        '<rect width="88" height="55" fill="#141b22"/>',
        '<rect x="1.25" y="1.25" width="85.5" height="52.5" rx="2" fill="none" stroke="#506272" stroke-width=".22"/>',
        '<g font-family="Liberation Sans" font-weight="bold" fill="white">',
        '<text x="4" y="8" font-size="3.9">AFX–1000C</text>',
        '<text x="4" y="13" font-size="2.6" fill="#76e4cc">C09   /   FIT CHECK</text>',
        '<text x="4" y="22" font-size="2.4">NUDGE</text>',
        '<text x="8" y="41" text-anchor="middle" font-size="4">−</text>',
        '<text x="21" y="41" text-anchor="middle" font-size="4">+</text>',
        '<text x="51" y="44" text-anchor="middle" font-size="2.7" fill="#ff9545">RELEASE FX</text>',
        '<text x="4" y="50" font-size="2.25" fill="#76e4cc">13 mm PITCH</text></g>',
    ]
    face.extend(f'<circle cx="{x}" cy="{y}" r="{r}" fill="white"/>' for x, y, r in openings)
    (OUT / "fit.svg").write_text("\n".join(face + ["</svg>"]) + "\n")


if __name__ == "__main__":
    coupon()
    draw(True)
    draw(False)
    with (OUT.parent / "panel.csv").open() as f:
        channels = [r for r in csv.DictReader(f) if r["function"] == "LED"]
    page = (OUT.parent / "viewer.template.html").read_text()
    page = (
        page.replace("@LIMIT@", str(LIMIT))
        .replace("@PANEL@", (OUT / "assembly.svg").read_text())
        .replace("@CHANNELS@", json.dumps(channels, separators=(",", ":")))
    )
    (OUT.parent / "viewer.html").write_text(page)
