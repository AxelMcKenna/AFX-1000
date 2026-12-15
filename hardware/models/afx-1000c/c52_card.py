"""W assembly variant locator, projected from the placement list."""

from c47_plug_card import AMBER, GREEN, INK, sheet


def draw(rows):
    s, text, line, rect, _ = sheet("AFX-1000C • C52 identification")
    s[0] = s[0].replace("297mm", "104mm").replace("210 297", "210 104")
    text(9, 10, "AFX-1000C    /    C52 ON C51 S2", 3.6, GREEN, True)
    text(201, 10, "ENGINEERING HOLD", 3.4, AMBER, True, "end")
    text(9, 20, "R42 goes directly below R41", 5.6, INK, True)
    text(9, 27, "Component side   •   Power switch at top   •   Placement centres only")
    rect(9, 33, 94, 58, INK)
    rect(110, 33, 91, 58, INK)
    gold = "#ffda76"
    mint = "#a2eee1"
    for p in rows:
        ref, x, y = p["ref"], float(p["origin_x_mm"]), float(p["origin_y_mm"])
        color = gold if ref == "R42" else mint if ref == "R41" else "#7795a6"
        rect(9 + x - 0.46, 91 - y - 0.46, 0.92, 0.92, color)
        if ref not in ("R41", "R42", "U17", "C37", "R40"):
            continue
        px, py = 110 + 7 * (x - 26), 91 - 7 * y
        w, h = {"U17": (15, 14), "R40": (5, 14), "C37": (16, 7.5)}.get(ref, (14, 7))
        rect(px - w / 2, py - h / 2, w, h, color)
        if ref == "R40":
            s.append(f'<g transform="rotate(-90 {px} {py})">')
        text(px, py + 1.15, ref, 3.35, INK, True, "middle")
        if ref == "R40":
            s.append("</g>")
        if ref in ("R41", "R42"):
            text(px + 10, py + 1.25, "6.19 kΩ" if ref == "R42" else "12.6 kΩ", 3.7, color, True)
    line([(35, 91), (35, 82.71), (48, 82.71), (48, 91), (35, 91)], gold, 0.35)
    text(114, 39, "DETAIL    /    LOWER EDGE", 3.25, "white", True)
    text(
        9,
        99,
        "Use the A.R63 lot for R42. Label the assembly C52. Check both resistors before fitting.",
        3.38,
        GREEN,
        True,
    )
    return ("\n".join(s) + "</g></svg>\n").encode()
