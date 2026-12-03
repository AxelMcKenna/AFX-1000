"""Check the measured bridge on the In5.Cu Gerber exported from this revision."""

import argparse
import hashlib
import json
from dataclasses import replace
from pathlib import Path

from gerbonara import GerberFile
from gerbonara.utils import MM
from shapely import LineString, Polygon, make_valid, union_all
from shapely.affinity import scale


def plotted_copper(film, window):
    left, bottom, right, top = window.bounds
    copper = Polygon()
    additions = []
    for obj in GerberFile.open(film).objects:
        bounds = obj.bounding_box(MM)
        if bounds is None:
            continue
        (x0, y0), (x1, y1) = bounds
        if x1 < left or x0 > right or -y1 > top or -y0 < bottom:
            continue
        for primitive in obj.to_primitives(MM):
            if primitive.is_zero_size():
                continue
            contour = primitive.to_arc_poly()
            centers = list(contour.arc_centers)
            for index, arc in enumerate(centers):
                end = contour.outline[(index + 1) % len(contour.outline)]
                if arc and contour.outline[index] == end == arc[1]:
                    centers[index] = None
            outline = replace(contour, arc_centers=centers).approximate_arcs(max_error=0.0003)
            shape = make_valid(Polygon(outline.outline))
            shape = scale(shape, yfact=-1, origin=(0, 0)).intersection(window)
            if primitive.polarity_dark:
                additions.append(shape)
            else:
                copper = copper.union(union_all(additions)).difference(shape)
                additions.clear()
    return copper.union(union_all(additions))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film", type=Path, help="In5.Cu Gerber with default plot origin")
    args = parser.parse_args()
    folder = Path(__file__).resolve().parent
    evidence = json.loads((folder / "ground-bridge-film.json").read_text())
    board = folder / "power_protection.kicad_pcb"
    if hashlib.sha256(board.read_bytes()).hexdigest() != evidence["board_sha256"]:
        raise SystemExit("Board has changed since this measurement.")
    path = LineString(evidence["sample_path"])
    copper = plotted_copper(args.film, path.buffer(1.25))
    if not copper.buffer(-0.20).covers(path):
        raise SystemExit("The plotted bridge loses continuity after 0.20 mm erosion.")
    print(f"Verified {path.length:.2f} mm of continuous ground at 0.20 mm erosion.")


if __name__ == "__main__":
    main()
