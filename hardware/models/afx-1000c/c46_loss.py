"""C46 dual monitor and independent decay paths. Timing to threshold only."""

import itertools
import json
import math
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from c16_power import HIGH, LOW, SENSE
from c37_shop import table
from c46_design import AUDIO, BASE, ROOT


def population():
    parts = {p["ref"]: p for p in json.loads((AUDIO / "components.json").read_text())}
    previous = {p["ref"]: p for p in json.loads((BASE / "c44/audio/components.json").read_text())}
    assert set(previous) - parts.keys() == {"C502", "C503"} and parts.keys() - set(previous) == {"R542"}
    for ref in parts.keys() - {"U32", "R500", "R501", "R60", "R542"}:
        for key in ("part", "pins", "footprint"):
            assert parts[ref][key] == previous[ref][key], (ref, key)
    for ref, value, nets in [
        ("R500", "2.67k 0.1%", "+5V GND"),
        ("R542", "1.5k 0.1%", "FUSED5 GND"),
        ("R60", "4.99k 0.1%", "FUSED5 ENTRY_SENSE"),
        ("R501", "3.01k 0.1%", "ENTRY_SENSE GND"),
        ("R57", "4.99k 0.1%", "+5V SENSE5"),
        ("R58", "3.01k 0.1%", "SENSE5 GND"),
        ("U32", "TPS3808G18DBVR", "EXT_RAILS_OK GND +3V3 CT_ANALOG ENTRY_SENSE +3V3"),
        ("U26", "TPS3808G18DBVR", "PG_OK GND MANUAL_N CT_5V SENSE5 +3V3"),
    ]:
        assert parts[ref]["part"] == value
        assert [p["net"] for p in parts[ref]["pins"]] == nets.split()
    assert sum(p["net"] == "ENTRY_SENSE" for r in parts.values() for p in r["pins"]) == 3
    assert not {"VREF_2V5", "REF_SENSE"}.intersection(p["net"] for r in parts.values() for p in r["pins"])


def run(case):
    # Two isolated rails. Source removed, U39 open. Positive feed is
    # hypothetical backfeed from an external circuit rather than U39 data.
    name, cap, bleed, feed, top, lower, current, level = case
    source = 5.25
    vit = level * (1 + top / lower) + top * current
    r = 1 / (1 / (top + lower) + 1 / bleed)
    final = (feed - current * lower / (top + lower)) * r
    t = cap * r * math.log((source - final) / (vit - final))
    return dict(
        node=name,
        cap_uF=round(cap * 1e6, 4),
        bleed_ohm=round(bleed, 4),
        feed_uA=round(feed * 1e6, 3),
        top_ohm=round(top, 4),
        lower_ohm=round(lower, 4),
        sense_uA=round(current * 1e6, 3),
        threshold_V=round(level, 6),
        falling_rail_V=round(vit, 6),
        rising_max_V=round(HIGH * (1 + top / lower) + current * top, 6),
        time_ms=round(1000 * t, 6),
    )


def simulate(case):
    name, cap, bleed, feed, top, lower, current, level = case
    text = f"""C46 {name} input divider current, no additional switching or active loads
C1 rail 0 {cap} ic=5.25
R1 rail sense {top}
R2 sense 0 {lower}
R3 rail 0 {bleed}
I1 sense 0 {current}
I2 0 rail {feed}
.tran {cap * 5} {cap * 3000} 0 {cap * 5} uic
.meas tran crossing when v(sense)={level} fall=1
.end
"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "decay.cir"
        path.write_text(text)
        res = subprocess.run(["ngspice", "-b", path], text=True, capture_output=True, check=True)
    assert "aborted" not in (res.stdout + res.stderr).lower()
    return 1000 * float(re.search(r"^crossing\s*=\s*([\d.e+-]+)", res.stdout, re.M)[1])


def check(save, spice, *, root=ROOT, local_uF=120.22):
    population()
    rows = []
    cases = []
    for name, cap, bleed in [("FUSED5", 5.29e-6, 1500), ("+5V", local_uF * 1e-6, 2670)]:
        for a, b, c, i, v, f in itertools.product(
            (0.998, 1.002),
            (0.998, 1.002),
            (0.998, 1.002),
            (-SENSE, SENSE),
            (LOW, 1.67 * 1.015),
            (0.0, 100e-6),
        ):
            case = (name, cap, bleed * a, f, 4990 * b, 3010 * c, i, v)
            rows.append(run(case))
            cases.append(case)
    if spice:
        with ThreadPoolExecutor(4) as pool:
            for row, t in zip(rows, pool.map(simulate, cases), strict=True):
                assert abs(t - row["time_ms"]) < 0.001, (row, t)
    table(root / "crossings.csv", rows, save)
    falling = min(r["falling_rail_V"] for r in rows)
    rising = max(r["rising_max_V"] for r in rows)
    assert 4.3 < falling < rising < 4.70
    metrics = {}
    for name, cap, bleed in [("FUSED5", 5.29, 1500), ("+5V", local_uF, 2670)]:
        selected = [r for r in rows if r["node"] == name]
        peak = max(r["time_ms"] for r in selected)
        metrics[name] = dict(
            worst_crossing_ms=peak,
            no_feed_max_ms=max(r["time_ms"] for r in selected if r["feed_uA"] == 0),
            passive_100mV_ms=round(1e-3 * cap * 1.002 / (1 / bleed + 1 / 8000) * math.log(52.5), 4),
            open_bleed_100mV_ms=round(1e-3 * cap * 1.002 * 8000 * math.log(52.5), 4),
            bleed_mW=round(5250 * 5.25 / (bleed * 0.998), 4),
        )
    assert metrics["FUSED5"]["worst_crossing_ms"] < 1.5
    # Reuse C45 cold coil bound. Take no current credit for deleted divider.
    prior = json.loads((BASE / "c45/checks.json").read_text())["limits"]
    extra = 5250 / 0.998 * (1 / 1500 + 1 / 2670 + 1 / 8000) + 0.002
    total = prior["calculated_running_mA"] + extra
    assert total < 95 and extra < 6.5
    # Constant L/R decay to zero at a fixed clamp voltage. Travel, propagation
    # and logic are model inputs, not guaranteed device limits.
    relay = []
    for mh in (100, 200, 300, 400, 500):
        coil = mh / 136.47 * math.log(12 / (12 - 5.25))
        dry = coil + 0.020 + 0.250 + 3
        relay.append(
            dict(
                inductance_mH=mh,
                coil_ms=round(coil, 5),
                from_threshold_ms=round(dry, 5),
                from_disconnect_ms=round(metrics["FUSED5"]["worst_crossing_ms"] + dry, 5),
                bounce_allowance_ms=round(5 - dry, 5),
            )
        )
    table(root / "release.csv", relay, save)
    return dict(
        cases=len(rows),
        min_threshold_V=falling,
        max_reset_V=rising,
        extra_mA=round(extra, 4),
        running_upper_mA=round(total, 4),
        bleeds=metrics,
    )
