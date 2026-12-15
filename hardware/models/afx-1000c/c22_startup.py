"""Recheck line rail start at the lower voltage available to W.A1."""

import csv

import c17_spice
from c22_design import ROOT

FLOOR = 4.45
WATTS = 1.448
assert WATTS < FLOOR * 0.465 * 0.70


def check(spice=False, write=False):
    path = ROOT / "startup.csv"
    if spice:
        live = c17_spice.cold(WATTS)
        if write:
            with path.open("w") as f:
                w = csv.DictWriter(f, fieldnames=live[0], lineterminator="\n")
                w.writeheader()
                w.writerows(live)
    with path.open() as f:
        rows = [{k: float(v) if k != "mode" else v for k, v in r.items()} for r in csv.DictReader(f)]
    if spice:
        for a, b in zip(live, rows, strict=True):
            assert a.keys() == b.keys()
            for k, v in b.items():
                assert a[k] == v if k == "mode" else abs(a[k] - v) < 1e-6
    return c17_spice.cold_summary(rows)


if __name__ == "__main__":
    print(check(True, True))
