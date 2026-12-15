"""Exercise handoff failures on a scratch copy of a successful C37D S2 review."""

import shutil
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

import c37_shop as shop


@contextmanager
def corrupted(path, old, new, layer=None):
    original = path.read_bytes()
    if layer:
        with ZipFile(path) as archive:
            data = {n: archive.read(n) for n in archive.namelist()}
        body = data[layer]
    else:
        body = original
    assert body.count(old) == 1, (path, old)
    try:
        body = body.replace(old, new)
        if layer:
            data[layer] = body
            with ZipFile(path, "w") as archive:
                for name, blob in data.items():
                    archive.writestr(name, blob)
        else:
            path.write_bytes(body)
        yield
    finally:
        path.write_bytes(original)


def check_failures(review):
    with TemporaryDirectory() as home:
        out = Path(home) / "export"
        folder = Path(home) / "shop"
        shutil.copytree(review, out)
        shutil.copytree(shop.SHOP, folder)
        paste = out / "power-plots-REVIEW.zip"
        layer = "power-F_Paste.gbr"
        a5 = b"X24000000Y51520000D03*\n"
        b5 = b"X23000000Y51520000D03*\n"
        slots = b"".join(
            f"X{x}Y{y}D03*\n".encode() for x in (19180000, 27820000) for y in (51600000, 55400000)
        )
        cases = {
            "shell paste": (paste, a5, a5 + slots, layer),
            "missing contact": (paste, a5, b"", layer),
            "one contact displaced onto a slot": (paste, a5, b"X19180000Y51600000D03*\n", layer),
            "duplicate contact": (paste, a5, b5, layer),
            "insert shifted up": (out / "insert-orientation.csv", b"1,79.05,-83.0", b"1,79.05,17.0"),
            "incorrect marker": (out / "power-orientation.csv", b"A5,24.0,51.52", b"B5,24.0,51.52"),
            "stale R41 lot": (
                folder / "power-bom.csv",
                b"RT0603BRD076K19L,C861530",
                b"RT0603BRD074K99L,C667000",
            ),
            "extra shared purchase": (
                folder / "shared-lots.csv",
                b"W.R42,A.R51 A.R72,3,20,20,17",
                b"W.R42,A.R51 A.R72,3,20,40,37",
            ),
            "insert rotation": (
                folder / "insert-positions.csv",
                b"80.0,-83.0,0.0,1,79.05",
                b"80.0,-83.0,180.0,1,79.05",
            ),
        }
        with patch.object(shop, "SHOP", folder):
            expected = shop.generate(out)
            for label, change in cases.items():
                with corrupted(*change):
                    try:
                        shop.generate(out)
                    except AssertionError:
                        continue
                    raise AssertionError(f"Accepted {label}")
            assert shop.generate(out) == expected
        print(f"Rejected all {len(cases)} corrupt handoffs and accepted both intact controls.")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    check_failures(Path(sys.argv[1]))
