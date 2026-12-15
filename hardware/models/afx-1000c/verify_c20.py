"""Render C20 and compare the STL geometry, wiring assumptions and cost against C19."""

import argparse
import csv
import json
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import trimesh
from c19_costs import validate
from c20_fit import fit
from verify_c10 import rows

MODEL = Path(__file__).resolve().parent
ROOT = MODEL / "c20"
OLD = MODEL / "c12/mechanical"
REAR = ROOT / "mechanical/rear.scad"


def render(job):
    src, name, path, pad = job
    args = ["openscad", "-o", path, "-D", f'part="{name}"']
    if pad:
        args += ["-D", "takeup=0.7"]
    result = subprocess.run([*args, src], check=True, text=True, stderr=subprocess.PIPE)
    assert "WARNING" not in result.stderr and "ERROR" not in result.stderr, (name, result.stderr)


def validate_electronics():
    cost = validate()
    baseline = json.loads((MODEL / "c19/checks.json").read_text())
    assert baseline["estimated_nzd"] == cost["total"]
    (jacks,) = [r for r in rows(MODEL / "c19/orders.csv") if r["source"].endswith("/C18080.html")]
    assert (jacks["paid_qty"], jacks["currency"], jacks["unit"]) == ("5", "USD", "0.1373")
    parts = json.loads((MODEL / "c19/audio/components.json").read_text())
    pins = {r["ref"]: {p["number"]: p["net"] for p in r["pins"]} for r in parts}
    for side in ("IN", "OUT"):
        for i, channel in enumerate("LR", 1):
            assert pins[f"J_{side}{i}"] == {"1": f"{side}_{channel}", "2": "GND"}
    return cost


def verify(out, write=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use an empty output directory and enable assertions")
    cost = validate_electronics()
    orders = rows(OLD / "print.csv")
    orders.append(dict(name="jackKey", qty="5"))  # One trial key and four production parts.
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        legacy = tmp / "baseR.stl"
        padded = tmp / "adjusted.stl"
        jobs = [(OLD / "chassis.scad", "baseR", legacy, False), (REAR, "jackKey", padded, True)]
        for row in orders:
            name = row["name"]
            source = REAR if name in ("rcaFit", "baseR", "jackKey", "serviceFit") else OLD / "chassis.scad"
            jobs.append((source, name, out / (name + ".stl"), False))
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(render, jobs))
        test = fit(legacy, out, padded)
        grams = 0
        for row in orders:
            name = row["name"]
            stl = trimesh.load_mesh(out / (name + ".stl"))
            assert stl.is_volume and stl.is_watertight and len(stl.split()) == 1, name
            mass = stl.volume * 1.24e-3 * int(row["qty"])
            grams += mass
            computed = dict(
                zip(("x_mm", "y_mm", "z_mm"), map(lambda dim: str(round(float(dim), 2)), stl.extents))
            )
            computed["solid_g_total"] = str(round(float(mass), 2))
            if name not in ("rcaFit", "baseR", "jackKey", "serviceFit"):
                assert all(row[k] == v for k, v in computed.items()), (name, row, computed)
            row.update(computed)
        assert grams * 1.2 < 1000
        listing = ROOT / "mechanical/print.csv"
        if write:
            with listing.open("w") as f:
                writer = csv.DictWriter(f, fieldnames=list(orders[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(orders)
        assert rows(listing) == orders
        for name in ("rcaFit.stl", "jackKey.stl", "serviceFit.stl"):
            example = ROOT / "mechanical" / name
            if write:
                shutil.copy(out / name, example)
            # ASCII facet order can vary across OpenSCAD builds.
            src = trimesh.load_mesh(example)
            actual = trimesh.load_mesh(out / name)
            assert src.is_volume and actual.identifier_hash == src.identifier_hash
        report = dict(
            status="HOLD for printed fit, parts, vendor review, delivered quote and C19 bench checks",
            electronics="C19",
            estimated_nzd=cost["total"],
            allowances_nzd=cost["allowances"],
            print_files=len(orders),
            print_count=sum(int(r["qty"]) for r in orders),
            total_solid_pla_g=round(float(grams), 1),
            with_20_percent_process_allowance_g=round(float(grams) * 1.2, 1),
            fit=test,
        )
        check = ROOT / "checks.json"
        if write:
            check.write_text(json.dumps(report, indent=2) + "\n")
        assert json.loads(check.read_text()) == report
        return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stl", type=Path, required=True)
    p.add_argument("--write", action="store_true", help="Regenerate print list, fit STLs and results")
    args = p.parse_args()
    args.stl.mkdir(exist_ok=True)
    print(verify(args.stl, args.write))
