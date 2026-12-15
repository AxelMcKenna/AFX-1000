"""C27 RC and falling READY trip, with matched C26 negative controls in ngspice."""

import csv
import itertools
import re
import subprocess
import tempfile
from pathlib import Path

from c17_design import write
from c26_fault import MODES
from c26_fault import deck as base
from c27_design import ROOT

EXTRA = ("missing_short", "ready_dips")
FIELDS = ("revision", "mode", "protected_V", "uF", "supervisor_s", "arm_corner")
VALUES = ("peak", "steady", "enable_max", "recovery", "latched", "armed", "commanded", "kill_at")
HEALTHY = ("normal", "off_on")


def settings():
    for mode, v, c, d in itertools.product(MODES + EXTRA, (4.55, 5.45), (50, 108), (0.18, 0.42)):
        for corner in ("early", "late"):
            yield ("C27", mode, v, c, d, corner)
        if mode in EXTRA:
            yield ("C26", mode, v, c, d, "prior")


def deck(rev, mode, supply, uf, delay, corner):
    # Keep converter, discharge and fault models identical. A full manual
    # reset lasts 2.5 seconds. A tap lasts 10 ms. Main events at 510 ms.
    analog = {"missing_short": "startup_short", "ready_dips": "normal"}.get(mode, mode)
    s = base(analog, supply, uf, delay)

    def line(prefix, replacement):
        nonlocal s
        (old,) = [l for l in s.splitlines() if l.startswith(prefix)]
        s = s.replace(old, replacement)

    line("C26 ", f"{rev} {mode} {supply}V {uf}u {delay}s {corner}")
    if mode == "off_on":
        line(
            "Vsw ",
            f"Vsw run 0 PWL(0 0 .001 0 .001001 {supply} .489 {supply} .489001 0 2.989 0 2.989001 {supply})",
        )
        line(
            "Vready ",
            f"Vready cmd 0 PWL(0 0 {delay + 0.06} 0 {delay + 0.060001} 1 .6 1 .600001 0 {3.049 + delay} 0 {3.049001 + delay} 1)",
        )
        s = s.replace("1.2\n.meas", "3.65\n.meas").replace("1.19\n", "3.64\n")
        assert ".tran 20u 3.65" in s and "AT=3.64" in s
    if mode == "missing_short":
        line("Vready ", "Vready cmd 0 0")
        line("Vevent ", "Vevent trouble 0 1")
    if mode == "ready_dips":
        # Three READY-only interruptions. A regulator that rides through
        # these does not produce a comparator fault on the insert.
        # Allow a complete supervisor requalification after each 20 ms disturbance.
        times = [0.51 + i * (delay + 0.10) for i in range(3)]
        pulses = "".join(
            f" {t} 1 {t + 0.000001} 0 {t + delay + 0.02} 0 {t + delay + 0.020001} 1" for t in times
        )
        s = s.replace(".tran 20u 0.75\n", ".tran 20u 2.20\n").replace("0.74\n", "2.19\n")
        assert ".tran 20u 2.20" in s and "AT=2.19" in s
        line("Vready ", f"Vready cmd 0 PWL(0 0 {delay + 0.06} 0 {delay + 0.060001} 1{pulses})")
    if rev == "C26":
        return s
    early = corner == "early"
    r, cap, leak, rise, fall = (28269.5, 5, -6, 0.40, 0.24) if early else (29130.5, 12, 6, 0.69, 0.46)
    # Model Schmitt behaviour with a voltage-controlled switch. A short
    # pulse from a delayed READY copy represents the flip-flop clock event.
    line(
        "* When READY",
        f"""R34 run timer {r}
C34 timer 0 {cap}u
Ileak timer 0 {leak}u
Sarm prot set2 timer 0 sch
.model sch sw(ron=10 roff=1e12 vt={supply * (rise + fall) / 2} vh={supply * (rise - fall) / 2})
Rlow set2 0 1Meg
Redge ready last 1k
Cedge last 0 1n
Bedge edge 0 V=u(v(last)-2)*u(1-v(ready))""",
    )
    line("Barm ", "Barm a 0 V=v(prot)*max(u(v(set2)-2),v(rst)*u(v(uv_arm)-2))")
    line("Btrip ", "Btrip latch 0 V=v(prot)*max(u(.2*v(prot)-v(bad)),v(rst)*max(v(edge),u(v(kill)-2)))")
    return s


def run(args):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "case.cir"
        path.write_text(deck(*args))
        p = subprocess.run(["ngspice", "-b", path], text=True, capture_output=True)
        log = p.stdout + p.stderr
        row = dict(zip(FIELDS, args, strict=True))
        for k in VALUES:
            m = re.search("^" + k + r"\s*=\s*([-0-9.eE+]+)", log, re.M)
            if not m and not (k == "kill_at" and (args[0] == "C26" or args[1] in HEALTHY)):
                raise ValueError((args, log[-1000:]))
            row[k] = float(m[1]) if m else 0
        return row


def check(spice=False, save=False):
    path = ROOT / "transient.csv"
    if spice:
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(4) as pool:
            live = list(pool.map(run, settings()))
        if save:
            write(path, live)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    peak = latched = healthy = prior = 0
    short = []
    for i, (raw, args) in enumerate(zip(rows, settings(), strict=True)):
        assert tuple(raw[k] for k in FIELDS) == tuple(map(str, args))
        r = {k: float(raw[k]) for k in VALUES}
        if spice:
            assert all(abs(live[i][k] - v) < 1e-6 for k, v in r.items())
        rev, mode, *_ = args
        if rev == "C26":
            assert r["kill_at"] == 0 and r["latched"] < 0.1 and r["enable_max"] > 4
            assert r["recovery"] < 1 if mode == "missing_short" else r["recovery"] > 5
            prior += 1
            continue
        peak = max(peak, r["peak"])
        assert r["peak"] < 5.5
        if mode.endswith("open"):
            assert 5.37 < r["peak"] < 5.43
        if mode in HEALTHY:
            assert r["latched"] < 0.1 and r["recovery"] > 5, raw
            if mode == "normal":
                assert r["kill_at"] == 0 and r["armed"] > 4
            healthy += 1
        else:
            assert r["latched"] > 4 and r["enable_max"] < 0.4 and r["commanded"] < 0.45, raw
            if mode in ("missing_short", "startup_short"):
                short.append(r["kill_at"])
                assert 0.060 < r["kill_at"] < 0.55
            if mode == "ready_dips":
                assert 0.51 <= r["kill_at"] < 0.51001
            latched += 1
        if not mode.startswith(("startup", "missing")):
            assert r["steady"] > 5
    assert (healthy, latched, prior) == (32, 128, 16)
    return dict(
        cases=healthy + latched,
        latched=latched,
        healthy=healthy,
        prior_misses=prior,
        max_reg_V=peak,
        cold_short_trip_ms=[min(short) * 1000, max(short) * 1000],
    )


if __name__ == "__main__":
    print(check(True, True))
