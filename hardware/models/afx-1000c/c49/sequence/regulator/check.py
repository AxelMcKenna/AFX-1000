"""Offline review only. Run from either the full tree or the extracted C49 archive."""

import argparse
import csv
import io
import itertools
import json
import math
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
    assert pins["R47"] == {"1": "STAR5", "2": "PG4"} and ref["R47"]["mpn"] == "0603WAF1003T5E"
    # In the MR option, move U7.3 and exchange R47 for one unused 365k resistor.
    spare = next(r for r in cart if r["order"] == "CR0603FA3653G")
    assert int(spare["paid_qty"]) > len(spare["placements"].split())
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


def interlock():
    """Check a second, mutually exclusive PG4-to-MR wiring option, never the fitted board."""
    parts = json.loads((HERE.parents[2] / "c46/power/components.json").read_text())
    board = {p["ref"]: p for p in parts}
    pins = {ref: {p["number"]: p["net"] for p in row["pins"]} for ref, row in board.items()}
    assert pins["U7"] == {"1": "READY", "2": "GND", "3": "STAR5", "4": "CT", "5": "UV", "6": "STAR5"}
    assert board["U7"]["part"] == "TPS3808G01DBVR"
    assert pins["R14"] == {"1": "STAR5", "2": "UV"} and pins["R21"] == {"1": "UV", "2": "GND"}
    assert board["R14"]["part"].startswith("93.1k ") and board["R21"]["part"].startswith("10k ")
    assert pins["R13"] == {"1": "STAR5", "2": "CT"} and board["R13"]["part"].startswith("100k ")
    assert pins["U8"]["3"] == "READY_N" and pins["U13"]["6"] == "READY_N"
    assert pins["U11"]["2"] == "KILL" and pins["U2"]["3"] == "BOOST_EN"

    # Thresholds, not predictions of a transient response. Allow 25 nA on
    # the board in addition to the adjustable SENSE input leakage.
    falls = [
        0.405 * t * (1 + a / b) + i * a
        for t, a, b, i in itertools.product(
            (0.98, 1.02), (93100 * 0.998, 93100 * 1.002), (10000 * 0.998, 10000 * 1.002), (-50e-9, 50e-9)
        )
    ]
    dip = 4.2
    # U7 can miss a dip that resets the local supervisor, or vice versa.
    assert min(falls) < dip < 4.2 * 1.02 and 4.2 * 0.98 < dip < max(falls)

    # U7 MR has a 70k minimum pull-up, 90k typical, no maximum.
    # Use the strongest pull-ups for sink current and ignore the internal
    # pull-up for worst release time. Units here are V, uA, kohm, pF, us.
    def sink(external):
        return 5.355 * 1000 * (1 / 70 + 1 / (external * 0.985)) + 1.0

    assert sink(100) > 100 > sink(365)
    r = 365 * 1.015
    source = 4.0
    high = source - r * 1.1 / 1000
    assert high > source * 0.7 and 0.3 < 0.3 * source
    t_high = -r * 50 / 1000 * math.log(1 - 0.7 * source / high)
    assert 0 < t_high < 30
    # Assumed deadline for the later of valid PG and valid STAR sense.
    # Include MR rise, U7 delay and boost command-to-ramp separately.
    latest = 116 + t_high / 1000 + 420 + 50
    assert latest < 630

    # After a settled STAR5 recovery. No credit for U2 disconnect until
    # current actually falls. True only while this rail is not recharging.
    floor = 3334 / (1.3 * 1.002) * 0.88
    lit = 851.36 + 350 + 20 + 1
    remaining = [floor - lit - i for i in (630, 900)]
    assert all(0 < i < 545 for i in remaining)
    return dict(
        u7_falling_V=[round(f(falls), 5) for f in (min, max)],
        pg_sink_uA=[round(sink(r), 3) for r in (100, 365)],
        mr_high_V=round(high, 4),
        mr_release_us=round(t_high, 3),
        conditional_ramp_ms=round(latest, 4),
        boost_budget_mA=[round(i, 3) for i in remaining],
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
        interlock_option=interlock(),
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
