"""Illustrative front-side bodies using the S06/P06 locator and pad positions.

No body made here is a supplier model or suitable for clearance analysis.
"""

import json
from pathlib import Path


def populated(solid, materials):
    source = Path(__file__).resolve().parents[1] / "engineering-06"
    payload = (source / "bench.html").read_text().split("const boards=", 1)[1].lstrip()
    boards = json.JSONDecoder().raw_decode(payload)[0]
    pair = json.loads((source / "pair.json").read_text())
    metal, black, plastic, ceramic, pins, green, porcelain = materials
    for name, board in boards.items():
        assert board["sha"] == pair[name]["sha256"]
        z = 8.35 if name == "signal" else 9.50
        for ref, item in board["parts"].items():
            if item["side"] != "F" or not item["pins"]:
                continue
            kind = ref.split("_")[-1][0]
            if kind in {"H", "T"} or "DNP" in item["value"].upper():
                continue
            land = item["pins"]
            x0, y0, x1, y1 = item["case"]
            w, h = x1 - x0, y1 - y0
            x, y = (x1 + x0) / 2, (y1 + y0) / 2

            def body(a, b, height, mat, base=0, cx=x, cy=y):
                solid(cx, cy, z + base, a, height, mat, 1, depth=b)

            if ref == "D_U1001":
                body(51, 17.5, 1.1, green, 7)
                body(12, 12, 1.6, black, 8.1)
                body(8, 9, 3.5, metal, 8.1, x - 21, y)
                body(6, 5, 1.2, black, 8.1, x + 13, y)
                for _, _, px, py, *_ in land:
                    body(2.45, 2.45, 6.95, black, 0, px, py)
                    solid(px, py, z + 8.1, 1.6, 0.14, pins, 1, n=12)
                continue
            if kind == "J" and len(land) >= 2:
                body(max(w - 0.95, 1), max(h - 0.95, 1), 2.6, plastic)
                for _, _, px, py, *_ in land:
                    body(0.59, 0.59, 5.3, pins, 2.6, px, py)
                continue
            if kind == "C" and land[0][-1] > 0 and abs(w - h) < 0.4 and w > 5:
                height = min(w * 1.55, 24)
                solid(x, y, z, w - 0.6, height, plastic, 1)
                solid(x, y, z + height, w - 1.3, 0.12, metal, 1)
                for angle in [-45, 45]:
                    solid(x, y, z + height + 0.12, w * 0.68, 0.04, black, 1, depth=0.23, angle=angle)
                continue
            if kind in {"R", "C", "D"} and len(land) == 2:
                if land[0][-1] > 0:
                    body(0.87 * w, 0.87 * h, 8.2, ceramic)
                else:
                    for _, _, px, py, a, b, _ in land:
                        body(0.77 * a, 0.77 * b, 0.48, metal, 0, px, py)
                    body(0.55 * w, 0.55 * h, 0.61, ceramic if kind == "C" else black)
                continue
            for _, _, px, py, a, b, _ in land:
                body(a * 0.77, b * 0.77, 0.28, metal, 0, px, py)
            high = kind in {"L", "K"} or max(w, h) > 15
            body(0.76 * w, 0.76 * h, 6.5 if high else 1.75, plastic if high else black)
            if kind == "U":
                solid(x - w * 0.24, y - h * 0.24, z + (6.5 if high else 1.75), 0.32, 0.03, porcelain, 1, n=8)
