"""Compare the eleven TI rows in one C49 basket. No substitutions in the actual BOM."""

import csv
import itertools
import json
import math
import re
import subprocess
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = (
    "listings.csv",
    "interruptions.json",
    "compare.py",
    "a26/trip.csv",
    "a26/fine.csv",
    "a30/trip.csv",
    "a30/fine.csv",
    "tap.cir",
    "summary.json",
    "README.md",
)
GST = D("1.15")
FX = D("1.856944")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cents(x):
    return x.quantize(D("0.01"))


def solve():
    sheet = HERE.parent / "orders.csv"
    if not sheet.exists():
        sheet = HERE.parents[1] / "c48/orders.csv"
    basket = rows(sheet)
    total = sum(D(r["nzd_incl_gst"]) for r in basket)
    assert total == D("792.03")
    original = {r["placements"]: r for r in basket if r["source"].startswith("https://www.ti.com/")}
    assert len(original) == 11 and all(r["paid_qty"] == "1" for r in original.values())
    old = sum(D(r["nzd_incl_gst"]) for r in original.values())
    other_mouser = sum(
        D(r["nzd_incl_gst"]) for r in basket if r["source"].startswith("https://nz.mouser.com/")
    )
    freight = {r["order"].split()[0]: D(r["nzd_incl_gst"]) for r in basket if r["group"] == "Delivery"}
    assert (old, other_mouser, freight["TI"], freight["Mouser"]) == (D("23.21"), D("4.97"), D("32.03"), D(30))
    fixed = total - old - freight["TI"]
    parts = rows(HERE / "listings.csv")
    exact = {p["ref"]: p for p in parts if p["choice"] == "original"}
    assert set(exact) == set(original) and len(parts) == 15
    allowed = {
        ("W.U6", "alias"): "SN74LVC1G97DBVRE4",
        ("W.U13", "grade"): "SN74LVC2G14DCKRG4",
        ("W.U14", "lower"): "TLV803EA26DCKR",
        ("W.U14", "higher"): "TLV803EA30DCKR",
    }
    for p in parts:
        ref = p["ref"]
        if p["choice"] == "original":
            assert original[ref]["order"] == p["mpn"] and p["ti_source"] == original[ref]["source"]
        else:
            assert allowed.pop((ref, p["choice"])) == p["mpn"]
        assert p["ti_listing"] in ("InStock", "OutOfStock", "")
        assert bool(p["ti_usd"]) == bool(p["ti_listing"])
        assert bool(p["mouser_code"]) == bool(p["mouser_nzd_ex_gst"]) == bool(p["mouser_stock"])
        if p["mouser_code"]:
            assert p["mouser_source"].endswith("?q=" + original[ref]["order"])
        if p["ti_usd"]:
            assert p["ti_source"].endswith("/" + p["mpn"])
    assert not allowed

    def plan(choices, vendor=None, ignore_stock=False, wait_u14=False):
        candidates = defaultdict(list)
        for p in parts:
            if p["choice"] not in choices:
                continue
            ref = p["ref"]
            if vendor != "Mouser" and p["ti_usd"] and (ignore_stock or p["ti_listing"] == "InStock"):
                candidates[ref].append((cents(D(p["ti_usd"]) * FX * GST), "TI", p["mpn"]))
            if (
                vendor != "TI"
                and p["mouser_stock"]
                and (ignore_stock or int(p["mouser_stock"]) > 0 or (wait_u14 and ref == "W.U14"))
            ):
                candidates[ref].append((cents(D(p["mouser_nzd_ex_gst"]) * GST), "Mouser", p["mpn"]))
        missing = sorted(set(original) - set(candidates))
        if missing:
            return dict(uncovered=missing)

        # The Mouser parcel is always present for three other items. Never
        # remove TI freight unless the very last TI item has moved.
        def price(lines):
            return (
                fixed
                + sum(x[0] for x in lines)
                + (freight["TI"] if any(x[1] == "TI" for x in lines) else D(0))
            )

        best = min(itertools.product(*(candidates[k] for k in original)), key=price)
        return dict(
            total_NZD=str(price(best)),
            lines={
                k: f"{vendor} {mpn} {amount}" for k, (amount, vendor, mpn) in zip(original, best, strict=True)
            },
        )

    exact_only = {"original"}
    same_family = exact_only | {"alias", "grade"}
    offers = dict(
        ti_refreshed=plan(exact_only, "TI", True),
        exact_available=plan(exact_only),
        exact_all_mouser_if_restocked=plan(exact_only, "Mouser", True),
        same_threshold=plan(same_family),
        same_threshold_if_u14_arrives=plan(same_family, wait_u14=True),
        a26=plan(same_family | {"lower"}),
        a30=plan(same_family | {"higher"}),
    )
    assert offers["exact_available"] == dict(uncovered=["W.U13", "W.U14"])
    assert offers["same_threshold"] == dict(uncovered=["W.U14"])
    assert offers["a26"]["lines"]["W.U14"].startswith("TI TLV803EA26DCKR ")
    assert offers["a30"]["lines"]["W.U14"].startswith("TI TLV803EA30DCKR ")
    return offers


def tap_check():
    """Keep the leading power-on edge fixed and vary interruption width."""
    text = (HERE / "tap.cir").read_text()
    assert text.count("220m 5 220.001m 0") == 1
    expected = {
        20: (False, False, False),
        25: (False, False, True),
        30: (False, True, True),
        34: (True, True, True),
    }
    times = []
    for width, cleared in expected.items():
        edge = 250 - width
        source = text.replace("220m 5 220.001m 0", f"{edge}m 5 {edge}.001m 0")
        run = subprocess.run(["ngspice", "-b"], input=source, capture_output=True, text=True, check=True)
        values = {k: float(v) for k, v in re.findall(r"^(\w+)\s+=\s+([-+0-9.eE]+)", run.stdout, re.M)}
        # Independent first-order estimate while the open drain is low.
        z = 6810 * 68100 / (6810 + 68100)
        tau_ms = z * 0.010
        peak = z * (5 / 6810 - 2e-6) * (1 - math.exp(-edge / tau_ms))
        bottom = (peak + z * 2e-6) * math.exp(-width / tau_ms) - z * 2e-6
        for label, reset in zip(("new", "old", "hi"), cleared, strict=True):
            assert abs(values["low" + label] - bottom) < 0.001
            t = values["t" + label]
            assert abs(t) < 1e-6 if reset else 0.16 < t < 0.2
            early = values[label + "early"] * 1e3 - 250
            late = values[label + "late"] * 1e3 - 250
            assert 0 < early <= late < 250
            assert early > 200 if reset else late < 60
            times.append(
                dict(
                    width_ms=width,
                    option={"new": "A26", "old": "A29", "hi": "A30"}[label],
                    minimum_V=round(values["low" + label], 5),
                    timer_reset=reset,
                    to_2V_ms=round(early, 3),
                    to_3V45_ms=round(late, 3),
                )
            )
    return times


def verify(spice=False):
    data = solve()
    assert data == json.loads((HERE / "summary.json").read_text())
    trials = json.loads((HERE / "interruptions.json").read_text())
    if spice:
        assert tap_check() == trials
    return dict(
        plans={k: v.get("total_NZD", v.get("uncovered")) for k, v in data.items()}, tap_cases=len(trials)
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print(verify(True))
