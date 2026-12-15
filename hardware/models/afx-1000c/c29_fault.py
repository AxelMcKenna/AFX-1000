"""Behavioural C29 load switch with timed overcurrent shutdown and downstream UV."""

import csv
import itertools
import re
import subprocess
import tempfile
from pathlib import Path

import c28_fault as previous
from c17_design import write
from c27_fault import FIELDS, VALUES
from c29_design import ROOT

HEALTHY = ("normal", "off_on", "slow_start")


VALUES = (*VALUES, "final_insert", "timer_peak", "branch_max")


def settings():
    for rev, *params in previous.settings():
        if rev == "C28":
            yield ("C29", *params)
    for v, c, corner in itertools.product((4.55, 5.45), (50, 108), ("early", "late")):
        for mode in (
            "cold_8",
            "run_8",
            "cold_10",
            "run_10",
            "cold_15",
            "run_15",
            "inrush",
            "excess_cap",
            "excess_start",
        ):
            yield "C29", mode, v, c, 0.420, corner
            if mode in ("cold_10", "run_10"):
                yield "60k4_control", mode, v, c, 0.420, corner


def deck(rev, mode, v, uf, d, corner):
    # Resistive cases use the fault as the whole load, without a healthy load
    # in parallel. Place the fault at J3 so a harness short is covered too.
    cold, running = mode.startswith("cold_"), mode.startswith("run_")
    charge = mode in ("inrush", "excess_cap", "excess_start")
    parent = "normal" if charge else "short" if cold or running else mode
    s = previous.deck("C28", parent, v, uf, d, corner).replace("C28 ", "C29 ", 1)
    s = s.replace("R24 reg uvi", "R24 post uvi")
    early = corner == "early"
    limit, delay = (0.385, 0.003) if early else (0.494, 0.011)
    if rev == "C29":
        limit = 0.362 if early else 0.456
    # Charge an upper envelope at the connector for the normal inrush screen.
    # Reverse protection, current spikes and thermal behaviour require hardware.
    cap = 220 if mode == "excess_cap" else 125
    load = next(line for line in s.splitlines() if line.startswith("Bload"))
    new = load.replace("reg", "post")
    if charge:
        startup = 0.158 if mode == "excess_start" else 0.125
        new = f"Bload post 0 I={startup}*min(1,max(0,v(post)*10))"
    if cold or running:
        r = int(mode.split("_")[1])
        new = f"Rfixed post 0 {r}" if cold else f"Bload post 0 I=v(post)*((1-v(trouble))*.02+v(trouble)/{r})"
    # Integrate only continuous overload time. Hold the local latch until
    # REG5 collapses. UVLO and reset thresholds here are illustrative.
    switch = f"""
Cout post 0 {cap}u
Bclip clip 0 V=u(v(reg)-2.5)*u(v(reg)-v(post)-{limit * 0.135})
Bflow reg post I=u(v(reg)-2.5)*u(.5-v(tripped))*min({limit},max(0,(v(reg)-v(post))/.135))
Bcharge 0 dur I=1u*v(clip)*u(.5-v(tripped))
Cdur dur 0 1u
Rdur dur 0 1e12
Bzero z 0 V=5*(1-v(clip))*u(.5-v(tripped))
Sclear dur 0 z 0 zero
Bstore hold 0 V=u(v(reg)-1)*max(u(v(dur)-{delay}),u(v(tripped)-.5))
Rstore hold tripped 100
Cstore tripped 0 1n
Bamps amps 0 V=u(v(reg)-2.5)*u(.5-v(tripped))*min({limit},max(0,(v(reg)-v(post))/.135))
"""
    stop = 3.64 if mode == "off_on" else 0.74
    return s.replace(load, new + switch).replace(
        ".end",
        f"""
.meas tran final_insert FIND v(post) AT={stop}
.meas tran timer_peak MAX v(dur)
.meas tran branch_max MAX v(amps)
.end""",
    )


def run(args, make_deck=deck):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "case.cir"
        path.write_text(make_deck(*args))
        p = subprocess.run(["ngspice", "-b", path], text=True, capture_output=True)
        log = p.stdout + p.stderr
        row = dict(zip(FIELDS, args, strict=True))
        for k in VALUES:
            m = re.search("^" + k + r"\s*=\s*([-0-9.eE+]+)", log, re.M)
            if not m and k != "kill_at":
                raise ValueError((args, log[-1000:]))
            row[k] = float(m[1]) if m else 0
        return row


def check(spice=False, save=False, *, root=ROOT, cases=settings, simulate=run):
    path = root / "transient.csv"
    if spice:
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(4) as pool:
            live = list(pool.map(simulate, cases()))
        if save:
            write(path, live)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 288
    healthy = latched = prior_missed = 0
    controls = {}
    peaks = []
    cold = []
    charge = []
    for i, (raw, args) in enumerate(zip(rows, cases(), strict=True)):
        assert tuple(raw[k] for k in FIELDS) == tuple(map(str, args))
        if spice:
            assert all(abs(live[i][k] - float(raw[k])) < 1e-6 for k in VALUES)
        rev, mode, _, _, _, edge = args
        r = {k: float(raw[k]) for k in VALUES}
        killed = r["latched"] > 4
        if rev == "60k4_control":
            prior_missed += int(not killed)
            continue
        peaks.append(r["peak"])
        assert r["peak"] < 5.5 and r["branch_max"] <= (0.362001 if edge == "early" else 0.456001), raw
        if mode in ("cold_15", "run_15", "excess_start", "excess_cap"):
            controls[mode] = controls.get(mode, 0) + int(killed)
            continue
        if mode in (*HEALTHY, "inrush"):
            assert r["latched"] < 0.1 and r["recovery"] > 5 and r["final_insert"] > 5, raw
            if mode == "inrush":
                charge.append(r["timer_peak"] * 1e3)
                assert r["timer_peak"] < 0.003
            if mode != "off_on":
                assert r["kill_at"] == 0 and r["armed"] > 4
            healthy += 1
        else:
            assert killed and r["enable_max"] < 0.4 and r["commanded"] < 0.45 and r["final_insert"] < 0.1, raw
            if mode in ("startup_short", "missing_short", "cold_8", "cold_10"):
                assert 0.130 < r["kill_at"] < 0.43, raw
                cold.append(r["kill_at"] * 1000)
            elif mode.startswith("run_"):
                assert 0.510 <= r["kill_at"] < 0.523, raw
            elif mode.startswith("tap_"):
                assert r["armed"] > 4
            elif mode.endswith("open"):
                assert 5.37 < r["peak"] < 5.43, raw
            latched += 1
    assert (healthy, latched, prior_missed) == (56, 184, 8)
    assert controls["run_15"] == 0 and controls["excess_cap"] > 0, controls
    return dict(
        total=len(rows),
        qualification=healthy + latched,
        healthy=healthy,
        latched=latched,
        stress_trips_per_8=controls,
        prior_missed_per_16=prior_missed,
        max_reg_V=max(peaks),
        cold_fault_trip_ms=[round(min(cold), 4), round(max(cold), 4)],
        longest_inrush_limit_ms=round(max(charge), 5),
    )


if __name__ == "__main__":
    print(check(True, True))
