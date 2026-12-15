"""Build the C42 unpowered fit pack and check the native boards against the exported case."""

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import subprocess
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c36_switch
from c20_fit import M, clear, fit, mesh, tray
from c42_sheets import sheet
from verify_c20 import OLD, REAR, render

BASE = Path(__file__).resolve().parent
MODEL = BASE / "c42"
DOC = MODEL / "mechanical"
LOCS = (BASE / "c10/mechanical/locations.scad").read_text()
TRIAL = {"fit", "digitsFit", "powerFit", "serviceFit", "rcaFit", "runGauge"}
REUSE = {"keycap": 2, "lever": 1, "keeper": 1, "runFrame": 1, "runPaddle": 1, "runKeeper": 1}
ORIGINS = {"A": (222, 33, 8), "W": (12, 2.7, 8), "P": (4, 4, 29.4)}


def locations(name):
    return json.loads(re.search(rf"^{name}=(.+);$", LOCS, re.M)[1])


def table(rows):
    f = io.StringIO()
    writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue()


def generate(folder):
    with (REAR.parent / "print.csv").open() as f:
        counts = {row["name"]: int(row["qty"]) for row in csv.DictReader(f)}
    counts.update({k: 1 for k in c36_switch.PARTS if k.startswith("run")})
    with tempfile.TemporaryDirectory() as tmp:
        old = Path(tmp) / "old.stl"
        pad = Path(tmp) / "pad.stl"
        jobs = [(OLD / "chassis.scad", "baseR", old, False), (REAR, "jackKey", pad, True)]
        for name in counts:
            src = OLD / "chassis.scad"
            if name in {"baseR", "jackKey", "rcaFit", "serviceFit"}:
                src = REAR
            if name.startswith("run"):
                src = c36_switch.KIT / "switch.scad"
            jobs.append((src, name, folder / (name + ".stl"), False))
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(render, jobs))
        rear = fit(old, folder, pad)
    return counts, rear


def inventory(folder, counts):
    rows = []
    grams = 0
    for name, n in counts.items():
        m = mesh(folder / (name + ".stl"))
        x, y, z, X, Y, Z = m.bounding_box()
        assert abs(z) < 0.001 and max(X - x, Y - y) <= 186.001
        trial = 1 if name in TRIAL or name == "jackKey" else REUSE.get(name, 0)
        installed = n - (name in TRIAL or name == "jackKey")
        grams += n * m.volume() * 0.00124
        rows.append(
            dict(
                name=name,
                trial=trial,
                additional=n - trial,
                installed=installed,
                x_mm=round(X - x, 2),
                y_mm=round(Y - y, 2),
                z_mm=round(Z - z, 2),
                solid_g_total=round(n * m.volume() * 0.00124, 2),
            )
        )
    assert len(rows) == 22 and sum(counts.values()) == 64 and grams * 1.2 < 1000
    return rows, dict(
        models=len(rows),
        pieces=sum(counts.values()),
        trial=sum(r["trial"] for r in rows),
        installed=sum(r["installed"] for r in rows),
        solid_pla_g=round(grams, 1),
        with_20_percent_g=round(grams * 1.2, 1),
    )


def hardware(folder, model=MODEL):
    result = subprocess.run(
        [os.getenv("PCB_PYTHON", "/usr/bin/python3"), BASE / "c42_mounts.py", model.name],
        check=True,
        stdout=subprocess.PIPE,
    )
    return check_mounts(folder, json.loads(result.stdout))


def check_mounts(folder, boards):
    assert [len(boards[k]) for k in "AWP"] == [4, 4, 18]
    assert sorted(locations("mounts")) == [[r["x"], r["y"]] for r in boards["P"]]
    boards["case"] = [dict(x=x, y=y, pad="", pad_radius_mm="") for x, y in locations("screws")]
    assert len(boards["case"]) == 8
    rows = []
    for half in "LR":
        base = tray(folder / ("base" + half + ".stl"))
        lid = tray(folder / ("lid" + half + ".stl")).translate((0, 0, 31))
        for name, holes in boards.items():
            for hole in holes:
                x, y = hole["x"], hole["y"]
                if (x < 186) != (half == "L"):
                    continue

                # Positive witnesses catch missing material as well as obstructed holes.
                def cyl(r, a, b):
                    return M.cylinder(b - a, r, quality=48).translate((x, y, a))

                is_panel = name == "P"
                case = name == "case"
                face, end, shoulder, length = (
                    (38.6, 25, 41, 10) if case else ((31, 36.8, 29.4, 6) if is_panel else (6.4, 1.6, 8, 6))
                )
                body = lid if is_panel else base
                direction = 1 if is_panel else -1
                lo, hi = sorted((face, end))
                clear(body, cyl(1.25, lo + 0.001, hi - 0.001), "pilot")
                # Minimum continuous sleeve and a solid blind end.
                sleeve = cyl(3.2, lo + 0.01, hi - 0.01) - cyl(1.29, lo, hi)
                assert (sleeve - body).volume() < 1e-4, (name, x, y, "boss")
                bottom = cyl(1.2, *sorted((end + 0.01 * direction, end + 0.11 * direction)))
                assert (bottom - body).volume() < 1e-4, (name, x, y, "floor")
                if case:
                    clear(lid, cyl(1.66, 38.6, 41), "case clearance")
                    wall = cyl(2.9, 38.61, 40.99) - cyl(1.72, 38.6, 41)
                    assert (wall - lid).volume() < 1e-4, (x, y, "case rim")
                else:
                    assert hole["pad_radius_mm"] > (3.3 if is_panel else 3.8)
                head = cyl(3, *sorted((shoulder, shoulder - direction * 2.5)))
                clear(base, head, "head vs tray")
                clear(lid, head, "head vs lid")
                engagement = length - abs(shoulder - face)
                reserve = hi - lo - engagement
                assert reserve >= 0.399
                rows.append(
                    dict(
                        board=name,
                        **hole,
                        length_mm=length,
                        engagement_mm=round(engagement, 2),
                        bottom_margin_mm=round(reserve, 2),
                    )
                )
    assert len(rows) == 34
    return rows


def lengths(model=MODEL):
    data = (model / "assembly.html").read_text().split("const boards=")[1]
    maps = dict(zip("AWP", json.JSONDecoder().raw_decode(data)[0], strict=True))

    aliases = {
        "VIN5": "STAR5",
        "+5V": "STAR5",
        "D13": "HEARTBEAT",
        "D26": "DSP_READY",
        "D14": "SEND",
        "INSERT5": "VIN5",
        "LINE24": "VIN24",
    }
    seen = set()

    def pad(key, pin, net):
        assert (key, pin) not in seen
        seen.add((key, pin))
        board, ref = key.split(".")
        (p,) = [p for p in maps[board]["parts"][ref]["pads"] if p[0] == pin]
        assert p[-1] == net, (key, pin, net, p[-1])
        dx, dy, z = ORIGINS[board]
        return (round(dx + p[1], 3), round(dy + p[2], 3), z)

    rows = []
    with (BASE / "c33/wires.csv").open() as f:
        for w in csv.DictReader(f):
            signal = w["signal"]
            a = pad(w["from"], w["pin"], signal)
            b = pad(w["to"], w["target_pin"], aliases.get(signal, signal))
            span = math.dist(a, b)
            lift = 40 if w["from"].startswith("P.") else 0
            raised = math.dist((*a[:2], a[2] + lift), b)
            length = int(w["length_mm"])
            assert length - raised > 0
            rows.append(
                dict(
                    **w,
                    x1=a[0],
                    y1=a[1],
                    x2=b[0],
                    y2=b[1],
                    closed_span_mm=round(span, 2),
                    lift_mm=lift,
                    raised_span_mm=round(raised, 2),
                    remaining_before_bends_mm=round(length - raised, 2),
                )
            )
    assert len(rows) == 21
    return rows


def audit(folder, model=MODEL):
    counts, rear = generate(folder)
    run = c36_switch.check(folder, s2=True, model=model, kit=folder)
    baseline = json.loads((c36_switch.KIT / "fit.json").read_text())
    if model.name in ("c46", "c47"):
        baseline["insertion"]["plug_to_C8_nominal_gap_mm"] = round(math.hypot(6.5, 3.5) - 5, 3)
    assert run == baseline
    parts, totals = inventory(folder, counts)
    mounts = hardware(folder, model)
    wires = lengths(model)
    revisions = {"c42": ("C42", "C40"), "c46": ("C46-M1", "C45B"), "c47": ("C47B", "C45B")}[model.name]
    report = dict(
        status="Unpowered fit only. Physical clearance and assembly unverified.",
        printing=totals,
        fasteners=len(mounts),
        min_bottom_margin_mm=min(r["bottom_margin_mm"] for r in mounts),
        min_pad_radius_mm=min(r["pad_radius_mm"] for r in mounts if r["pad"]),
        nominal_M3_radial_allowance_mm=0.1,
        min_wire_remaining_before_bends_mm=min(r["remaining_before_bends_mm"] for r in wires),
        rear=rear,
        run=run,
    )
    return {
        "left.svg": sheet(False, mounts, wires, locations("panel"), revisions),
        "right.svg": sheet(True, mounts, wires, locations("panel"), revisions),
        "fit.json": json.dumps(report, indent=2) + "\n",
        "print.csv": table(parts),
        "mounts.csv": table(mounts),
        "reach.csv": table(wires),
    }


def pack(folder, archive, *, doc=DOC, revision="C42", extras=None):
    files = {"stl/" + p.name: p.read_bytes() for p in sorted(folder.glob("*.stl"))}
    assert len(files) == {"C42": 22, "C46-M1 + C45B": 26, "C47B + C45B": 32}[revision]
    for name in ("left.svg", "right.svg", "fit.json", "print.csv", "mounts.csv", "reach.csv", "README.md"):
        files[name] = (doc / name).read_bytes()
    for rev, stem in [("c20", "rca"), ("c36", "run")]:
        files[stem + ".svg"] = (BASE / rev / "mechanical/guide.svg").read_bytes()
    for name, target in (extras or {}).items():
        files[name] = target.read_bytes()
    # Keep the full guide readable offline. Resolve links to material outside this pack.
    from c40_package import GITHUB

    guide = files["README.md"].decode()
    for target in re.findall(r"\]\((?!http|#)([^)]+)\)", guide):
        path = (doc / target.split("#")[0]).resolve()
        assert path.is_file()
        alias = next((key for key, val in (extras or {}).items() if val.resolve() == path), None)
        if alias:
            guide = guide.replace("](" + target + ")", "](" + alias + ")")
        elif target not in files:
            url = GITHUB + os.path.normpath(doc.relative_to(BASE).as_posix() + "/" + target)
            guide = guide.replace("](" + target + ")", "](" + url + ")")
    files["README.md"] = guide.encode()
    with tempfile.TemporaryDirectory() as work:
        for stem in ("left", "right"):
            subprocess.run(
                ["inkscape", doc / (stem + ".svg"), "--export-text-to-path", "-o", stem + ".pdf"],
                cwd=work,
                check=True,
                capture_output=True,
            )
        subprocess.run(["pdfunite", "left.pdf", "right.pdf", "registration.pdf"], cwd=work, check=True)
        for stem in ("leads", "plugs", "bundle"):
            if stem + ".svg" in files:
                pdf = stem + ".pdf"
                subprocess.run(
                    ["inkscape", doc / (stem + ".svg"), "-o", pdf], cwd=work, check=True, capture_output=True
                )
                files[pdf] = (Path(work) / pdf).read_bytes()
        files["registration.pdf"] = (Path(work) / "registration.pdf").read_bytes()
    files["START-HERE.txt"] = b"""AFX-1000C C42 mechanical trial only. No PCB order or powered use.
Read README.md. Check print.csv and print the trial column first.
registration.pdf has two A4 pages. Print at 100% and check both rulers.
rca.svg and run.svg show the separate rear-panel trials.
Keep the STL files at their original scale in mm. Preview supports and orientation.
Run sha256sum -c SHA256SUMS in the extracted folder.
""".replace(b"C42", revision.encode())
    if "leads.pdf" in files:
        files["START-HERE.txt"] += (
            b"Use leads.pdf for the four rear audio pairs. Follow leads.csv for cord only.\n"
        )
    if "plugs.pdf" in files:
        files["START-HERE.txt"] += (
            b"Use plugs.pdf with all six plug gauges. Check lid motion with dummy cord first.\n"
        )
    if "bundle.pdf" in files:
        files["START-HERE.txt"] += (
            b"Use bundle.pdf for the separate J4 cord experiment only. Never cut real wires from this sheet.\n"
        )
    files["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode()
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()):
            z.writestr(name, data)
    with tempfile.TemporaryDirectory() as work, zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        z.extractall(work)
        subprocess.run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=work, check=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path)
    p.add_argument("--save", action="store_true")
    args = p.parse_args()
    if not __debug__ or (args.archive and args.archive.exists()):
        p.error("Enable assertions and choose an unused archive path")
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        for name, data in audit(folder).items():
            target = DOC / name
            if args.save:
                target.write_text(data)
            assert target.read_text() == data, name
        if args.archive:
            pack(folder, args.archive)
    print("C42 mechanical checks passed. Unpowered trial only.")
