"""Check the C37C S2 power Gerbers against the routed C36 board, KiCad 9 metric format."""

import re
from zipfile import ZipFile

from shapely.geometry import Polygon, box
from shapely.ops import unary_union


def ground(plot):
    # KiCad's only regions here are the seven filled ground polygons.
    regions = re.findall(r"G36\*\n(.*?)G37\*", plot, re.S)
    assert len(regions) == 7 and "%TO.N,/GND*%\nG36*" in plot
    polygons = []
    for region in regions:
        points = []
        for line in region.splitlines():
            if line == "G01*":
                continue
            x, y, operation = re.fullmatch(r"X(\d+)Y(\d+)D0([12])\*", line).groups()
            assert operation == ("1" if points else "2")
            points.append((int(x) / 1e6, int(y) / 1e6))
        # KiCad joins holes to the outside with zero-width cuts.
        polygons.append(Polygon(points).buffer(0))
    return unary_union(polygons), re.sub(r"G36\*\n.*?G37\*", "", plot, flags=re.S)


def revised(plot, copper):
    """Apply only the expected R39 edits to the older front layer."""
    moves = {
        "1.270000X1.930000": "1.020000X1.270000",
        "X44985000Y16800000D03": "X45240000Y16800000D03",
        "X47015000Y16800000D03": "X46760000Y16800000D03",
    }
    if copper:
        moves.update(
            {
                "X47015000Y16800000D02": "X46760000Y16800000D02",
                "X44700000Y18800000D01": "X44960000Y19060000D01",
                "X44700000Y18800000D02": "X44960000Y19060000D02",
                "X44700000Y16800000D01": "X44960000Y16800000D01",
            }
        )
    for old, new in moves.items():
        assert plot.count(old) == 1, old
        plot = plot.replace(old, new)
    return plot


def hand_solder_slots(plot):
    """Remove exactly the old J1 tab flashes, then close the D-code gap."""
    for token in (
        "%ADD35O,1.100000X1.700000*%\n",
        "D35*\nX27820000Y51600000D03*\nX27820000Y55400000D03*\n"
        "X19180000Y51600000D03*\nX19180000Y55400000D03*\n",
    ):
        assert plot.count(token) == 1
        plot = plot.replace(token, "")

    def renumber(match):
        code = int(match[2])
        assert code != 35
        return match[1] + str(code - 1) if code > 35 else match[0]

    return re.sub(r"(?m)^(%ADD|D)(\d+)", renumber, plot)


def check(old, out):
    filename = "power-plots-REVIEW.zip"
    same = []
    changed = []

    def read(archive, n):
        return "\n".join(
            x
            for x in archive.read(n).decode().splitlines()
            if not x.startswith(
                (
                    "%TF.CreationDate,",
                    "G04 Created by KiCad",
                    "; DRILL file {KiCad",
                    "; #@! TF.CreationDate,",
                )
            )
        )

    with ZipFile(old / filename) as a, ZipFile(out / filename) as b:
        assert sorted(a.namelist()) == sorted(b.namelist())
        for n in sorted(a.namelist()):
            if n.endswith(("F_Silkscreen.gbr", ".gbrjob")):
                continue
            before, after = read(a, n), read(b, n)
            if n in ("power-F_Cu.gbr", "power-F_Mask.gbr", "power-F_Paste.gbr"):
                copper = n == "power-F_Cu.gbr"
                if copper:
                    first, before = ground(before)
                    second, after = ground(after)
                    delta = first.symmetric_difference(second)
                    # Allow tiny rounding slivers in refill tessellation outside R39.
                    outside = delta.difference(box(43, 15, 49, 21)).area
                    assert outside < 1e-5 and 2.31 < delta.area < 2.32
                before = revised(before, copper)
                if n == "power-F_Paste.gbr":
                    before = hand_solder_slots(before)
                changed.append(n)
            else:
                same.append(n)
            assert before == after, n
    assert len(same) == 6 and len(changed) == 3
    return dict(
        unchanged=same,
        front_changes=changed,
        J1_contact_flashes=6,
        J1_shell_flashes=0,
        land_mm=[1.02, 1.27],
        gap_mm=0.5,
        refill_difference_mm2=round(delta.area, 5),
        outside_area_limit_mm2=1e-5,
    )
