"""Check closure of OpenSCAD ASCII meshes and estimate full solid PLA mass."""

import collections
import csv
import sys
from math import fsum
from pathlib import Path

parts = {
    "baseL": 1,
    "baseR": 1,
    "lidL": 1,
    "lidR": 1,
    "splice": 1,
    "keycap": 29,
    "knob": 6,
    "dial": 4,
    "lever": 1,
    "keeper": 1,
    "bridge": 1,
    "fit": 1,  # Optional test piece included in the material allowance.
}
folder = Path(sys.argv[1])
output = Path(__file__).with_name("print.csv")
total = 0
with output.open("w") as out:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["name", "qty", "x_mm", "y_mm", "z_mm", "solid_g_total"])
    for part, n in parts.items():
        mesh = folder / (part + ".stl")
        v = [
            tuple(map(float, row.split()[1:]))
            for row in mesh.read_text().splitlines()
            if row.lstrip().startswith("vertex ")
        ]
        edges = collections.Counter()
        volumes = []
        for i in range(0, len(v), 3):
            a, b, c = v[i : i + 3]
            for x, y in ((a, b), (b, c), (c, a)):
                edges[tuple(sorted((x, y)))] += 1
            volumes.append(
                sum(
                    a[j] * (b[(j + 1) % 3] * c[(j + 2) % 3] - b[(j + 2) % 3] * c[(j + 1) % 3])
                    for j in range(3)
                )
                / 6
            )
        assert set(edges.values()) == {2}, part
        dims = [round(max(xs) - min(xs), 2) for xs in zip(*v)]
        mass = abs(fsum(volumes)) * 1.24 / 1000 * n
        w.writerow([part, n, *dims, round(mass, 2)])
        if part == "keycap":
            # Recover the actual skirt height from the mesh, ignoring the guide.
            skirt = min(z for x, y, z in v if x * x + y * y > 4 * 4)
            # B3F-1000. Allow 0.20 mm switch variation, 0.45 mm stroke,
            # 0.30 mm overlay and another 0.20 mm for print and seating.
            margin = skirt + 4.3 - 3.4 - 2.4 - 0.20 - 0.45 - 0.30 - 0.20
            assert margin >= 0.4, margin
            print(f"Cap clearance with allowances {margin:.2f} mm")
        if part == "bridge":
            seat = min(z for x, y, z in v if 0 < z < 2.4)
            # Magnet fixed flush to the 27.1 mm keeper face. Allow it to
            # move down by the lever's entire 0.5 mm gap above the lid.
            gap = 27.1 - (21.2 + seat + 1.6 + 1.28)
            assert gap - 0.5 >= 0.9 and gap + 0.4 <= 2, gap
            print(f"Nominal magnet gap {gap:.2f} mm")
        if part == "fit":
            assert dims[:2] == [88, 55]
            print(f"Optional coupon {mass:.1f} g")
        total += mass
    print("Full solid PLA mass", round(total, 1), "g")
    assert total * 1.2 < 1000
