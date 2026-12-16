"""Four-load network referred to the foldback sense pins of W.U1. Units mOhm."""

import json
from pathlib import Path

import c21_dc
import c46_dc
import c48_ports
import c53_ports
import numpy as np

from . import ports

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
NODES = ("seed", "led", "local", "bulk")


def load(mesh=False):
    fresh = json.loads((HERE / "ground.json").read_text())
    if mesh:
        assert fresh == c46_dc.extract(ports, "--inrush")
    data = json.loads((HERE.parent / "copper.json").read_text())
    data["P"] = json.loads((BASE / "c48/copper.json").read_text())["P"]
    for key in "WPA":
        assert data[key]["sha256"] == c46_dc.identity(key, c48_ports if key == "P" else c53_ports)
    assert data["W"]["sha256"] == fresh["W"]["sha256"]
    data["W"]["nets"]["GND"] = fresh["W"]["nets"]["GND"]
    # Verify that the display reservoir is connected to the other J4 feed.
    for board, checks in [
        (
            "c48/controller",
            {"VIN5": "J4.1 A1.39", "+5V": "J4.3 C26.1 U1.16 C5.1", "GND": "A1.40 C26.2 U1.41 J4.2 J4.4"},
        ),
        ("c53/power", {"GND": "U1.8 U3.7 J4.2 J4.4", "STAR5": "U1.6 J4.1 J4.3 U3.14"}),
    ]:
        parts = json.loads((BASE / board / "components.json").read_text())
        pins = {p["ref"] + "." + pin["number"]: pin["net"] for p in parts for pin in p["pins"]}
        for net, refs in checks.items():
            assert all(pins[ref] == net for ref in refs.split())
    return data


def matrix(data, grid, contact, *, j4_mm=None):
    def block(key, net):
        item = data[key]["nets"][net][grid]
        assert item["pitch"] == c46_dc.pitches(net)[grid]
        z = np.array(item["mOhm"])
        assert np.allclose(z, z.T) and np.min(np.linalg.eigvalsh(z)) > 0
        return item["ports"], z

    # Lift each board's port impedances to a floating admittance then
    # connect all six returns. Excite one load at a time with 1 A.
    names = []
    blocks = []
    for key in "WPA":
        refs, z = block(key, "GND")
        m = np.column_stack((-np.ones(len(z)), np.eye(len(z))))
        blocks.append(m.T @ np.linalg.solve(z, m))
        names.extend(key + "." + pin for pin in refs)
    g = np.zeros((len(names), len(names)))
    start = 0
    for a in blocks:
        g[start : start + len(a), start : start + len(a)] = a
        start += len(a)
    r = {ref: c21_dc.resistance(row, contact) for ref, row in c21_dc.HARNESS["direct"].items()}
    assert r["J4"] == 14.2 + contact
    j4 = [r["J4"]] * 4
    if j4_mm is not None:
        assert len(j4_mm) == 4 and min(j4_mm) > 0
        j4 = [c21_dc.resistance((n, 22, 1), contact) for n in j4_mm]
    for source, dest, res in [
        ("P.J4.2", "W.J4.2", j4[1]),
        ("P.J4.4", "W.J4.4", j4[3]),
        ("P.J5.5", "A.J_AUD1.5", r["J5"]),
        ("P.J6.6", "A.J_BP2.6", r["J6"]),
        ("A.J_PWR1.2", "W.J3.2", r["J3"]),
        ("A.J24.2", "W.J24.3", r["J24"]),
        ("P.A1.20", "P.A1.40", 15.0),
    ]:
        v = np.zeros(len(g))
        v[names.index(source)] = 1
        v[names.index(dest)] = -1
        g += np.outer(v, v) / res
    inj = np.zeros((len(g), 4))
    points = [names.index(p) for p in ["P.A1.40", "P.U1.41", "W.U3.7", "P.C26.2"]]
    inj[points] = np.eye(4)
    assert names[:2] == ["W.J1.A12", "W.J1.B12"]
    inj[:2] = -0.5
    v = np.vstack((np.zeros(4), np.linalg.solve(g[1:, 1:], inj[1:])))
    assert np.max(abs(g @ v - inj)) < 1e-8
    returns = v[points] - v[names.index("W.U1.8")]
    # Both display loads share the same positive wire and W.J4.3 terminal.
    supply = np.zeros((4, 4))
    for key, net, root, dests in [
        ("W", "STAR5", "U1.6", ["J4.1", "J4.3", "U3.14", "J4.3"]),
        ("P", "VIN5", "J4.1", ["A1.39", None, None, None]),
        ("P", "+5V", "J4.3", [None, "U1.16", None, "C26.1"]),
    ]:
        refs, z = block(key, net)
        assert refs[0] == root
        m = np.array([[pin == ref for pin in dests] for ref in refs[1:]], float)
        assert m.sum() == sum(pin is not None for pin in dests)
        supply += m.T @ z @ m
    supply[0, 0] += j4[0]
    supply[np.ix_([1, 3], [1, 3])] += j4[2]
    total = supply + returns
    assert np.min(np.linalg.eigvalsh((total + total.T) / 2)) > 0
    return total
