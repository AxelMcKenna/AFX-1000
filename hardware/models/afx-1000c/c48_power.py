"""C48B display branch sensitivities. Run offline with Python 3 and NumPy."""

import csv
import io
import json
from itertools import product
from math import log1p
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c48"
# Only these spectral lines, including the 1 MHz line. No DC, edge or peak estimate.
H = np.arange(1, 52)
JW = 2j * np.pi * H / 51e-6
NAMES = ["J4_scan_mA", "VLED_scan_mV", "J4_band_mA", "VLED_band_mV", "bulk_band_mA", "feed_band_mA"]
LAYOUTS = {"inline": (170, 170), "C48B": (170, 170), "cord": (152, 143)}


def table(name, records, save):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=records[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    path = ROOT / name
    if save:
        path.write_text(out.getvalue())
    assert path.read_text() == out.getvalue(), name


def copper(folder, board, grid):
    nets = json.loads((BASE / folder / "copper.json").read_text())[board]["nets"]
    z = 0
    for name, plug, cap, led in [("+5V", "J4.3", "C26.1", "U1.16"), ("GND", "J4.4", "C26.2", "U1.41")]:
        mesh = nets[name][grid]
        pins = mesh["ports"]
        v = np.eye(len(pins))
        ports = [led] if board == "N" else [cap, led]
        t = np.array([v[pins.index(p)] - v[pins.index(plug)] for p in ports])
        # Restore the mesh datum, then drive one ampere out and back.
        z += t @ np.pad(mesh["mOhm"], ((1, 0), (1, 0))) @ t.T
    if board == "N":
        return np.array([0, 0, z.item()])
    common = z[0, 1]
    assert np.allclose(z, z.T) and 0 < common < min(z.diagonal())
    return np.array([common, z[0, 0] - common, z[1, 1] - common])


def patterns():
    with (BASE / "c46/scan.csv").open() as f:
        frames = list(csv.DictReader(f))
    levels = np.array([[int(r[f"row{i}"]) for i in range(6)] for r in frames]) * 15
    phase = np.arange(6) * 8.5 + 4  # centre of each pulse, us
    coeff = np.exp(-2j * np.pi * np.outer(phase, H) / 51) * np.sinc(H * 8 / 51) * 8 / 51
    rms = np.sqrt(2) * levels @ coeff
    assert len(frames) == 8 and np.max(abs(coeff.sum(axis=0)[H % 6 != 0])) < 1e-13
    for row, level, amps in zip(frames, levels, rms, strict=True):
        assert level.max() == int(row["peak_mA"])
        assert abs(level.sum() * 8 / 51 - float(row["mean_mA"])) < 0.00051
        assert abs(abs(amps[0]) - float(row["scan_rms_mA"])) < 0.00051
    return frames, rms


def transfer(layout, tree, contact, lead, bulk, esr, esl, local, board):
    # mOhm, nH, uF inputs. Convert to ohms so mA gives mV.
    common, tap, trace = tree
    onboard = layout != "inline"
    wire = 8 + 0.060 * sum(LAYOUTS[layout])
    src = (wire + common + (2 * contact if onboard else 0)) * 1e-3 + JW * lead * 1e-9
    cap = (esr + tap) * 1e-3 + JW * esl * 1e-9 + 1e6 / (JW * bulk)
    path = (trace + (0 if onboard else 2 * contact)) * 1e-3 + JW * board * 1e-9
    ceramic = 0.010 + JW * 2e-9 + 1e6 / (JW * local)
    upstream = src * cap / (src + cap)
    branch = ceramic / (ceramic + path + upstream)
    supply = branch * cap / (src + cap)
    reservoir = branch - supply
    drop = (1 - branch) * ceramic
    assert np.allclose(supply * src, reservoir * cap)
    assert np.allclose(drop, supply * src + branch * path)
    return np.array([supply if onboard else branch, drop, reservoir, supply])


def spectra(save):
    frames, current = patterns()
    # middle values first, so the first row is the reference case
    keys = "grid contact_mOhm lead_nH bulk_uF esr_mOhm esl_nH local_uF trace_nH".split()
    cases = list(
        product(
            [1, 0],
            [20, 10],
            [300, 100, 600],
            [470, 376, 564],
            [56, 20, 120],
            [10, 30],
            [12, 6, 24],
            [60, 20, 120],
        )
    )
    params = np.array([c[1:] for c in cases]).T[:, :, None]
    results, report, reference, extrema = {}, {}, [], []
    for name in LAYOUTS:
        source = ("c21", "N") if name == "inline" else ("c48", "P")
        trees = np.array([copper(*source, i) for i in [0, 1]])
        tree = trees[[c[0] for c in cases]].T[:, :, None]
        tf = transfer(name, tree, *params)
        # Outer product over cases and display patterns. No phase-coherent summing across frequencies.
        band = np.sqrt((abs(tf) ** 2) @ (abs(current) ** 2).T)
        scan = abs(tf[:2, :, :1]) * abs(current[:, 0])
        data = np.concatenate((scan, band))
        results[name] = data
        for j, f in enumerate(frames):
            reference.append(
                dict(
                    layout=name,
                    controls=f["controls"],
                    selection=f["selection"],
                    **dict(zip(NAMES, data[:, 0, j].round(5))),
                )
            )
        report[name] = dict(zip(NAMES, data.max(axis=(1, 2)).round(5)))
        for metric, values in zip(NAMES, data, strict=True):
            i, j = np.unravel_index(values.argmax(), values.shape)
            extrema.append(
                dict(
                    layout=name,
                    metric=metric,
                    rms=round(values[i, j], 5),
                    controls=frames[j]["controls"],
                    selection=frames[j]["selection"],
                    **dict(zip(keys, cases[i])),
                )
            )
    pairs = []
    for name in ["C48B", "cord"]:
        delta = results[name] / results["inline"]
        report[name]["max_paired_ratio"] = dict(zip(NAMES, delta.max(axis=(1, 2)).round(5)))
        for ix, values in enumerate(delta):
            i, j = np.unravel_index(values.argmax(), values.shape)
            pairs.append(
                dict(
                    layout=name,
                    metric=NAMES[ix],
                    ratio=round(values[i, j], 5),
                    inline_rms=round(results["inline"][ix, i, j], 5),
                    new_rms=round(results[name][ix, i, j], 5),
                    controls=frames[j]["controls"],
                    selection=frames[j]["selection"],
                    **dict(zip(keys, cases[i])),
                )
            )
    table("scan-pairs.csv", pairs, save)
    table("scan-reference.csv", reference, save)
    table("scan-max.csv", extrema, save)
    return dict(cases_per_layout=len(cases) * len(frames), maxima=report)


def timing(save):
    # Bind the capacitors and two unconditional divider paths to the fitted design.
    def parts(path):
        return {
            r["ref"]: (r["part"].split()[0], *(p["net"] for p in r["pins"]))
            for r in json.loads((BASE / path / "components.json").read_text())
        }

    power, panel = parts("c46/power"), parts("c48/controller")
    for board, net, values in [
        (panel, "+5V", {"C1": "1uF", "C2": "1uF", "C5": "22uF", "C26": "16ZLH470MEFC8X11.5"}),
        (
            power,
            "STAR5",
            {
                "C4": "4.7u",
                "C5": "1u",
                "C9": "100n",
                "C10": "100nF",
                "C11": "100nF",
                "C12": "10u",
                "C13": "10u",
                "C19": "100nF",
            },
        ),
    ]:
        assert {k: v[0] for k, v in board.items() if k.startswith("C") and v[1:] == (net, "GND")} == values
    assert power["C3"] == ("8.2n", "DVDT", "GND")
    for node, top, bottom, a, b in [
        ("UV", "R14", "R21", "93.1k", "10k"),
        ("DIV", "R19", "R20", "100k", "68.1k"),
    ]:
        assert power[top] == (a, "STAR5", node) and power[bottom] == (b, node, "GND")
    r = 1 / (1 / 103100 + 1 / 168100)
    ramps, decay = [], []
    for voltage, bulk in product([4.845, 5.1, 5.355], [376, 470, 564]):
        for ms in [10, 21, 58.46]:
            ramps.append(
                dict(
                    end_V=voltage,
                    bulk_uF=bulk,
                    ramp_ms=ms,
                    bulk_mA=round(bulk * voltage / ms, 4),
                    panel_mA=round((bulk + 24) * voltage / ms, 4),
                    bulk_energy_mJ=round(0.0005 * bulk * voltage**2, 4),
                )
            )
        for extra, ma, trip in product([0, 100], [0, 5, 50, 350, 1200], [4.073, 4.176]):
            uf = bulk + 24 + 26.1 + extra
            # C dv/dt = -I - v/R. Constant current only until the chosen threshold.
            ms = 1e-3 * uf * r * log1p((voltage - trip) / (trip + r * ma / 1000))
            decay.append(
                dict(
                    initial_V=voltage,
                    bulk_uF=bulk,
                    extra_uF=extra,
                    total_uF=round(uf, 1),
                    load_mA=ma,
                    trip_V=trip,
                    crossing_ms=round(ms, 5),
                )
            )
    table("ramp.csv", ramps, save)
    table("coast.csv", decay, save)
    return dict(
        ramps=len(ramps), max_panel_charge_mA=max(row["panel_mA"] for row in ramps), decay_examples=len(decay)
    )


def check(save=False):
    return dict(**spectra(save), **timing(save))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    result = check()
    assert result == json.loads((ROOT / "checks.json").read_text())["display_power"]
    print(json.dumps(result, indent=2))
