"""Locate the last limiting sample relative to the boost command, including slow ramps."""

import csv
from pathlib import Path

import c17_spice
import c24_startup

ROOT = Path(__file__).resolve().parent / "c25"


def run(spice=False, save=False):
    results = {}
    for name, watts in (("startup", 1.308), ("reduced", 0.999)):
        path = ROOT / (name + ".csv")
        if spice:
            live = c17_spice.cold(
                watts,
                extra_cards="""
Bstamp stamp 0 V=time*v(flag)
.meas tran lastsample MAX v(stamp) FROM=0 TO=1.5
""",
                measurements=(("last_sample_s", "lastsample"),),
            )
            if save:
                with path.open("w") as file:
                    writer = csv.DictWriter(file, fieldnames=live[0], lineterminator="\n")
                    writer.writeheader()
                    writer.writerows(live)
        with path.open() as f, (c24_startup.ROOT / path.name).open() as old:
            rows = []
            for i, (r, prior) in enumerate(zip(csv.DictReader(f), csv.DictReader(old), strict=True)):
                row = {k: float(v) if k != "mode" else v for k, v in r.items()}
                assert row.keys() == (prior.keys() - {"min_comparator_V"}) | {"last_sample_s"}
                for key, value in row.items():
                    if key != "last_sample_s":
                        assert (
                            value == prior[key]
                            if key == "mode"
                            else abs(value - float(prior[key]))
                            < (1e-3 if key in ("peak_D24_A", "power_limited_s") else 1e-4)
                        )
                    if spice:
                        assert value == live[i][key] if key == "mode" else abs(value - live[i][key]) < 1e-6
                assert row["last_sample_s"] == 0 or row["delay_s"] <= row["last_sample_s"] < 1.499
                assert (row["last_sample_s"] > 0) == (row["power_limited_s"] > 0)
                rows.append(row)
        results[name] = {
            **c17_spice.cold_summary(rows),
            "last_limit_from_ramp_ms": round(max(r["last_sample_s"] - r["delay_s"] for r in rows) * 1000, 4),
        }
    return results


if __name__ == "__main__":
    print(run(True, True))
