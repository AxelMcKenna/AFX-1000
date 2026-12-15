"""C12 review outputs. Run with repository on PYTHONPATH and KiCad 9 installed."""

import argparse
import json
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import verify_c07 as native
from c11_package import check_plots, run
from c12_costs import lots, summary
from c12_design import BOARDS, ROOT, contract
from verify_c10 import rows


def electrical(parts):
    def v(r):
        return native.number(parts[r].findtext("value"))

    assert (v("R15"), v("R5"), v("R10")) == (1430, 49900, 150000)
    assert math.isclose(v("C3"), 8.2e-9) and math.isclose(v("C11"), 2.2e-6)
    assert parts["U2"].findtext("value") == "TPS2553DBVR"
    assert v("R6") == v("R7") == 10
    # First-order screens only. Include adverse input leakage on HC132 CLEAR_N.
    i24 = 0.020 + 24.96 / (v("R12") * 0.99)
    i5 = 1.5 + 24.96 * i24 / (0.70 * 4.75)
    line = 23.04 - 0.60 - 1.01 * (i24 * v("R6") + 0.020 * v("R7"))
    ramp = 5.1 * v("C3") * 1e12 / 2000
    ilim = 3334 / v("R15")
    r = v("R10") * 1.01
    floor = 0.18 + 1e-6 * (r + v("R14") * 1.01)
    late = r * v("C11") * 1.10 * math.log((4.75 - floor) / (0.95 - floor)) + 0.011
    early = -v("R10") * 0.99 * v("C11") * 0.65 * math.log(0.55)
    joules = 0.5 * (v("C8") + 47e-6) * 1.2 * 24.96**2
    charge = joules / (0.475 * 4.75 * 0.70 - i24 * 24.96)
    assert charge < early < late and line > 22 and i5 < ilim < 3
    return {
        k: round(n, 6)
        for k, n in dict(
            assumed_input_A=i5,
            nominal_breaker_A=ilim,
            nominal_ramp_ms=ramp,
            remaining_path_ohms_at_45mOhm_U1=0.35 / i5 - 0.045,
            filter_min_screen_s=early,
            adverse_fault_screen_s=late,
            ideal_charge_s=charge,
            R7_initial_W=24.96**2 / (v("R7") * 0.99),
            C8_energy_J=0.5 * v("C8") * 1.2 * 24.96**2,
            line_rail_low_V=line,
        ).items()
    }


def harness(nets):
    wires = rows(ROOT / "harness.csv")
    assert wires == rows(ROOT.parent / "c11/harness.csv") and len(wires) == 21
    remap = {
        "D13": "HEARTBEAT",
        "D26": "DSP_READY",
        "D28": "RELAY_PERMISSION",
        "D14": "SEND",
        "STAR5": "VIN5",
        "LINE24": "VIN24",
    }
    for wire in wires:
        a, i, z, j, s = wire.values()
        left, r = a.split(".")
        right, t = z.split(".")
        assert nets[left][r][i] == s
        want = "STAR5" if z == "W.J4" and s != "GND" else remap.get(s, s)
        assert nets[right][t][j] == want


def flashes(file):
    s = file.read_text()
    assert "%FSLAX46Y46*%" in s and "%MOMM*%" in s
    return sorted((int(x), int(y)) for x, y in re.findall(r"X(-?\d+)Y(-?\d+)D03", s))


def plots(tmp, out, name, board, *, insert_layers=4, factory_only=False, drill_grid=None):
    layers = ["F.Cu", "B.Cu", "F.Silkscreen", "B.Silkscreen", "F.Mask", "B.Mask", "F.Paste", "Edge.Cuts"]
    if name == "insert":
        assert insert_layers in (2, 4)
        if insert_layers == 4:
            layers += ["In1.Cu", "In2.Cu"]
        layers.append("B.Paste")
    dest = tmp / name
    dest.mkdir()

    def gerber(file, layers, folder):
        run(
            "kicad-cli",
            "pcb",
            "export",
            "gerbers",
            "--layers",
            ",".join(layers),
            "--no-protel-ext",
            "--use-drill-file-origin",
            "-o",
            str(folder) + "/",
            file,
        )

    gerber(board, layers, dest)
    run(
        "kicad-cli",
        "pcb",
        "export",
        "drill",
        "--drill-origin",
        "plot",
        "--excellon-oval-format",
        "route",
        "--excellon-separate-th",
        "-o",
        str(dest) + "/",
        board,
    )
    assert len(list(dest.glob("*.gbr"))) == len(layers)
    with ZipFile(out / (name + "-plots-REVIEW.zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(dest.iterdir()):
            if f.suffix in (".gbr", ".drl", ".gbrjob"):
                z.write(f, f.name)
    report = check_plots(out, name, drill_grid=drill_grid)
    paste = flashes(dest / (name + "-F_Paste.gbr"))
    if name == "panel":

        def near(pts, cx, cy, d):
            return [(x, y) for x, y in pts if abs(x / 1e6 - cx) < d and abs(y / 1e6 - cy) < d]

        assert len(near(paste, 104, 32, 2)) == 20 and not near(paste, 104, 32, 1)
        assert report["routed_plated"] == 20
        npth = (dest / "panel-NPTH.drl").read_text()
        assert npth.count("M15") == 6
        sensor = near(paste, 288, 75, 4)
        assert len(sensor) == 8
        report.update(touch_perimeter_flashes=20, touch_center_flashes=0, unplated_slots=6)
        options = [("factory-163", "")]
        if not factory_only:
            gerber(tmp / "owner.kicad_pcb", ["F.Paste"], tmp)
            reduced = tmp / "owner-F_Paste.gbr"
            assert flashes(reduced) == [p for p in paste if p not in sensor]
            report["owner_paste_omissions"] = 8
            options.insert(0, ("owner-162", "-owner"))
        for option, suffix in options:
            d = out / option
            d.mkdir()
            for file in ("positions", "assembly-bom"):
                shutil.copy(board.parent / (file + suffix + ".csv"), d / (file + ".csv"))
            filename = "panel-plots-REVIEW.zip"
            with ZipFile(out / filename) as original, ZipFile(d / filename, "w", ZIP_DEFLATED) as variant:
                for file in original.namelist():
                    data = (
                        reduced.read_bytes()
                        if suffix and file == "panel-F_Paste.gbr"
                        else original.read(file)
                    )
                    variant.writestr(file, data)
            with ZipFile(d / filename) as z:
                assert z.testzip() is None
                assert (
                    z.read("panel-F_Paste.gbr")
                    == (reduced if suffix else dest / "panel-F_Paste.gbr").read_bytes()
                )
        # Only keep complete options with matching placement files.
        (out / "panel-plots-REVIEW.zip").unlink()
    if name == "power":
        u1 = [(x, y) for x, y in paste if abs(x / 1e6 - 40) < 1.25 and abs(y / 1e6 - 43) < 1.25]
        assert len(u1) == 16
        report["RPW_paste_flashes"] = len(u1)
    return report


def check(out, tmp):
    assert not any(out.iterdir())
    result = json.loads(
        subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c12_inspect.py", tmp], text=True)
    )
    nets = {}
    for key, (name, (_, folder)) in zip("PAW", BOARDS.items(), strict=True):
        pcb = ROOT / folder / (name + ".kicad_pcb")
        parts, nets[key] = native.check(ROOT / folder, name, contract(name), tmp)
        if key == "W":
            result["power_screen"] = electrical(parts)
        shutil.copy(tmp / (name + "-orientation.csv"), out)
        result[name]["plots"] = plots(tmp, out, name, pcb)
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / (name + "-schematic.pdf"),
            pcb.with_suffix(".kicad_sch"),
        )
        shutil.copy(pcb.parent / "bom.csv", out / (name + "-parts.csv"))
    harness(nets)
    assert rows(ROOT / "orders.csv") == [{k: str(v) for k, v in r.items()} for r in lots()]
    assert summary() == json.loads((ROOT / "cost-check.json").read_text())
    result.update(
        harness_wires=21,
        estimated_nzd=summary()["total"],
        status="HOLD for component samples, power qualification, factory review and price",
    )
    return json.dumps(result, indent=2) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, help="New or empty folder for review plots")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        out = args.review or (Path(tmp) / "plots")
        out.mkdir(exist_ok=True)
        report = check(out, Path(tmp))
        (out / "checks.json").write_text(report)
        print(report, end="")
