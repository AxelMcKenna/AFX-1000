"""ES9292QPRO clearance study. The ES9291Q package is an unconfirmed proxy."""

from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "ES9292QPRO_TRIAL_ONLY_UNVERIFIED"
LIB = HERE / "Trial.pretty"
MOD = LIB / (NAME + ".kicad_mod")
# mm. Nominal pitch and EP from ES9291Q v0.3.1 Fig. 46 only.
PITCH, EP = 0.50, 5.30
# Proposed PCB dimensions. No dimension here is manufacturer-approved for ES9292QPRO.
WIDTH, HEEL_EDGE, TOE_EDGE = 0.25, 3.03, 3.85
GRID, WINDOW, DRILL, RING_OD = 1.36, 1.0, 0.30, 0.65


def pads():
    length = round(TOE_EDGE - HEEL_EDGE, 4)
    r = round((HEEL_EDGE + TOE_EDGE) / 2, 4)
    for i in range(48):
        edge, j = divmod(i, 12)
        a = (j - 5.5) * PITCH
        x, y = [(-r, a), (a, r), (r, -a), (-a, -r)][edge]
        w, h = (WIDTH, length) if edge % 2 else (length, WIDTH)
        yield i + 1, x, y, w, h
    yield 49, 0, 0, EP, EP


def windows():
    for i, j in product((-1.5, -0.5, 0.5, 1.5), repeat=2):
        yield round(i * GRID, 4), round(j * GRID, 4)


def via_sites():
    # Proposed board-level vias are intentionally absent from the library part.
    yield from product((-GRID, 0, GRID), repeat=2)


def module():
    lines = [
        f'(footprint "{NAME}" (version 20241229) (generator pcbnew) (layer "F.Cu")',
        '(descr "NOT FOR FABRICATION. ES9292QPRO pinout with assumed ES9291Q mechanics. Verify pitch, terminals, pad 49, mask and stencil.")',
        "(attr smd exclude_from_pos_files exclude_from_bom)",
        '(property "Reference" "REF**" (at 0 -5.1) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
        f'(property "Value" "{NAME}" (at 0 5) (layer "F.Fab") (effects (font (size 0.8 0.8))))',
        '(fp_text user "TRIAL ONLY" (at 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
        '(fp_rect (start -4.2 -4.2) (end 4.2 4.2) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_poly (pts (xy -4.04 -3.94) (xy -3.44 -3.94) (xy -4.04 -3.34)) (stroke (width 0.10) (type solid)) (fill solid) (layer "F.SilkS"))',
    ]
    corners = [(-3.5, -2.5), (-2.5, -3.5), (3.5, -3.5), (3.5, 3.5), (-3.5, 3.5)]
    for (x, y), (a, b) in zip(corners, corners[1:] + corners[:1]):
        lines.append(
            f'(fp_line (start {x} {y}) (end {a} {b}) (stroke (width 0.10) (type solid)) (layer "F.Fab"))'
        )
    for n, x, y, w, h in pads():
        geometry = f"(at {x} {y}) (size {w} {h})"
        if n == 49:
            lines.append(
                f'(pad "49" smd rect {geometry} (property pad_prop_heatsink) (layers "F.Cu" "F.Mask") (zone_connect 2))'
            )
        else:
            lines.append(
                f'(pad "{n}" smd roundrect {geometry} (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.2))'
            )
    for x, y in windows():
        lines.append(f'(pad "" smd rect (at {x} {y}) (size {WINDOW} {WINDOW}) (layers "F.Paste"))')
    return "\n".join(lines + [")", ""])


if __name__ == "__main__":
    LIB.mkdir(exist_ok=True)
    MOD.write_text(module())
