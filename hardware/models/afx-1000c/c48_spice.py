"""Independent time-domain cross-check of the C48B display calculation with ngspice."""

import csv
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from c48_power import BASE, NAMES, ROOT, H


def simulate(layout, counts, stress, directory):
    old = layout == "inline"
    # Literal R values from the two copper mesh resolutions, mOhm.
    if stress:
        contact, lead, bulk, esr, esl, local, board = 10, 600, 564, 20, 30, 24, 120
        common, tap, trace = 0.934122, 8.910971, 139.225423
        if old:
            trace = 140.494284
    else:
        contact, lead, bulk, esr, esl, local, board = 20, 300, 470, 56, 10, 12, 60
        common, tap, trace = 0.957117, 8.899118, 142.159736
        if old:
            trace = 143.448775
    lead_r = 25.7 if layout == "cord" else 28.4
    # A zero-volt source senses current between the tap and the display in the inline design.
    tap_node = "wire" if old else "panel"
    pulses = "\n".join(
        f"I{n} led 0 PULSE(0 {count * 15}m {n * 8.5}u 8n 8n 7.992u 51u)"
        for n, count in enumerate(counts)
        if count
    )
    deck = f"""Display ripple, {layout}
Vstar star 0 DC 5.1
Rwire star w {lead_r}m
Lwire w wire {lead}n
Vmate wire probe 0
Rmate probe panel {2 * contact + (0 if old else common)}m
Rbulk {tap_node} b {esr + (0 if old else tap)}m
Lbulk b c {esl}n
Cbulk c 0 {bulk}u
Rboard panel p {trace}m
Lboard p led {board}n
Rcer led l 10m
Lcer l t 2n
Ccer t 0 {local}u
{pulses}
.options reltol=1e-6
.control
set wr_singlescale
set numdgt=14
tran 5n 1020u 968u 20n
wrdata trace.dat i(Vmate) v(led) i(Lbulk) i(Vstar)
quit
.endc
.end
"""
    (directory / "test.cir").write_text(deck)
    subprocess.run(["ngspice", "-b", "test.cir"], cwd=directory, stdout=subprocess.DEVNULL, check=True)
    t, *signals = np.loadtxt(directory / "trace.dat", unpack=True)
    assert t[0] < 969e-6 and t[-1] >= 1019.999e-6
    grid = 969e-6 + np.arange(10200) * 5e-9
    waves = np.array([np.interp(grid, t, s) for s in signals])
    ac = np.sqrt(2) * 1000 * abs(np.fft.rfft(waves, axis=1)[:, H]) / len(grid)
    return np.r_[ac[:2, 0], np.linalg.norm(ac, axis=1)]


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def check():
    patterns = rows(BASE / "c46/scan.csv")
    peaks = []
    with tempfile.TemporaryDirectory() as folder:
        for target in rows(ROOT / "scan-reference.csv") + rows(ROOT / "scan-pairs.csv"):
            stress = "metric" in target
            if stress and target["metric"] != "feed_band_mA":
                continue
            if not stress and (target["controls"], target["selection"]) != ("basic", "max_scan"):
                continue
            (frame,) = [p for p in patterns if all(p[k] == target[k] for k in ("controls", "selection"))]
            counts = [int(frame[f"row{i}"]) for i in range(6)]
            for layout in ["inline", target["layout"]] if stress else [target["layout"]]:
                actual = simulate(layout, counts, stress, Path(folder))
                if stress:
                    key = "inline_rms" if layout == "inline" else "new_rms"
                    error = abs(actual[-1] / float(target[key]) - 1)
                else:
                    error = max(abs(actual / np.array([float(target[n]) for n in NAMES]) - 1))
                print(layout, frame["selection"], f"max relative difference {error:.5%}")
                assert error < 0.001
                peaks.append(error)
    assert len(peaks) == 7


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
