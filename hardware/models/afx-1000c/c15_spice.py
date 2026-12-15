"""Powered logic, manual dry path, rail restored. Muted left channel only."""

import csv
import itertools
import math
import re
import subprocess
import tempfile
from pathlib import Path

import c14_spice

ROOT = Path(__file__).resolve().parent / "c15"
MIN_HOLD = 7.25
MAX_HOLD = 10.0


def run(
    folder,
    template,
    mode,
    target,
    profile,
    s51,
    s413,
    s414,
    hold,
    sense_cards="R53 vmid sense 604k\nR59 rail sense 845k",
    threshold=0.3969,
):
    # Assume signal path already dry and logic power remains on throughout.
    # Exercise a short sag, a full outage and a slow rising rail after initial absence.
    waveform = {
        "dip": f"0 {target} 100m {target} 145m 15 250m 15 350m {target}",
        "outage": f"0 {target} 100m {target} 200m 0 2 0 2.1 {target}",
        "late": "0 0 100m 0 600m " + str(target),
    }[profile]
    deck = template.replace("Vrail rail 0 PWL(0 0 20m 23.5)", f"Vrail rail 0 PWL({waveform})")
    deck = deck.replace("R53 vmid sense 240k", sense_cards)
    deck = (
        deck.replace("100u", f"{100 * s51:g}u")
        .replace("amp dac 47u", f"amp dac {47 * s413:g}u")
        .replace("cout=47u", f"cout={47 * s414:g}u")
    )
    if mode == "send":
        deck = deck.replace("36.5k", "18.25k")
    # Timer voltage in seconds. Model the earliest threshold, no rising hysteresis.
    # Short the timing integrator when the rail is low. This is a behavioural
    # time gate, not a model of the physical CT pin or its discharge rate.
    deck = (
        deck.split("Vrelay ctrl")[0].replace("connect=6", f"hold={hold}")
        + """
Breset clear 0 V=0.3969-v(sense)
Sreset clock 0 clear 0 reset
.model reset SW(ron=0.00001 roff=1e12 vt=0 vh=0.00001)
Istart 0 clock 1
Cclock clock 0 1 IC=0
Rleak clock 0 1g
S1 wet out clock 0 contact
.model contact SW(ron=0.1 roff=1e12 vt={hold} vh=1u)
Rload out 0 10k
.options method=gear reltol=0.00001 itl4=1000
.tran 0.25m {hold+5}
.meas tran good WHEN v(sense)=0.3969 RISE=1
.meas tran close_at WHEN v(clock)={hold} RISE=1
.meas tran pos MAX v(out)
.meas tran neg MIN v(out)
.end
"""
    )
    # Set the timer to zero during the pre-event operating point.
    deck = deck.replace(
        "Breset clear 0 V=0.3969-v(sense)",
        "Vinit init 0 PWL(0 1 0.25 1 0.25001 0)\nBreset clear 0 V=max(v(init)-0.5,0.3969-v(sense))",
    )
    deck = deck.replace("0.3969", str(threshold))
    path = folder / "recovery.cir"
    path.write_text(deck)
    proc = subprocess.run(["ngspice", "-n", "-b", path], capture_output=True, text=True)
    log = proc.stdout + proc.stderr
    results = {k: float(v) for k, v in re.findall(r"^(good|close_at|pos|neg)\s*=\s*([0-9.eE+-]+)", log, re.M)}
    if proc.returncode or len(results) != 4 or "aborted" in log.lower():
        raise RuntimeError((mode, target, profile, s51, s413, s414, hold, log[-1100:]))
    elapsed = results["close_at"] - results["good"]
    assert abs(elapsed - hold) < 0.002, (elapsed, hold, results)
    return max(abs(results["pos"]), abs(results["neg"])), results["good"]


def simulate():
    template = (ROOT.parent / "c08/startup.cir").read_text()
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for params in itertools.product(
            ("master", "send"), (22.1, 24.65), ("late", "dip", "outage"), *(3 * [(0.8, 1.2)])
        ):
            cases = [run(Path(tmp), template, *params, hold) for hold in (0.55, MIN_HOLD)]
            row = dict(
                zip(
                    ["mode", "rail_V", "profile", "C51_scale", "C413_scale", "C414_scale"],
                    params,
                    strict=True,
                )
            )
            row.update(sense_good_s=cases[1][1], early_peak_V=cases[0][0], held_peak_V=cases[1][0])
            rows.append(row)
    return rows


def summarize(rows):
    assert len(rows) == 96
    peaks = [float(r["held_peak_V"]) for r in rows]
    assert all(math.isfinite(v) and 0 <= v < 0.005 for v in peaks)
    failing = sum(float(r["early_peak_V"]) > 0.005 for r in rows)
    assert failing > 0
    return dict(
        cases=len(rows),
        comparison_550ms_over_5mV=failing,
        minimum_qualified_hold_s=MIN_HOLD,
        maximum_qualified_hold_s=MAX_HOLD,
        worst_held_peak_V=max(peaks),
    )


COLD_HOLD = 12.5
# Conservative nominal sense voltage accounting for +2% threshold, 3% hysteresis,
# 0.2% divider errors and up to 25 nA input current.
SENSE_LIMIT = 0.428


def cold():
    return c14_spice.simulate(COLD_HOLD, SENSE_LIMIT, "B51leak vmid 0 I=35u*min(1,max(0,v(vmid)))\n")


def cold_summary(rows):
    result = c14_spice.summarize(rows)
    latest = max(r["qualified_s"] for r in rows)
    assert latest + MAX_HOLD < COLD_HOLD
    return dict(
        **result,
        upper_sense_screen_V=SENSE_LIMIT,
        C51_leakage_screen_uA=35,
        latest_sense_s=latest,
        cold_hold_s=COLD_HOLD,
        minimum_boot_slack_s=round(COLD_HOLD - latest - MAX_HOLD, 6),
    )


def save(name, rows):
    with (ROOT / name).open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    starts = cold()
    print(cold_summary(starts))
    save("startup.csv", starts)
    rows = simulate()
    print(summarize(rows))
    save("recovery.csv", rows)
