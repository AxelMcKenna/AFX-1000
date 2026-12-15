"""Gate/RC model. The converter, supervisors and switch models are behavioural."""

import csv
import itertools
import math
import re
import subprocess
import tempfile
from pathlib import Path

from c17_design import write
from c26_design import ROOT

MODES = ("normal", "open", "startup_open", "startup_short", "short", "dip", "tap_short", "off_on")


def settings():
    return itertools.product(MODES, (4.55, 5.45), (50, 108), (0.180, 0.420))


def deck(mode, supply, uf, ready_delay):
    # Independent supply remains present. Use prescribed READY including the U7
    # delay, after a 60 ms allowance for U1 enable and its soft start.
    event = 0.51
    first = ready_delay + 0.06
    run = f"PWL(0 0 .001 0 .001001 {supply})"
    if mode in ("tap_short", "off_on"):
        end = 0.499 if mode == "tap_short" else 0.68
        run = f"PWL(0 0 .001 0 .001001 {supply} .489 {supply} .489001 0 {end} 0 {end + 0.000001} {supply})"
    # A full off interval restarts the supervisor timer. In the tap case
    # V(on) never falls through UVLO and READY stays asserted.
    second = ""
    if mode == "off_on":
        second = f" .60 1 .600001 0 {0.74 + ready_delay} 0 {0.740001 + ready_delay} 1"
    stop = 1.20 if second else 0.75
    drive = "0"
    if mode not in ("normal", "off_on"):
        t = 0.0001 if mode.startswith("startup") else event
        # Remove fault after 40 ms for running faults. The latch must persist.
        drive = f"PWL(0 0 {t} 0 {t + 1e-9} 1 .55 1 .550001 0)"
    open_fb = int(mode.endswith("open"))
    short = int(mode.endswith("short"))
    dip = int(mode == "dip")
    # The normal 20 us output interval undersamples a runaway. Force breakpoints
    # before turn-on and throughout its rise, or around a live FB failure.
    refine = ""
    if open_fb:
        z = 60400 * 470000 / 530400
        turn = 0.001 - z * 1e-6 * math.log1p(-1.15 * 60400 / (supply * z))
        begin, width = (turn - 50e-6, 350e-6) if mode == "startup_open" else (event - 1e-6, 20e-6)
        refine = (
            "Vgrid grid 0 PWL(0 0"
            + "".join(f"\n+ {begin + k * 20e-9:.12f} {k % 2}" for k in range(int(width / 20e-9)))
            + ")"
        )
    return f"""C26 {mode} PROTECTED {supply} Ceff {uf} READY delay {ready_delay}
{refine}
Vprot prot 0 {supply}
Vsw run 0 {run}
Vevent trouble 0 {drive}
Vready cmd 0 PWL(0 0 {first} 0 {first + 0.000001} 1{second})
R3 run on 60.4k
R4 on 0 470k
C1 on 0 1u
R32 run clear 33k
C24 clear 0 100n
* HCS74 asynchronous set dominates clear for Q. Both /Q pins unused.
* When READY persists through a switch tap, channel 2 remains set.
Bclr rst 0 V=u(v(clear)-0.5*v(prot))
Bmaster live 0 V=u(v(on)-1.15)*(1-{dip}*v(trouble))
Bready ready 0 V=v(prot)*v(cmd)*v(live)
Barm a 0 V=v(prot)*max(u(v(ready)-3.33),v(rst)*u(v(uv_arm)-2))
Ra a uv_arm 100
Ca uv_arm 0 180p
* Upstream reference initialised. Separate UV and OV sensing.
Vref ref 0 2.50625
R22 reg ovi 10020
R23 ovi 0 8942.08
Covi ovi 0 12p
R24 reg uvi 100k
R25 uvi 0 100k
R26 prot uvi 1Meg
R27 uv_arm uvr 180k
R28 uvr 0 124k
Cuvi uvi 0 12p
Cuvr uvr 0 12p
* Allow 7 mV error and another 20 mV of adverse overdrive before OV detection.
Bjudge cmp 0 V=max(u(v(ovi)-v(ref)-.027),u(v(uvr)-v(uvi)))
Rlag cmp cd 1k
Clag cd 0 300p
Sdet bad 0 cd 0 sink
.model sink sw(ron=40 roff=1e12 vt=.5 vh=.01)
R29 prot bad 2490
Cbad bad 0 40p
Btrip latch 0 V=v(prot)*max(u(.2*v(prot)-v(bad)),v(rst)*u(v(kill)-2))
* R33 plus assumed output impedance.
Rgate latch kill 100
Cgate kill 0 400p
* Open-drain outputs. Main eFuse control and separate local inhibition of U4.
Sdump dump 0 kill 0 od
R31 dump on 220
.model od sw(ron=18 roff=1e12 vt=3 vh=.05)
Bvana vana 0 V=v(prot)*v(live)
R30 vana en 68100
Cen en 0 20p
Sinhibit en 0 kill 0 od
* Model switch-off tail by low-passing the on signal. L1 residual and ringing
* are accounted separately in c26_window, not included in this waveform.
Ben active 0 V=u(v(en)-.4)
Rtail active pwm 1k
Ctail pwm 0 450p
Bsource 0 reg I=u(v(pwm)-.5)*min(2.5,max(0,(5.17+{open_fb}*v(trouble)*10-v(reg))*3))
Cbank reg 0 {uf}u
* A cold or running short represented by a 0.2 ohm fixture and a limited
* source. A supply dip uses a shorter discharge time via the load.
Bload reg 0 I=v(reg)*(.020+{short}*5*v(trouble)+{dip}*.3*v(trouble))
.options method=gear
.tran 20u {stop}
.meas tran peak MAX v(reg)
.meas tran kill_at WHEN v(kill)=3 RISE=1
.meas tran steady FIND v(reg) AT=.485
.meas tran enable_max MAX v(en) FROM=.60 TO={stop - 0.01}
.meas tran recovery FIND v(reg) AT={stop - 0.01}
.meas tran latched FIND v(kill) AT={stop - 0.01}
.meas tran armed FIND v(uv_arm) AT=.504
.meas tran commanded FIND v(on) AT={stop - 0.01}
.end
"""


def simulate():
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "case.cir"
        for args in settings():
            path.write_text(deck(*args))
            proc = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True)
            log = proc.stdout + proc.stderr
            row = dict(zip(("mode", "protected_V", "uF", "supervisor_s"), args))
            for key in (
                "peak",
                "steady",
                "enable_max",
                "recovery",
                "latched",
                "armed",
                "commanded",
                "kill_at",
            ):
                match = re.search("^" + key + r"\s*=\s*([-0-9.eE+]+)", log, re.M)
                if not match and not (key == "kill_at" and args[0] in ("normal", "off_on")):
                    raise ValueError((args, log[-950:]))
                row[key] = float(match[1]) if match else 0
            rows.append(row)
    return rows


def check(spice=False, save=False):
    path = ROOT / "transient.csv"
    if spice:
        live = simulate()
        if save:
            write(path, live)
    with path.open() as f:
        rows = [{k: v if k == "mode" else float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    for i, (r, args) in enumerate(zip(rows, settings(), strict=True)):
        assert tuple(r[k] for k in ("mode", "protected_V", "uF", "supervisor_s")) == args
        if spice:
            for k, v in r.items():
                assert live[i][k] == v if k == "mode" else abs(live[i][k] - v) < 1e-6
        assert r["peak"] < 5.5, r
        if r["mode"].endswith("open"):
            assert 5.37 < r["peak"] < 5.43, r
        if r["mode"] in ("normal", "off_on"):
            assert r["latched"] < 0.1 and r["recovery"] > 5 and r["kill_at"] == 0, r
        else:
            assert r["latched"] > 4 and r["enable_max"] < 0.4 and r["commanded"] < 0.45, r
        if not r["mode"].startswith("startup"):
            assert r["steady"] > 5, r
        if r["mode"] == "tap_short":
            assert r["armed"] > 4, r
    return dict(
        cases=len(rows), latched=sum(r["latched"] > 4 for r in rows), max_reg_V=max(r["peak"] for r in rows)
    )


if __name__ == "__main__":
    print(check(True, True))
