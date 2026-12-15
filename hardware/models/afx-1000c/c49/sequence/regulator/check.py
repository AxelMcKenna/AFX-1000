"""Offline review only. Run from either the full tree or the extracted C49 archive."""

import argparse
import csv
import io
import itertools
import json
import re
import subprocess
import tempfile
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = ("README.md", "check.py", "ramp.cpp", "shutdown.cir", "proposal.csv", "results.csv", "report.json")


def cost():
    root = HERE.parents[1]
    template = root / "orders.csv"
    if not template.exists():
        template = root.parent / "c48/orders.csv"
    with template.open() as file:
        cart = list(csv.DictReader(file))
    with (HERE / "proposal.csv").open() as file:
        changes = list(csv.DictReader(file))
    ref = {r["ref"]: r for r in changes}
    assert len(ref) == len(changes) == 17
    pins = {r["ref"]: dict(p.split("=") for p in r["pin_nets"].split()) for r in changes}
    assert pins["U4"] == dict(
        zip(
            map(str, range(1, 13)),
            "SW_A GND SW_B REG5 FB5 STAR5 SOFT PG4 GND GND EN4 STAR5".split(),
            strict=True,
        )
    )
    assert pins["U18"] == {"1": "QUAL", "2": "VANA", "3": "GND"}
    assert pins["U19"] == {
        "1": "INSERT_EN",
        "2": "GND",
        "3": "PROTECTED",
        "4": "CT19",
        "5": "QUAL",
        "6": "PROTECTED",
    }
    assert pins["U15"] == {"1": "REG5", "3": "INSERT_EN"} and pins["U11"] == {"4": "QUAL"}
    assert not any("PG4" in nodes.values() for part, nodes in pins.items() if part not in ("U4", "R47"))
    rate = D("1.856944") * D("1.15")

    def nzd(usd):
        return (D(usd) * rate).quantize(D(".01"))

    existing = {r["order"]: r for r in cart if r["placements"]}
    removed = {"TPS63000DRCR", "TNPW06032K43BEEA", "CL21C101JBANNNC"}
    assert {existing[k]["placements"] for k in removed} == {"W.U4", "W.R18", "W.C18"}
    placements = [
        p
        for r in cart
        for p in r["placements"].split()
        if p.removeprefix("W.") not in ref or not p.startswith("W.")
    ]
    need = Counter(r["mpn"] for r in changes)
    for k, row in existing.items():
        if k not in need and k not in removed:
            continue
        used = sum(p in placements for p in row["placements"].split()) + need[k]
        assert used <= int(row["paid_qty"]) + int(k == "TPS3808G18DBVR")
        if k in removed:
            assert not used
    assert need["CC0805JRNPO9BN681"] == 2
    added = {
        "TPS63050RMWR": nzd("2.081"),
        "TLV803EB42VDBZR": nzd(".631"),
        "CC0805JRNPO9BN681": D("1.31"),
        "CC0805JRNPO9BN100": D(".99"),
    }
    assert set(need) - set(existing) == set(added)
    row = existing["TPS3808G18DBVR"]
    assert row["paid_qty"] == "3"
    added[row["order"]] = nzd(4 * D(row["unit"])) - D(row["nzd_incl_gst"])
    total = sum(D(r["nzd_incl_gst"]) for r in cart if r["order"] not in removed) + sum(added.values())
    assert total == D("797.26")
    return str(total)


def window():
    states = []
    for p, series, bottom, load, en, v in itertools.product(
        (0.985, 1.015), (0.998, 1.002), (0.985, 1.015), (-0.013, 0.013), (-0.0005, 0.0005), (4.08, 5.5)
    ):
        a, b, c = 60.4 * p, 8.45 * series, 68.1 * bottom
        qual = (v / a - load - en * c / (b + c)) / (1 / a + 1 / (b + c))
        enabled = (qual / b - en) / (1 / b + 1 / c)
        disabled = (0.3 / b - en) / (1 / b + 1 / c)
        states.append((qual, enabled, disabled))
    q, hi, lo = zip(*states, strict=True)
    assert min(q) > 1.67 * 1.015 * 1.025 and min(hi) > 1.2 and max(lo) < 0.3
    assert 5.5 / (60.4 * 0.985) + 0.004 + 0.0005 < 0.100
    levels = []
    for s, t, b, err, leak, other in itertools.product(
        (0.998, 1.002), (0.998, 1.002), (0.998, 1.002), (0.989, 1.011), (-0.0001, 0.0001), (-0.01, 0.01)
    ):
        upper = 36.5 * s + 8.45 * t
        levels.append(0.8 * err * (1 + upper / (8.45 * b)) + upper * leak + other)
    assert 4.927 < min(levels) < max(levels) < 5.17
    return dict(
        qual_lowest_V=round(min(q), 5),
        enable_lowest_high_V=round(min(hi), 5),
        enable_highest_low_V=round(max(lo), 5),
        regulation_V=[round(f(levels), 5) for f in (min, max)],
    )


def test_shutdown():
    run = subprocess.run(["ngspice", "-b", HERE / "shutdown.cir"], capture_output=True, text=True, check=True)
    v = {k: float(t) for k, t in re.findall(r"^(\w+)\s+=\s+([-+0-9.eE]+)", run.stdout, re.M)}
    assert v["pre"] > 1.2 and v["off"] < 0.3 and v["pin"] < 0.1
    assert 0 < v["t5"] < v["t10"] < v["t25"] < 0.5e-6
    print(
        "Ideal sink to EN4 falling through 0.3 V, ns", [round(v["t" + str(n)] * 1e9, 1) for n in (5, 10, 25)]
    )


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        mode = "timed" if float(r["timer_ms"]) else "long" if float(r["ss_nF"]) > 1 else "direct"
        groups[mode, int(r["input_cap_mA"])].append(r)
    table = []
    for (mode, ceiling), runs in sorted(groups.items()):
        flags = [int(r["flags"]) | int(r["fine_flags"]) for r in runs]

        def worst(key):
            return max(float(r[key]) for r in runs)

        assert not any(f & (2 | 8 | 16) for f in flags)
        table.append(
            dict(
                mode=mode,
                ceiling_mA=ceiling,
                cases=len(runs),
                flagged=sum(bool(f) for f in flags),
                current=sum(bool(f & 1) for f in flags),
                dropout=sum(bool(f & 4) for f in flags),
                sag=sum(bool(f & 32) for f in flags),
                disagreements=sum(r["flags"] != r["fine_flags"] for r in runs),
                max_delta_mA=worst("peak_diff_mA"),
                max_delta_us=worst("time_diff_us"),
                peak_mA=worst("peak_mA"),
                insert_ms=worst("insert_ms"),
                lag_ms=worst("lag_ms"),
                limiting_ms=worst("limiting_ms"),
                sag_V=worst("sag_V"),
            )
        )
    assert len(table) == 15 and sum(r["cases"] for r in table) == 84480
    timed = [r for r in table if r["mode"] == "timed"]
    assert [r["ceiling_mA"] for r in timed if r["flagged"] == 0] == [630, 900]
    assert timed[0]["sag"] > 0 and timed[-1]["current"] > 0
    buf = io.StringIO()
    out = csv.DictWriter(buf, fieldnames=table[0], lineterminator="\n")
    out.writeheader()
    out.writerows(table)
    return buf.getvalue()


def verify(save=False, rerun=False):
    path = HERE / "results.csv"
    if rerun or save:
        with tempfile.TemporaryDirectory() as d:
            exe = Path(d) / "ramp"
            subprocess.run(
                ["g++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", HERE / "ramp.cpp", "-o", exe],
                check=True,
            )
            output = subprocess.check_output([exe], text=True)
            result = summarize(csv.DictReader(io.StringIO(output)))
            if save:
                path.write_text(result)
            assert path.read_text() == result
        test_shutdown()
    with path.open() as f:
        rows = list(csv.DictReader(f))
    clean = [r for r in rows if r["mode"] == "timed" and int(r["flagged"]) == 0]
    assert [int(r["ceiling_mA"]) for r in clean] == [630, 900]
    cold = 851.36 + 30 + 20 + 1
    floor = 3334 / (1.3 * 1.002) * 0.88
    report = dict(
        status="Study only. No copper or order change.",
        estimate_if_combined_NZD=cost(),
        sweep_cases=sum(int(r["cases"]) for r in rows),
        clear_timed_cases=sum(int(r["cases"]) for r in clean),
        cold_available_mA=round(floor - cold - 624.12 * 5.355 / 10, 3),
        lit_with_boost_available_mA=round(floor - cold - 320 - 545, 3),
        **window(),
    )
    file = HERE / "report.json"
    if save:
        file.write_text(json.dumps(report, indent=2) + "\n")
    assert json.loads(file.read_text()) == report
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", action="store_true")
    args = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    print(verify(args.save, True))
