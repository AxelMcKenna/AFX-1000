"""C28 with a filtered RUN monitor. Use the same behavioural converter as C27."""

import csv
import itertools
import math
import re
import subprocess
import tempfile
from pathlib import Path

from c17_design import write
from c26_fault import MODES
from c27_fault import EXTRA, FIELDS, VALUES
from c27_fault import deck as baseline
from c28_design import ROOT

HEALTHY = ("normal", "off_on", "slow_start")


def settings():
    for mode, v, c, d in itertools.product(
        MODES + EXTRA + ("slow_start",), (4.55, 5.45), (50, 108), (0.180, 0.420)
    ):
        for corner in ("early", "late"):
            yield ("C28", mode, v, c, d, corner)
            if mode == "slow_start":
                yield ("C27", mode, v, c, d, corner)

    for v, width, corner in itertools.product((4.55, 5.45), (10, 15, 20, 25, 30, 40), ("early", "late")):
        for revision in ("C28", "shared_reset"):
            yield revision, f"tap_{width}ms", v, 50, 0.42, corner


def deck(rev, mode, v, uf, d, corner):
    if mode.endswith("ms"):
        width = int(mode[4:-2])
        start = 0.499 - width * 0.001
        return (
            deck(rev, "tap_short", v, uf, d, corner)
            .replace(".489 ", f"{start:.6f} ")
            .replace(".489001 ", f"{start + 0.000001:.6f} ")
            .replace("tap_short", mode)
        )
    s = baseline("C27", "normal" if mode == "slow_start" else mode, v, uf, d, corner)
    if mode == "slow_start":
        # 110 ms delay after RUN for a stressed main and insert startup.
        s = s.replace(
            "Bvana vana 0 V=v(prot)*v(live)",
            "Vstart ramp 0 PWL(0 0 .111 0 .111001 1)\nBvana vana 0 V=v(prot)*v(live)*v(ramp)",
        )
        s = s.replace("normal", "slow_start")
    if rev == "C27":
        return s
    s = (
        s.replace("C27 ", "C28 ")
        .replace("R4 on 0 470k", "R4 on 0 150k\nR36 on main 365k\nCpin main 0 20p")
        .replace("u(v(on)-1.15)", "u(v(main)-1.15)")
    )
    if rev == "C28":
        # The second latch remains armed as long as STAR5 is live.
        s = s.replace("Barm a 0", "R37 vana keep 33k\nCkeep keep 0 20p\nBarm a 0").replace(
            "v(rst)*u(v(uv_arm)-2)", "u(v(keep)-.5*v(prot))*u(v(uv_arm)-2)"
        )
        assert "u(v(keep)" in s
    if mode == "startup_open":
        # Recenter the 20 ns solver grid on the revised enable crossing.
        z = 60400 * 150000 / 210400
        t = 0.001 - z * 1e-6 * math.log1p(-1.15 * 60400 / (v * z))
        s = (
            s[: s.index("Vgrid")]
            + "Vgrid grid 0 PWL(0 0"
            + "".join(f"\n+ {t - 50e-6 + k * 20e-9:.12f} {k % 2}" for k in range(17500))
            + ")\n"
            + s[s.index("Vprot") :]
        )
    early = corner == "early"
    r, c, p, leak, th, hys, wait, rise, fall = (
        (6707.85, 5, 69121.5, -6, 2.93 * 0.98, 0.009, 0.130, 0.40, 0.24)
        if early
        else (6912.15, 12, 67078.5, 6, 2.93 * 1.02, 0.015, 0.270, 0.69, 0.46)
    )
    # U14 timer integrates one volt per second only above the voltage threshold.
    # Fast discharge of elapsed models cancellation, not physical propagation.
    return (
        s[: s.index("R34 run")]
        + f"""R34 run filt {r}
C34 filt 0 {c}u
Iidle filt 0 2u
R35 filt deadline {p}
Ileak deadline 0 {leak}u
Cload deadline 0 10p
Sgood prot good filt 0 sense
.model sense sw(ron=1 roff=1e12 vt={th * (1 + hys / 2)} vh={th * hys / 2})
Rgood good 0 1Meg
Btime 0 elapsed I=1u*u(v(good)-2)
Ctime elapsed 0 1u
Rtime elapsed 0 1e12
Breset reset 0 V=5*u(2-v(good))
Szero elapsed 0 reset 0 zero
.model zero sw(ron=1 roff=1e12 vt=2 vh=.1)
Bwait pending 0 V=5*u({wait}-v(elapsed))
Sod deadline 0 pending 0 sink
Sarm prot set2 deadline 0 sch
.model sch sw(ron=10 roff=1e12 vt={v * (rise + fall) / 2} vh={v * (rise - fall) / 2})
Rlow set2 0 1Meg
"""
        + s[s.index("Redge ready") :]
    )


def run(args):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "case.cir"
        path.write_text(deck(*args))
        p = subprocess.run(["ngspice", "-b", path], text=True, capture_output=True)
        log = p.stdout + p.stderr
        row = dict(zip(FIELDS, args, strict=True))
        for k in VALUES:
            m = re.search("^" + k + r"\s*=\s*([-0-9.eE+]+)", log, re.M)
            if not m and not (k == "kill_at" and (args[1] in HEALTHY or args[0] == "shared_reset")):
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
    misses = 0
    for i, (raw, args) in enumerate(zip(rows, settings(), strict=True)):
        assert tuple(raw[k] for k in FIELDS) == tuple(map(str, args))
        r = {k: float(raw[k]) for k in VALUES}
        if spice:
            assert all(abs(live[i][k] - v) < 1e-6 for k, v in r.items())
        rev, mode, *_ = args
        if rev == "C27":
            assert (r["latched"] > 4) == (args[-1] == "early")
            prior += int(r["latched"] > 4)
            continue
        if rev == "shared_reset":
            if r["latched"] < 0.1:
                assert r["armed"] < 0.1 and r["recovery"] > 5
                misses += 1
            continue
        peak = max(peak, r["peak"])
        assert r["peak"] < 5.5
        if mode.endswith("open"):
            assert 5.37 < r["peak"] < 5.43, raw
        if mode in HEALTHY:
            assert r["latched"] < 0.1 and r["recovery"] > 5, raw
            if mode != "off_on":
                assert r["kill_at"] == 0 and r["armed"] > 4
            healthy += 1
        else:
            assert r["latched"] > 4 and r["enable_max"] < 0.4 and r["commanded"] < 0.45, raw
            if mode in ("missing_short", "startup_short"):
                short.append(r["kill_at"])
                assert 0.130 < r["kill_at"] < 0.43
            if mode == "ready_dips":
                assert 0.51 <= r["kill_at"] < 0.51001
            if mode.startswith("tap_"):
                assert r["armed"] > 4
            latched += 1
        if not mode.startswith(("startup", "missing")):
            assert r["steady"] > 5
    assert (healthy, latched, prior) == (48, 152, 8) and misses == 8
    return dict(
        cases=healthy + latched,
        latched=latched,
        healthy=healthy,
        prior_early_trips=prior,
        shared_reset_misses=misses,
        max_reg_V=peak,
        cold_short_trip_ms=[min(short) * 1000, max(short) * 1000],
    )


if __name__ == "__main__":
    print(check(True, True))
