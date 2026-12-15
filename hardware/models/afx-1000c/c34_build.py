"""C34 shares the TI parcel and existing passive lots."""

import shutil

import c33_build
from c22_build import rows, write
from c34_design import BEFORE, ROOT


def generate(save=False):
    lots = rows(BEFORE / "sourcing.csv")
    for row in lots:
        if row["sku"] == "C30926":
            row["placements"] += " A.C36"
        if row["sku"] == "C723484":
            row["placements"] += " A.R74"
        if row["sku"] == "C335081":
            row["placements"] += " A.R73"
    if save:
        write(ROOT / "sourcing.csv", lots)
        shutil.copy(BEFORE / "quote.py", ROOT)
    assert lots == rows(ROOT / "sourcing.csv")
    assert (ROOT / "quote.py").read_bytes() == (BEFORE / "quote.py").read_bytes()
    return c33_build.generate(save, root=ROOT, buffered=True)


if __name__ == "__main__":
    print(generate(True))
