"""A4 stencil review generated from the actual C48B top paste Gerbers."""

from zipfile import ZipFile

from c47_plug_card import AMBER, BLUE, GREEN, INK, PALE, sheet
from c48.fab import JOBS, flashes, openings


def drawing(out, report):
    s, text, line, rect, _ = sheet("C48B • Stencil artwork review")
    text(11, 14, "AFX–1000C    /    C48B     •     STENCIL REVIEW", 3.55, BLUE, True)
    text(199, 14, "QUOTE ONLY", 3.55, AMBER, True, "end")
    text(11, 26, "Check the cuts before ordering", 6.8, INK, True)
    text(11, 35, "Top view of the Gerbers. Dark shapes show open foil. Orange marks the four smallest", 3.45)
    text(11, 41, "area ratios on W. The drawings are enlarged for inspection. Do not use as artwork.", 3.45)
    for i, (board, ref, caption, note, scale) in enumerate(
        [
            ("W", "U1", "Power entry  /  RPW", "16 flashes form 12 cuts", 20),
            ("W", "U4", "Converter  /  DRC", "Four small tabs, two large windows", 14),
            ("P", "U1", "Display  /  LP5866", "40 contacts and four centre cuts", 8.6),
            ("P", "U15", "Touch  /  MPR121", "20 perimeter cuts, no centre paste", 13),
        ]
    ):
        name = JOBS[board].split("/")[-1]
        with ZipFile(out / (JOBS[board] + "-plots-REVIEW.zip")) as z:
            data = flashes(z.read(name + "-F_Paste.gbr").decode())
        shapes = [g for r, g in openings(data) if r == ref]
        assert len(shapes) == [12, 16, 44, 20][i]
        x, y = 11 + 96 * (i % 2), 49 + 76 * (i // 2)
        text(x, y + 3.3, f"{board}.{ref}    {caption}", 3.65, GREEN, True)
        rect(x, y + 7, 92, 56, PALE)
        cx = (min(g.bounds[0] for g in shapes) + max(g.bounds[2] for g in shapes)) / 2
        cy = (min(g.bounds[1] for g in shapes) + max(g.bounds[3] for g in shapes)) / 2
        for g in shapes:
            fill = AMBER if g.area / (0.12 * g.length) < 0.66 else INK
            xy = " ".join(
                f"{x + 46 + (a - cx) * scale:.3f},{y + 35 - (b - cy) * scale:.3f}"
                for a, b in g.simplify(0.001).exterior.coords
            )
            s.append(f'<polygon fill="{fill}" points="{xy}"/>')
        text(x + 46, y + 69, note, 3.35, INK, True, "middle")
    text(11, 207, "Minimum area ratio by foil thickness", 4.4, BLUE, True)
    text(11, 214, "Opening area divided by wall area. Values below 0.66 call for transfer review.", 3.5)
    for i, row in enumerate(
        [
            ("Board", "Top SMT", "Cuts", "100 µm", "120 µm", "125 µm"),
            *[
                (
                    name,
                    str(report[key]["smt"]),
                    str(report[key]["stencil_cuts"]),
                    *(
                        f"{report[key]['area_ratio_by_foil_um'][str(thick)]['minimum']:.3f}"
                        for thick in [100, 120, 125]
                    ),
                )
                for name, key in [("P   C48B", "P"), ("A   C47B", "A"), ("W  C45B S2", "W")]
            ],
        ]
    ):
        y = 223 + i * 8
        if i % 2 == 0:
            rect(11, y - 5.5, 188, 8, PALE)
        for j, value in enumerate(row):
            colour = AMBER if i == 3 and j >= 4 else INK
            text(
                [14, 78, 101, 132, 163, 194][j],
                y,
                value,
                3.5,
                colour,
                i == 0 or colour == AMBER,
                "end" if j else "start",
            )
    text(
        11, 259, "Request 100 µm for W as a starting point. Confirm paste volume at U4 and J1, transfer", 3.45
    )
    text(
        11,
        265,
        "on the four orange cuts, and inspection of hidden joints. TI illustrates 125 µm for U4.",
        3.45,
    )
    text(
        11,
        275,
        "Keep both shell slots on each side of W.J1 clear of paste. Hand solder all four tabs.",
        3.48,
        INK,
        True,
    )
    text(11, 286, "See c48/service.md    /    Nominal geometry only", 3.3, GREEN, True)
    text(199, 286, "ENGINEERING HOLD", 3.3, AMBER, True, "end")
    return "\n".join(s + ["</g></svg>"]) + "\n"
