"""Check the first 1.9 V at W.U1, before the regulator can start. V, A, s and F."""

import subprocess
import tempfile
from pathlib import Path

import numpy as np

from .network import NODES

TRIP = 3334 / (1300 * 1.002) * 0.88
EXIT = 1.9


def amps(extra):
    return np.array([0.85136, 0.030, 0.020 + extra, 0.0])


def knees(profile):
    seed, other = profile
    return np.array([seed, other, other, other])


def equilibrium(z, knee, fold, extra, exit_v=EXIT):
    # With C open and each load at its own local voltage, solve the four
    # fixed-point equations. The map is a contraction for this sweep.
    knee = knees(knee)
    maximum = amps(extra)
    assert np.max(np.abs(z).sum(axis=1) * maximum / knee) < 0.2
    i = maximum.copy()
    for _ in range(30):
        v = exit_v - z @ i
        i = maximum * np.clip(v / knee, 0, 1)
    assert max(abs(v - (exit_v - z @ i))) < 1e-12
    return dict(
        seed_v=v[0],
        display_v=v[1],
        load_mA=sum(i) * 1000,
        headroom_mA=(TRIP * fold - sum(i)) * 1000,
        critical_pct=100 * sum(i) / TRIP,
    )


def circuit(z, knee, fold, extra, stress, step, *, trip=TRIP, duration=None, loads=None):
    # Controller input storage is a sensitivity. Move the 10.1 uF shown
    # behind the onboard diode to VIN and allow +20% in the fast case.
    top, rise, caps, esr = (
        (5.355, 0.010, [12.12, 28.8, 31.32, 564], 0.020)
        if stress
        else (4.55, 0.05846, [10.1, 12, 20, 376], 0.056)
    )
    stop = 0.160 if knee == (1.7, 1.9) and fold == 0.4 else rise * 2.50 / top + 0.012
    if duration is not None:
        stop = duration
    maximum = amps(extra) if loads is None else loads
    lines = [
        "C53 average early slew. Synthetic current ceiling held through the entire run.",
        f"Vcmd cmd 0 PWL(0 0 {rise * 2.50 / top} 2.50)",
        f"Blim 0 bus I=min({fold * trip},max(0,(v(cmd)-v(bus))/.01))",
    ]
    for i, name in enumerate(NODES):
        # Each controlled voltage source contributes Zij * Ij in series.
        last = "bus"
        for j, ref in enumerate(NODES):
            node = f"x{i}_{j}"
            lines.append(f"H{i}_{j} {last} {node} V{ref} {z[i, j]}")
            last = node
        lines.append(f"V{name} {last} {name} 0")
        if name == "bulk":
            lines.append(f"Resr bulk storage {esr}")
            node = "storage"
        else:
            lines.append(f"B{name} {name} 0 I={maximum[i]}*min(1,max(0,v({name})/{knees(knee)[i]}))")
            node = name
        lines.append(f"C{name} {node} 0 {caps[i]}u")
    lines.extend(
        [
            ".options method=gear reltol=1e-7 abstol=1e-10",
            ".control",
            "set wr_singlescale",
            "set numdgt=14",
            "set filetype=ascii",
            f"tran {step}u {stop} 0 {step}u",
            "wrdata trace v(bus) v(seed) v(led) v(local) v(storage) i(Vseed) i(Vled) i(Vlocal) i(Vbulk)",
            "quit",
            ".endc",
            ".end",
        ]
    )
    return "\n".join(lines) + "\n", np.array(caps) * 1e-6, stop


def simulate(args, *, trip=TRIP, duration=None, loads=None):
    z, knee, fold, extra, stress, step = args
    deck, c, stop = circuit(*args, trip=trip, duration=duration, loads=loads)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)
        (path / "trial.cir").write_text(deck)
        r = subprocess.run(["ngspice", "-b", "trial.cir"], cwd=path, text=True, capture_output=True)
        if r.returncode or "aborted" in r.stderr.lower() or not (path / "trace").exists():
            raise RuntimeError(r.stdout[-500:] + r.stderr[-500:])
        data = np.loadtxt(path / "trace")
    t, bus = data.T[:2]
    v = data[:, 2:6]
    i = data[:, 6:]
    assert t[-1] >= stop - 1e-9 and (np.diff(t) > 0).all() and np.isfinite(data).all()
    assert i.sum(axis=1).max() < fold * trip + 1e-5
    # Validate the netlist port signs and independent charge integrals.
    assert np.max(abs(bus[:, None] - v[:, :3] - i @ z[:3].T)) < 1e-6
    maximum = amps(extra) if loads is None else loads
    load = maximum * np.clip(v / knees(knee), 0, 1)
    charge = np.trapezoid(i - load, t, axis=0)
    residual = max(abs(charge - c * (v[-1] - v[0]))) * 1e6
    reached = np.flatnonzero(bus >= EXIT)
    at = int(reached[0]) if reached.size else len(t) - 1
    crossing = np.interp(EXIT, bus[at - 1 : at + 1], t[at - 1 : at + 1]) * 1000 if reached.size else -1.0
    # Integrate only through the first crossing or end of observation.
    segment = slice(None, at + 1)
    energy = np.trapezoid((5.1 - bus[segment]) * i[segment].sum(axis=1), t[segment]) * 1000
    return dict(
        seed_knee_V=knee[0],
        other_knee_V=knee[1],
        fold_pct=round(100 * fold),
        extra_mA=round(extra * 1000, 3),
        slew="fast" if stress else "slow",
        step_us=step,
        exit_ms=round(float(crossing), 6),
        observed_bus_V=round(float(bus[at]), 6),
        seed_V=round(float(v[at, 0]), 6),
        seed_feed_mA=round(float(i[at, 0]) * 1000, 4),
        bulk_mA=round(float(i[at, 3]) * 1000, 4),
        exposure_ms=round(float(t[at]) * 1000, 5),
        loss_5V1_mJ=round(float(energy), 5),
        charge_error_uC=round(float(residual), 6),
    )
