"""Generate review-only fabrication plots and assembly data in a fresh directory."""

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from c11_power import ROOT
from verify_c11 import verify


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def check_plots(out, name, *, drill_grid=None):
    """Catch coordinate offsets in the actual KiCad metric 4.6 exports."""
    with ZipFile(out / (name + "-plots-REVIEW.zip")) as plots:
        assert plots.testzip() is None

        def layer(suffix):
            return plots.read(name + "-" + suffix).decode()

        drill = layer("PTH.drl")
        assert "METRIC" in drill
        coord = r"X(-?[\d.]+)Y(-?[\d.]+)"
        holes = [(float(x), float(y)) for x, y in re.findall("^" + coord + "$", drill, re.M)]
        routes = re.findall("G00" + coord + "\nM15\nG01" + coord + "\nM16", drill)
        assert holes and len(routes) == drill.count("M15")
        holes.extend(((float(x) + float(a)) / 2, (float(y) + float(b)) / 2) for x, y, a, b in routes)

        def position(x, y):
            return round(float(x) * 100000), round(float(y) * 100000)

        for side in ("F", "B"):
            copper = layer(side + "_Cu.gbr")
            assert "%FSLAX46Y46*%" in copper and "%MOMM*%" in copper
            flashes = {
                (round(int(x) / 10), round(int(y) / 10))
                for x, y in re.findall(r"X(-?\d+)Y(-?\d+)D03", copper)
            }
            if drill_grid is None:
                assert all(position(x, y) in flashes for x, y in holes), (name, side)
            else:
                # Excellon rounds rotated land centres to a 1 um grid. Require the
                # exact high-resolution flash as well as its rounded drill coordinate.
                assert all((round(x, 3), round(y, 3)) == xy for xy, (x, y) in drill_grid.items())
                assert all(holes.count(xy) == 1 for xy in drill_grid)
                assert all(position(*drill_grid.get(xy, xy)) in flashes for xy in holes), (name, side)
            with (out / (name + "-orientation.csv")).open() as stream:
                marked = [r for r in csv.DictReader(stream) if r["side"] == side + ".Cu"]
                for row in marked:
                    assert position(row["pad_x"], row["pad_y"]) in flashes, (name, row["ref"])
        return {"round_plated": len(holes) - len(routes), "routed_plated": len(routes)}


def bundle(out, meshes, mesh_dir=None):
    assert not any(out.iterdir()), "Use an empty destination to exclude stale files"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        report = verify(tmp)
        for f in tmp.glob("*-orientation.csv"):
            shutil.copy(f, out)
    alignment = {}
    for name, board in [("panel", "c10/controller"), ("insert", "c08/audio"), ("power", "c11/power")]:
        folder = ROOT.parent / board
        pcb = folder / (name + ".kicad_pcb")
        layers = ["F.Cu", "B.Cu", "F.Silkscreen", "B.Silkscreen", "F.Mask", "B.Mask", "F.Paste", "Edge.Cuts"]
        if name == "insert":
            layers += ["In1.Cu", "In2.Cu", "B.Paste"]
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td)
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
                td + "/",
                pcb,
            )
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
                td + "/",
                pcb,
            )
            assert len(list(dest.glob("*.gbr"))) == len(layers)
            assert any("M48" in file.read_text() and "X" in file.read_text() for file in dest.glob("*.drl"))
            with ZipFile(out / (name + "-plots-REVIEW.zip"), "w", ZIP_DEFLATED) as archive:
                for file in sorted(dest.iterdir()):
                    if file.suffix in [".gbr", ".drl", ".gbrjob"]:
                        archive.write(file, file.name)
        alignment[name] = check_plots(out, name)
        shutil.copy(folder / "bom.csv", out / (name + "-parts.csv"))
        if name == "panel":
            for f in ["assembly-bom.csv", "positions.csv", "sourcing.csv"]:
                shutil.copy(folder / f, out / ("panel-" + f))
        if name == "insert":
            for fname in ["insert-parts.csv", "insert-orientation.csv"]:
                f = out / fname
                assert f.read_text().count("D28 D9 3V3D") == 1
                f.write_text(f.read_text().replace("D28 D9 3V3D", "D28 D14 3V3D"))
    (out / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
    (out / "alignment.json").write_text(json.dumps(alignment, indent=2) + "\n")
    run(
        "kicad-cli", "sch", "export", "pdf", "-o", out / "power-schematic.pdf", ROOT / "power/power.kicad_sch"
    )
    for f in [
        "orders.csv",
        "cost-check.json",
        "harness.csv",
        "README.md",
        "ASSEMBLY.md",
        "TEST.md",
        "bench.py",
        "quote.csv",
        "quote.py",
        "startup.csv",
    ]:
        shutil.copy(ROOT / f, out)
    shutil.copy(ROOT / "mechanical/print.csv", out)
    (out / "mechanical").mkdir()
    for path in (ROOT / "mechanical").glob("*.svg"):
        shutil.copy(path, out / "mechanical")
    shutil.copy(ROOT.parent / "c10/underside.svg", out)
    for doc in out.glob("*.md"):
        text = doc.read_text()
        for src, dst in {
            "mechanical/print.csv": "print.csv",
            "power/bom.csv": "power-parts.csv",
            "power/power.kicad_sch": "power-schematic.pdf",
            "../c10/underside.svg": "underside.svg",
            "../c10/controller/assembly-bom.csv": "panel-assembly-bom.csv",
        }.items():
            text = text.replace("](" + src + ")", "](" + dst + ")")
        base = "https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/"
        text = text.replace("](../", "](" + base).replace("](power/", "](" + base + "c11/power/")
        text = text.replace("](mechanical/chassis.scad)", "](" + base + "c11/mechanical/chassis.scad)")
        doc.write_text(text)
    shutil.copy(ROOT.parents[3] / "LICENSE", out)
    run(sys.executable, ROOT / "bench.py", "--test")
    run(sys.executable, ROOT / "bench.py", "--generate", out / "signal.wav")
    run(sys.executable, ROOT / "mechanical/sheet.py", out / "C11-A3.pdf")
    if meshes or mesh_dir:
        dest = out / "print"
        dest.mkdir()
        with (ROOT / "mechanical/print.csv").open() as stream:
            for row in csv.DictReader(stream):
                name = row["name"]
                if mesh_dir:
                    shutil.copy(mesh_dir / (name + ".stl"), dest)
                    continue
                run(
                    "openscad",
                    "-D",
                    f'part="{name}"',
                    "-o",
                    dest / (name + ".stl"),
                    ROOT / "mechanical/chassis.scad",
                )
        run(sys.executable, ROOT / "mechanical/measure.py", dest, dest / "measured.csv")
        assert (dest / "measured.csv").read_bytes() == (out / "print.csv").read_bytes()
    digest = "".join(
        hashlib.sha256(f.read_bytes()).hexdigest() + "  " + str(f.relative_to(out)) + "\n"
        for f in sorted(out.rglob("*"))
        if f.is_file()
    )
    (out / "SHA256SUMS").write_text(digest)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--meshes", action="store_true")
    group.add_argument(
        "--mesh-dir", type=Path, help="Reuse current OpenSCAD ASCII exports and check dimensions and mass"
    )
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    bundle(args.out, args.meshes, args.mesh_dir)
