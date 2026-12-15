"""C24 line start with worst early comparator switching."""

import csv
import itertools

import c17_spice
from c24_design import ROOT

FLOOR = 4.45
WATTS = 1.308
assert WATTS < FLOOR * 0.420 * 0.70


def check(spice=False, write=False, reduced=False, early_ms=None):
    path = ROOT / ("reduced.csv" if reduced else "startup.csv")
    power = 0.999 if reduced else WATTS
    if spice:
        live = c17_spice.cold(
            power,
            extra_cards=(ROOT / "comparator.cir").read_text(),
            measurements=(("min_comparator_V", "headroom"),),
        )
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
    fields = ("mode", "cap_scale", "source_V", "delay_s", "ramp_s", "diode_offset_V", "load_mA")
    assert {tuple(row[k] for k in fields) for row in rows} == set(
        itertools.product(
            ("master", "send"),
            (0.8, 1.2),
            (23.04, 24.96),
            (0.125, 0.630),
            (0.020, 0.500),
            (0.1, 0.44),
            (12, 20, 26),
        )
    )
    report = dict(available_W=power, **c17_spice.cold_summary(rows))
    if early_ms is not None:
        report["limited_longer_than_early_trip"] = sum(
            1000 * row["power_limited_s"] >= early_ms for row in rows
        )
    report["minimum_comparator_V"] = min(r["min_comparator_V"] for r in rows)
    assert report["minimum_comparator_V"] > 0
    return report


if __name__ == "__main__":
    for reduced in (False, True):
        print(check(True, True, reduced))
