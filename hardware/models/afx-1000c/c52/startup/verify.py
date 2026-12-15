"""Rebuild the cold startup comparisons from the C52 board. Standard library and g++."""

import argparse
import csv
import io
import json
import math
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

if __package__:
    from .chart import chart
else:
    from chart import chart

HERE = Path(__file__).resolve().parent
MODES = {
    "1.9": "early",
    "2.1": "later",
    "4.2504": "narrow",
    "4.05": "wide-low",
    "4.4": "too-late",
    "4.3": "wide-high",
}


def board():
    items = json.loads((HERE.parent / "power/components.json").read_text())
    parts = {p["ref"]: p["part"] for p in items}
    pins = {p["ref"] + "." + pin["number"]: pin["net"] for p in items for pin in p["pins"]}
    for ref, mpn in {
        "U1": "TPS259474LRPWR",
        "U4": "TPS63000DRCR",
        "U15": "TPS2553DBVR-1",
        "R15": "1.30k 0.1%",
        "R16": "100 1%",
        "R30": "68.1k 1%",
        "C17": "100nF X7R 25V",
        "C3": "8.2n 50V C0G 5%",
        "C1": "1u 16V X7R",
        "R3": "60.4k 1%",
        "R4": "150k 1%",
        "R36": "365k 1%",
    }.items():
        assert parts[ref] == mpn, (ref, parts[ref])
    for net, refs in {
        "STAR5": "U1.6 U4.5 R16.1",
        "REG_EN": "U4.6 R30.2 U11.4",
        "VANA": "R16.2 R30.1 U4.8 U4.7 C17.1",
        "GND": "C17.2",
        "REG5": "U4.1 U15.1 U15.3 C14.1 C15.1 C16.1 C25.1 C26.1 C27.1 C28.1 C29.1 C30.1",
    }.items():
        for ref in refs.split():
            assert pins[ref] == net, (ref, pins[ref])
    # Repeat C51's sensitivity allowances from ON up to the rising main threshold.
    z = 60.4 * 150 / 210.4 * 1.015
    high = 4.5 / (1 + 60.4 * 1.015 / (150 * 0.985)) - 0.0045 * z
    lo = 1.223 + 0.020 + 0.002 + 0.0002 * 365 * 1.015
    launch = 1.2 * z * math.log((high + 0.2) / (high - lo)) + 8
    assert 42.01 < launch < 42.02
    return round(launch, 6)


def dump(rows):
    f = io.StringIO()
    out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    return f.getvalue()


def compare(fine, coarse):
    groups = defaultdict(list)
    changes = []

    def risk(row):
        return row["status"] != "clear" or (row["enable_V"] == "4.2504" and float(row["under4V2_ms"]) > 0)

    for a, b in zip(fine, coarse, strict=True):
        assert list(a.values())[:13] == list(b.values())[:13]
        assert a["status"] in ("vin", "clear", "timeout", "breaker") and b["status"] in (
            "vin",
            "clear",
            "timeout",
            "breaker",
        )
        key = MODES[a["enable_V"]], a["knee_V"], a["base_mA"]
        groups[key].append((a, b))
        if a["status"] != b["status"] or risk(a) != risk(b):
            changes.append(
                dict(
                    id=a["id"],
                    mode=key[0],
                    fine=a["status"],
                    coarse=b["status"],
                    fine_input_V=a["low_V"],
                    coarse_input_V=b["low_V"],
                    fine_below_ms=a["under4V2_ms"],
                    coarse_below_ms=b["under4V2_ms"],
                )
            )
    summary = []
    for (mode, knee, base), pairs in groups.items():
        assert len(pairs) == 1152
        trials = [a for a, b in pairs]
        complete = [a for a in trials if a["status"] == "clear"]

        def worst(key, op=max):
            return op(float(a[key]) for a in complete) if complete else ""

        summary.append(
            dict(
                mode=mode,
                knee_V=knee,
                base_mA=base,
                cases=len(pairs),
                input_below_1V8=sum(a["status"] == "vin" for a in trials),
                post_ramp=sum(a["status"] == "breaker" for a in trials),
                stalled=sum(a["status"] == "timeout" for a in trials),
                reached=len(complete),
                reset_crossings=sum(risk(a) for a in complete),
                flagged_either_step=sum(risk(a) or risk(b) for a, b in pairs),
                minimum_vana_V=worst("lowA_V", min),
                max_loss_mJ=worst("loss_mJ"),
                latest_REG5_ms=worst("reg_ms"),
                latest_insert_ms=worst("insert_ms"),
            )
        )
    assert len(groups) == 60
    for group in summary:
        assert group["stalled"] == (384 if (group["base_mA"], group["knee_V"]) == ("901.36", "1.9") else 0)
        if group["mode"].startswith("wide-"):
            assert group["flagged_either_step"] == group["stalled"]
            assert group["minimum_vana_V"] > 3.5
        if group["base_mA"] == "100":
            assert group["flagged_either_step"] == 0
    return summary, changes


def report(root):
    def read(name):
        with (root / name).open() as f:
            return list(csv.DictReader(f))

    fine = read("hi")
    summary, changes = compare(fine, read("lo"))
    worst = max(
        (r for r in fine if r["enable_V"] == "4.2504" and r["status"] == "clear"),
        key=lambda r: float(r["under4V2_ms"]),
    )
    assert float(worst["under4V2_ms"]) > 4
    rows = [r for r in fine if list(r.values())[2:13] == list(worst.values())[2:13]]
    assert len(rows) == 6 and rows[2]["id"] == "25419"
    assert [r["status"] for r in rows] == ["vin", "vin"] + ["clear"] * 4
    wide = [r for r in fine if r["enable_V"] in ("4.05", "4.3") and r["status"] == "clear"]
    statuses = {}
    for v, mode in MODES.items():
        cases = [r for r in fine if r["enable_V"] == v]
        statuses[mode] = {
            flag: sum(x["status"] == flag for x in cases) for flag in ("vin", "timeout", "breaker", "clear")
        }
    return {
        "groups.csv": dump(summary),
        "sensitivity.csv": dump(changes),
        "witnesses.csv": dump(rows),
        "report.json": json.dumps(
            dict(
                scope="Sensitivity only. No hardware measurements or fabrication release.",
                assumed_launch_ms=42.02,
                calculated_launch_ms=board(),
                cases_per_step=len(fine),
                cases_by_mode=statuses,
                changed=len(changes),
                low_wide_vana_V=min(float(r["lowA_V"]) for r in wide),
                maximum_reg_lag_ms=max(float(r["lag_ms"]) for r in wide),
                longest_reset_crossing_ms=float(worst["under4V2_ms"]),
                witness=int(worst["id"]),
            ),
            indent=2,
        )
        + "\n",
    }


def main(save):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        exe = root / "model"
        subprocess.run(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-O3", HERE / "coupled.cpp", "-o", exe],
            check=True,
        )
        for step, name in [(1, "hi"), (2, "lo")]:
            with (root / name).open("w") as out:
                subprocess.run([exe, str(step)], stdout=out, check=True)
        results = report(root)
        results["start.svg"] = chart(exe)
        for name, data in results.items():
            if save:
                (HERE / name).write_text(data)
            assert (HERE / name).read_text() == data, name
        print(results["report.json"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", action="store_true")
    if not __debug__:
        p.error("Enable assertions")
    main(p.parse_args().save)
