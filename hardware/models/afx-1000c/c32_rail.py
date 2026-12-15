"""DC distribution from P.A1.38 via the panel, J6 and insert to the three G33 inputs."""

import hashlib
import json
import subprocess

from c21_dc import HARNESS, resistance
from c32_build import BASE, ROOT

BOARDS = {"A": "c32/audio/insert", "P": "c21/controller/panel"}
NETS = {
    "A.+3V3": "J_BP2.5 U25.5 U27.5 U37.5 U35.5 U24.14 U21.8 U34.5 U32.6 U26.6 R67.1 J_BYP1.2",
    "P.+3V3": "A1.38 J6.5 J2.2 U1.39 U2.16 U3.16 U4.16 U5.16 U6.16 U7.5 U8.5 U9.5 U10.5 U11.5 U12.5 U13.5 U14.5 U15.20 U16.1 S32.3",
}


def fingerprint():
    return {
        k: hashlib.sha256((BASE / (path + ".kicad_pcb")).read_bytes()).hexdigest()
        for k, path in BOARDS.items()
    }


def extract():
    sha = fingerprint()
    data = {
        key: [
            json.loads(
                subprocess.check_output(["/usr/bin/python3", BASE / "c21_mesh.py", "--logic32", key, str(p)])
            )
            for p in (20, 22)
        ]
        for key in NETS
    }
    assert sha == fingerprint()
    return dict(sha=sha, data=data)


if __name__ == "__main__":
    (ROOT / "rail.json").write_text(json.dumps(extract(), indent=2, sort_keys=True) + "\n")


def check(mesh=False, *, root=ROOT, ports=NETS, calculate=extract, identify=fingerprint):
    results = json.loads((root / "rail.json").read_text())
    if mesh:
        assert results == calculate()
    assert results["sha"] == identify()
    for key, runs in results["data"].items():
        assert [r["pitch"] for r in runs] == [20, 22]
        for r in runs:
            assert r["ports"] == ports[key].split()
            z = r["mOhm"]
            assert all(len(row) == len(z) == len(r["ports"]) - 1 for row in z)
            assert all(
                abs(row[j] - z[j][i]) <= 1e-6 and row[j] >= 0
                for i, row in enumerate(z)
                for j in range(len(z))
            )
    # At any nonnegative split the maximum transfer coefficient bounds the
    # drop at that terminal. The J6 share is fixed separately on the panel.
    cable = resistance(HARNESS["direct"]["J6"], 20)
    assert abs(cable - 43.2) < 1e-6
    losses = {}
    for panel, insert in [(0.05, 0.010), (0.1, 0.020)]:
        for p, a in zip(results["data"]["P.+3V3"], results["data"]["A.+3V3"], strict=True):
            j6 = p["mOhm"][0]
            assert p["ports"][1] == "J6.5"
            common = (panel + insert) * 20 + panel * max(j6[1:]) + insert * (j6[0] + cable)
            local = {
                pin: round(common + insert * max(row), 5)
                for pin, row in zip(a["ports"][1:], a["mOhm"], strict=True)
                if pin in ("U25.5", "U27.5", "U37.5", "U35.5", "U38.5")
            }
            losses[f"{round(panel * 1000)}mA_{round(insert * 1000)}mA_{p['pitch']}"] = local
    worst = max(max(v.values()) for k, v in losses.items() if k.startswith("50mA"))
    high = max(max(v.values()) for v in losses.values())
    allowance = 30
    # At the contacts of A1 itself, before its socket.
    start = 3070 * 1.015 * 1.025
    base = 3260 - worst - allowance
    assert base > 3200 and 3200 - worst < start and 3260 - high - allowance > start
    return dict(
        distribution_mV=losses,
        additional_allowance_mV=allowance,
        restart_margin_mV=round(base - start, 3),
        local_floor_mV=round(base, 3),
        source_for_3200_mV=round(3200 + allowance + worst, 3),
        double_load_restart_margin_mV=round(3260 - high - allowance - start, 3),
    )
