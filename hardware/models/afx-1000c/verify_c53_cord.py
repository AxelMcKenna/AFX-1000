"""Verify the C53 40 mm soft-cord trial against the matched 129k boot archive."""

import argparse
import json
import subprocess
from pathlib import Path

import fitz
from c37_shop import table
from c53.cord import card, dc, fit
from c53.cord.fit import FREE, HEIGHTS, HERE, SPANS, bundle, solve


def guide(save):
    svg, pdf = HERE / "trial.svg", HERE / "trial.pdf"
    drawing = card.drawing()
    if save:
        svg.write_text(drawing)
        subprocess.run(["inkscape", str(svg), f"--export-filename={pdf}"], check=True)
    assert svg.read_text() == drawing
    # Verify exported vectors, since the printer will see the PDF page box.
    with fitz.open(pdf) as doc:
        assert len(doc) == 1
        page = doc[0]
        mm = 25.4 / 72
        assert abs(page.rect.width * mm - 210) < 0.01 and abs(page.rect.height * mm - 297) < 0.01
        segments = [
            tuple(n * mm for point in item[1:] for n in point)
            for group in page.get_drawings()
            if group["type"] == "s"
            for item in group["items"]
            if item[0] == "l"
        ]

        def line(*coords):
            assert any(
                max(abs(x - y) for x, y in zip(coords, seg, strict=True)) < 0.01 for seg in segments
            ), coords

        line(11, 281, 111, 281)
        line(189, 270, 189, 290)
        labels = page.get_text()
        assert "UNPOWERED" in labels and "Do not use it as a cutting template" in labels
        for i, length in enumerate(FREE):
            y = 56 + i * 10
            assert f"{length} mm" in labels
            line(29, y, 29 + length, y)
            for x in (29, 29 + length):
                line(x, y - 3, x, y + 3)


def check(archive, save):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    guide(save)
    # Negative controls with upper bounds (chord approximations can miss either arc).
    for lift in (0, 8, 40):
        for a, b in [(170, 170), (SPANS[0] - 1, SPANS[0] - 10 + 1)]:
            pair = [solve(i + 1, lift, n)[0] for i, n in enumerate((a, b))]
            assert bundle.distance(*pair) + 2 * bundle.SAG < bundle.OD
    rows = fit.fit(archive)
    assert [r["lift_mm"] for r in rows] == list(HEIGHTS)
    gap = min(r["min_sampled_gap_lower_mm"] for r in rows)
    assert gap >= 0.423
    report = dict(poses=len(rows), pairs_checked=len(rows) * 6 * 9, min_gap_mm=gap, electrical=dc.check())
    table(HERE / "poses.csv", rows, save)
    result = json.dumps(report, indent=2) + "\n"
    if save:
        (HERE / "results.json").write_text(result)
    assert result == (HERE / "results.json").read_text()
    print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--save", action="store_true")
    check(**vars(parser.parse_args()))
