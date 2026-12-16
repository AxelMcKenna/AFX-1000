"""Build and verify a review-only C52 stack in a clean temporary directory."""

import argparse
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import c52_match as match
import trimesh
import verify_c49
from c46_blanks import CANS, CONNECTORS, shapes
from c49 import lever
from c52_build import BASE, ROOT
from verify_c07 import check
from verify_c42_fit import check_mounts, table

STATUS = "Engineering review only. Hold orders, fabrication, flashing and powered use."


def sha(data):
    return hashlib.sha256(data).hexdigest()


def physical(tmp, boards, previous):
    # Preserve only verified meshes. Never import electrical data or instructions from the old ZIP.
    old = json.JSONDecoder().raw_decode((BASE / "c48/assembly.html").read_text().split("const boards=")[1])[0]
    for key, model in zip("AWP", old, strict=True):
        required = set(CONNECTORS[key])
        required.update(dict(A=CANS | {"K1", "K3"}, W={"A1", "J1", "C7", "C8"}, P={"C26", "S33"})[key])
        for ref in required:
            expected = model["parts"][ref]["pads"]
            if key == "W" and ref == "J4" and "U19" in boards[key]["parts"]:
                assert expected[0][0] == "1" and expected[0][-1] == "STAR5"
                expected[0][-1] = "VIN_SEED"
            assert boards[key]["parts"][ref]["pads"] == expected, (key, ref)
    shapes(boards)
    folder = tmp / "fit"
    folder.mkdir()
    inventory = match.rows(BASE / "c48/print.csv")
    assert len(inventory) == 37
    for name in ("print.csv", "bundle.svg", "bundle.csv"):
        shutil.copyfile(BASE / "c48" / name, folder / name)
    hashes = {}
    with ZipFile(previous) as z:
        assert len(set(z.namelist())) == len(z.namelist())
        sums = {k: h for h, k in (line.split("  ", 1) for line in z.read("SHA256SUMS").decode().splitlines())}
        for row in inventory:
            name = row["name"] + ".stl"
            path = "review/trial/stl/" + name
            data = z.read(path)
            assert sums[path] == sha(data)
            hashes[name] = sha(data)
            model = trimesh.load_mesh(io.BytesIO(data), file_type="stl")
            assert model.is_watertight and model.volume > 0, name
            for axis, span in zip("xyz", model.extents, strict=True):
                assert abs(span - float(row[axis + "_mm"])) < 0.05, name
            (folder / name).write_bytes(data)
        stops = lever.inspect(z.read)
    for record in stops.values():
        record["legacy_home_counts"] = record.pop("home_threshold_counts")
        assert record["seat_spread_counts"] < 16
    assert "rest = 16, engage = 20" in (BASE / "c49/firmware/LeverGate.h").read_text()
    holes = tmp / "holes.json"
    mounts = check_mounts(folder, json.loads(holes.read_text()))
    (folder / "mounts.csv").write_text(table(mounts))
    return dict(
        models=len(hashes),
        mounts=len(mounts),
        lever=stops,
        mesh_set_sha256=sha(json.dumps(hashes, sort_keys=True).encode()),
    )


def firmware(tmp, sdk, *, test_runtime=False):
    # Use tracked sources even with a sparse checkout. Build from the exact tree being archived.
    repo = BASE.parents[2]
    src = tmp / "source"
    model = "hardware/models/afx-1000c"
    paths = subprocess.check_output(
        ["git", "ls-files", "LICENSE", "include", "src/core", "hardware/firmware", model + "/c*/firmware/*"],
        cwd=repo,
        text=True,
    ).splitlines()
    keep = [
        p
        for p in paths
        if Path(p).suffix in (".h", ".hpp", ".cpp", ".inc", ".ld")
        or p == model + "/c53/firmware/boot.py"
        or Path(p).name
        in ("LICENSE", "Makefile", "image.py", "check_image.py", "dependencies.json", "build-check.json")
    ]
    assert not subprocess.check_output(["git", "diff", "HEAD", "--name-only", "--", *keep], cwd=repo)
    data = subprocess.check_output(["git", "archive", "HEAD", *keep], cwd=repo)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for entry in tar:
            if entry.isfile():
                assert entry.name in keep
                target = src / entry.name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(tar.extractfile(entry).read())
    root = src / "hardware/firmware/full_engine"
    report = verify_c49.firmware()
    with tempfile.TemporaryDirectory() as build:
        files = []
        profiles = ("c44", "c49", "c53") if test_runtime else ("c44", "c49")
        for profile in profiles:
            out = Path(build) / profile
            process = subprocess.run(
                [
                    "make",
                    "-C",
                    root,
                    "-j4",
                    "PROFILE=" + profile,
                    "LIBDAISY_DIR=" + str(sdk.resolve()),
                    "BUILD_DIR=" + str(out),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE if profile == "c53" else None,
                text=True,
            )
            if profile == "c53" and process.stderr.strip():
                raise ValueError(process.stderr)
            files.append(out / ("afx_1000c_" + profile + ".elf"))
        result = json.loads(
            subprocess.check_output([sys.executable, src / model / "c49/firmware/check_image.py", *files[:2]])
        )
        assert result["application_sha256"] == report["arm_reference"]["sha256"]
        report["comparison"] = result
        if test_runtime:
            report["c53_candidate"] = json.loads(
                subprocess.check_output([sys.executable, src / model / "c53/firmware/check_image.py", *files])
            )
    return report


def projects(tmp, rev="C52"):
    results = {}
    for key, (folder, name) in match.PROJECTS.items():
        path = tmp / folder
        with tempfile.TemporaryDirectory() as reports:
            logs = Path(reports)
            components = json.loads((path / "components.json").read_text())
            check(path, name, components, logs)
            drc = json.loads((logs / "drc").read_text())
            erc = json.loads((logs / "erc").read_text())
            assert not any(s["violations"] for s in erc["sheets"])
            assert not any(drc[field] for field in ["schematic_parity", "unconnected_items", "violations"])
        output = path / (name + ".pdf")
        subprocess.run(
            ["kicad-cli", "sch", "export", "pdf", "-o", output, path / (name + ".kicad_sch")], check=True
        )
        text = " ".join(subprocess.check_output(["pdftotext", "-layout", output, "-"], text=True).split())
        assert (
            dict(
                A=f"{rev} POWER / C48B PANEL / C49 FIRMWARE ONLY", W="LTC6994CS6-1#TRMPBF", P="C48B / PANEL"
            )[key]
            in text
        )
        if key == "A":
            assert text.count("47uF 35V") == 5 and text.count("100uF 35V") == 2
        results[key] = dict(
            references=len(components),
            checks="ERC, DRC, schematic parity, connectivity, values, footprints and netlist passed",
        )
    return results


def pack(tmp, path):
    files = {str(p.relative_to(tmp)): p.read_bytes() for p in tmp.rglob("*") if p.is_file()}
    assert not any(name.endswith((".bin", ".hex", ".elf", ".gbr", ".kicad_prl", ".zip")) for name in files)
    files["SHA256SUMS"] = "".join(f"{sha(data)}  {name}\n" for name, data in sorted(files.items())).encode()
    with ZipFile(path, "x", ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()):
            z.writestr(name, data)
    with ZipFile(path) as z:
        assert z.testzip() is None and len(z.namelist()) == len(files)
        for name, data in files.items():
            assert z.read(name) == data


def main(save, archive, meshes, sdk):
    # Never create a kit against an unchecked power project or stale analysis.
    subprocess.run([sys.executable, BASE / "verify_c52.py"], check=True)
    assert bool(archive) == bool(meshes) == bool(sdk)
    with tempfile.TemporaryDirectory() as space:
        tmp = Path(space)
        match.stage(tmp)
        boards = match.populate(tmp)
        report = dict(status=STATUS, projects=projects(tmp), leads=match.wires(tmp, boards))
        outputs = {
            "assembly.html": match.locator(boards).encode(),
            "non-smt.csv": (tmp / "non-smt.csv").read_bytes(),
        }
        for name, data in outputs.items():
            if save:
                (ROOT / name).write_bytes(data)
            assert (ROOT / name).read_bytes() == data
        if archive:
            report["physical"] = physical(tmp, boards, meshes)
            report["firmware"] = firmware(tmp, sdk)
            summary = json.dumps(report, indent=2) + "\n"
            if save:
                (ROOT / "kit.json").write_text(summary)
            assert (ROOT / "kit.json").read_text() == summary
            for name in [
                "assembly.html",
                "KIT.md",
                "kit.json",
                "estimate.csv",
                "checks.json",
                "screen.csv",
                "recharge.py",
                "screen.py",
            ]:
                shutil.copyfile(ROOT / name, tmp / name)
            (tmp / "START-HERE.txt").write_text(STATUS + "\nRead KIT.md and open assembly.html locally.\n")
            pack(tmp, archive)
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", action="store_true")
    for name in ("archive", "meshes", "sdk"):
        p.add_argument("--" + name, type=Path)
    if not __debug__:
        p.error("Enable assertions")
    main(**vars(p.parse_args()))
