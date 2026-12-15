"""Check insert copper and the assembled unit including shared harness returns."""

import hashlib
import json
import subprocess

import c19_copper
import c21_dc
import c22_dc
import c23_power
import c29_branch
import c29_ports
from c29_design import POWER
from c31_build import BASE, PREV, ROOT


def fingerprint(root):
    return hashlib.sha256((root / "audio/insert.kicad_pcb").read_bytes()).hexdigest()


def extract(root=ROOT):
    sha = fingerprint(root)
    a = dict(sha256=sha, nets={})
    for name, pitches in [("GND", (8, 10)), ("VIN5", (20, 22))]:
        a["nets"][name] = [
            json.loads(
                subprocess.check_output(
                    ["/usr/bin/python3", BASE / "c21_mesh.py", "--" + root.name, "A." + name, str(p)]
                )
            )
            for p in pitches
        ]
    results = dict(A=a, coil=c19_copper.calculate(root))
    assert sha == fingerprint(root)
    return results


if __name__ == "__main__":
    (ROOT / "copper.json").write_text(json.dumps(extract(), indent=2, sort_keys=True) + "\n")


def check(history, mesh, root=ROOT, *, power=POWER, ov_pair=None):
    db = json.loads((root / "copper.json").read_text())
    if mesh:
        assert db == extract(root)
    assert db["coil"]["board_sha256"] == db["A"]["sha256"] == fingerprint(root)
    data = c22_dc.copper(False, root=PREV, nets=c29_ports.NETS, flag="--c29")
    for net, runs in db["A"]["nets"].items():
        assert [r["pitch"] for r in runs] == ([8, 10] if net == "GND" else [20, 22])
        assert all(r["ports"] == c21_dc.NETS["A." + net].split() for r in runs)
    data["A"] = db["A"]
    if ov_pair:
        data["W"]["ov_pair_ohm"] = ov_pair
    dc = c23_power.evaluate(
        data, power / "power.kicad_pcb", "C29", history["dc"]["timing"], fuse_pair=(100, 200)
    )
    # Same harness model and total load allocation as C29. Additionally
    # superpose cold coil currents on the board-only mesh (copper at 50 C).
    local = {}
    for temp in (0, 23):
        factor = 0.9 * (1 + 0.00393 * (temp - 23))
        k1, k23 = 5.25 / (50 * factor), 2 * 5.25 / (237 * factor)
        assert k1 + k23 < 0.185
        local[str(temp)] = {
            "K1_mA": round(1000 * k1, 3),
            "K23_mA": round(1000 * k23, 3),
            "other_mA": round(300 - 1000 * (k1 + k23), 3),
        }
        for pitch in (10, 12):

            def shifts(net):
                runs = db["coil"][f"{net}_{pitch}"]
                for ref, v in runs["both"].items():
                    assert abs(runs["K1"][ref] + runs["K23"][ref] - v) < 2e-7
                return {
                    ref: runs["K1"][ref] * k1 / 0.1 + runs["K23"][ref] * k23 / 0.042 for ref in runs["both"]
                }

            g, v = shifts("GND"), shifts("+5V")
            m = dict(
                coil=max(v[f"K{i}.1"] for i in (1, 2, 3)),
                reference=v["R500.1"],
                audio=v["U28.8"] + g["U28.4"],
                clamp=v["U27.6"] + g["U27.2"],
                ground_Q1_U35=abs(g["Q1.2"] - g["U35.3"]),
                jack=max(abs(g[f"J_IN{i}.2"] - g[f"J_OUT{i}.2"]) for i in (1, 2)),
            )
            assert m["reference"] < 0.1 and m["audio"] < 0.3 and m["jack"] < 0.1 and m["coil"] < 7
            local[str(temp)][f"incremental_mV_{pitch}"] = {k: round(x, 5) for k, x in m.items()}
    return dict(dc=dc, branch=c29_branch.check(data), coil=local)
