"""Separate the U15 paste from a verified full panel. Keep the power pattern at 1:1."""

import argparse
import json
import math
import re
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from c18_costs import ROOT, placements
from gerbonara import GerberFile
from shapely import LineString, Polygon, box, union_all
from shapely.affinity import translate

# Origin at the bottom left of the foil. The long tab enters from the
# front of the panel. The notch at the left of the tip clears R11.
PROFILE = [
    (1, 0),
    (99, 0),
    (100, 1),
    (100, 59),
    (99, 60),
    (57, 60),
    (55, 62),
    (55, 89),
    (52.7, 91.3),
    (52.7, 98.1),
    (52.32, 98.48),
    (47.68, 98.48),
    (47.3, 98.1),
    (47.3, 94.1),
    (48.25, 93),
    (48.25, 90.5),
    (45, 87.25),
    (45, 62),
    (43, 60),
    (1, 60),
    (0, 59),
    (0, 1),
]
DX, DY = 54, -64
ZONE = "panel-F_Paste.gbr"
ARCHIVE = "panel-plots-REVIEW.zip"
FOIL = "shared-paste.gbr"
EDGE = "shared-profile.gbr"


def profile():
    def point(p, code):
        x, y = p
        return f"X{round(x * 1e6)}Y{round(y * 1e6)}D{code:02}*"

    return "\n".join(
        [
            "G04 C18 custom frameless foil outline ONLY - do not cut as paste*",
            "%FSLAX46Y46*%",
            "%MOMM*%",
            "%LPD*%",
            "%TF.FileFunction,Profile,NP*%",
            "%ADD10C,0.050000*%",
            "D10*",
            "G01*",
            point(PROFILE[0], 2),
            *[point(p, 1) for p in PROFILE[1:] + PROFILE[:1]],
            "M02*",
            "",
        ]
    )


def normalized(s):
    return re.sub(r"^(%TF\.(CreationDate|ProjectId).*|G04 Created by KiCad.*)\n", "", s, flags=re.M)


def generate(full, power):
    tag = "%TO.C,U15*%\n"
    assert full.count(tag) == 1
    before, after = full.split(tag)
    group, rest = after.split("%TD*%\n", 1)
    first = re.search(r"D\d+\*\n$", before)[0]
    reduced = before[: -len(first)] + rest
    declarations = []
    shift = first + tag + group + "%TD*%\n"
    for src, dst in [(18, 90), (19, 91)]:
        line = re.search(rf"^%ADD{src}RoundRect,.*$", full, re.M)[0]
        assert f"%ADD{dst}" not in power
        declarations.append(line.replace(f"%ADD{src}", f"%ADD{dst}"))
        shift = shift.replace(f"D{src}*", f"D{dst}*")

    def move(m):
        return f"X{int(m[1]) - DX * 10**6}Y{int(m[2]) - DY * 10**6}D03*"

    shift, n = re.subn(r"X(\d+)Y(\d+)D03\*", move, shift)
    assert n == 20
    foil = (
        normalized(power)
        .replace("%ADD10", "\n".join(declarations) + "\n%ADD10", 1)
        .replace("M02*", shift + "M02*")
    )
    foil = foil.replace(
        "%TF.GenerationSoftware,KiCad,Pcbnew,9.0.2+dfsg-1*%", "G04 C18 two-pattern stencil only - top view*"
    )
    return {f"panel/{ZONE}": normalized(reduced), f"stencil/{FOIL}": foil, f"stencil/{EDGE}": profile()}


def parsed(s):
    return GerberFile.from_string(s).objects


def envelope(obj, dx=0, dy=0):
    (x, y), (x2, y2) = obj.bounding_box()
    return tuple(round(a, 6) for a in (x + dx, y + dy, x2 + dx, y2 + dy))


def check(full, power, files):
    foil = parsed(files[f"stencil/{FOIL}"])
    reduced = parsed(files[f"panel/{ZONE}"])
    panel = parsed(full)
    carrier = parsed(power)
    edges = parsed(files[f"stencil/{EDGE}"])
    assert len(edges) == len(PROFILE)
    for i, e in enumerate(edges):
        assert (e.x1, e.y1) == PROFILE[i] and (e.x2, e.y2) == PROFILE[(i + 1) % len(PROFILE)]
    outline = Polygon(PROFILE)
    assert outline.is_valid and outline.bounds == (0, 0, 100, 98.48)
    assert len(panel) == 568 and len(reduced) == 548 and len(foil) == 126 and len(carrier) == 106
    assert [envelope(i) for i in foil[:106]] == [envelope(i) for i in carrier]
    assert all(i.polarity_dark and outline.contains(box(*envelope(i))) for i in foil)
    gap = min(outline.boundary.distance(box(*envelope(i))) for i in foil)
    assert gap >= 0.59

    # Compare multisets so coincident paste flashes cannot disappear unnoticed.
    def signature(i, dx=0, dy=0):
        return (
            envelope(i, dx, dy),
            type(i.aperture).__name__,
            getattr(i.aperture, "parameters", ()),
            i.polarity_dark,
        )

    assert sorted(signature(i) for i in panel) == sorted(
        [signature(i) for i in reduced] + [signature(i, DX, DY) for i in foil[106:]]
    )
    assert [signature(i) for i in foil[:106]] == [signature(i) for i in carrier]
    # The TPS259474 uses two overlapping flashes for each L-shaped
    # corner. Validate these four intersections and count actual openings.
    apertures = []
    for aperture in foil:
        x, y, x2, y2 = envelope(aperture)
        w, h = x2 - x, y2 - y
        if type(aperture.aperture).__name__ == "ObroundAperture":
            r = min(w, h) / 2
        else:
            params = aperture.aperture.parameters
            r = params[0]
            assert len(params) == 10 and params[-1] == 0 and 0 < 2 * r <= min(w, h) + 1e-6
        if abs(w - 2 * r) < 1e-6 or abs(h - 2 * r) < 1e-6:
            core = LineString([(x + r, y + r), (x2 - r, y2 - r)])
        else:
            core = box(x + r, y + r, x2 - r, y2 - r)
        shape = core.buffer(r, quad_segs=128)
        assert abs(shape.area - (w * h - (4 - math.pi) * r * r)) < 0.0001, (w, h, r, shape.area)
        apertures.append(shape)
    joins = [
        (foil[i], foil[j])
        for j, a in enumerate(apertures)
        for i, b in enumerate(apertures[:j])
        if a.intersects(b)
    ]
    assert len(joins) == 4
    assert {(round(a.x - 40, 4), round(a.y - 43, 4)) for pair in joins for a in pair} == {
        (sx * x, sy * y) for sx in [-1, 1] for sy in [-1, 1] for x, y in [(0.9, 0.6875), (0.7125, 0.875)]
    }
    openings = list(union_all(apertures).geoms)
    assert len(openings) == 122
    web = min(a.distance(b) for j, a in enumerate(openings) for b in openings[:j])
    assert web >= 0.15
    ratios = [a.area / (0.1 * a.length) for a in openings]
    assert min(ratios) > 0.66
    pad = [envelope(i, DX, DY) for i in foil[106:]]
    rest = [envelope(i) for i in reduced]
    assert sorted(rest + pad) == sorted(envelope(i) for i in panel)
    assert sum(abs(i.x - 288) < 4 and abs(i.y - 75) < 4 for i in reduced) == 8
    assert all(abs(i.x - 104) > 2 or abs(i.y - 32) > 2 for i in reduced)
    assert len(set(pad)) == 20
    for x, y, x2, y2 in pad:
        assert sorted((round(x2 - x, 4), round(y2 - y, 4))) == [0.2, 0.85]
        assert abs(x + x2 - 208) < 4 and abs(y + y2 - 64) < 4
    finger = translate(outline, xoff=DX, yoff=DY)
    envelopes = json.loads(subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c18_bounds.py"]))
    gaps = {p["Designator"]: finger.distance(box(*envelopes[p["Designator"]])) for p in placements(True)[1]}
    assert min(gaps.values()) >= 0.5, sorted(gaps.items(), key=lambda t: t[1])[:4]
    radius = 0.05
    area = 0.85 * 0.2 - (4 - math.pi) * radius**2
    perimeter = 2 * (0.85 + 0.2) - (8 - 2 * math.pi) * radius
    ratio = area / (0.1 * perimeter)
    assert ratio > 0.66
    return dict(
        foil_mm=[100, 98.48, 0.1],
        foil_to_panel_offset_mm=[DX, DY],
        power_flashes=len(carrier),
        power_openings=len(openings) - len(pad),
        owner_touch_apertures=len(pad),
        factory_panel_flashes=len(rest),
        factory_lever_apertures=8,
        minimum_aperture_to_edge_mm=round(gap, 4),
        nearest_installed_envelopes_mm={
            k: round(v, 4) for k, v in sorted(gaps.items(), key=lambda t: t[1])[:5]
        },
        nominal_touch_aperture_area_ratio=round(ratio, 4),
        minimum_area_ratio_all=round(min(ratios), 4),
        minimum_foil_web_mm=round(web, 4),
    )


def make(review, write=False):
    with ZipFile(review / "factory-163" / ARCHIVE) as z:
        full = z.read(ZONE).decode()
    with ZipFile(review / "power-plots-REVIEW.zip") as z:
        power = z.read("power-F_Paste.gbr").decode()
    files = generate(full, power)
    report = check(full, power, files)
    for path, s in files.items():
        if write:
            (ROOT / path).write_text(s)
        assert (ROOT / path).read_bytes() == s.encode()
    return report


def package(review, out):
    out.mkdir()
    with ZipFile(review / "factory-163" / ARCHIVE) as original:
        with ZipFile(out / ARCHIVE, "w", ZIP_DEFLATED) as z:
            for name in original.namelist():
                z.writestr(
                    name, (ROOT / "panel" / ZONE).read_bytes() if name == ZONE else original.read(name)
                )
        with ZipFile(out / ARCHIVE) as z:
            assert z.testzip() is None
            assert z.namelist() == original.namelist()
            assert [name for name in z.namelist() if z.read(name) != original.read(name)] == [ZONE]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("review", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    print(make(args.review, args.write))
