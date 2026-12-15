"""Reconcile native Gerber coordinates, stencil flashes, purchasing and job scope."""

import csv
import io
import re
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from c37_design import ROOT
from verify_c10 import rows

SHOP = ROOT / "shop"
# Width, height, Y of lower edge in the native plot, total refs, top stencil refs, flashes
BOARDS = {
    "W": ("power", 94, 58, 0, 107, 100, 310),
    "A": ("insert", 100, 100, -100, 140, 118, 324),
    "P": ("panel", 326, 149, 0, 193, 163, 568),
}
SPECIAL = {"W.U1": 16, "W.U4": 16, "P.U1": 44}
COORD = re.compile(r"X(-?\d+)Y(-?\d+)D0([123])\*")
SCALE = Decimal("1000000")


def index(path, key):
    data = rows(path)
    refs = {r[key]: r for r in data}
    assert len(data) == len(refs), path
    return refs


def point(x, y):
    a, b = Decimal(x) * SCALE, Decimal(y) * SCALE
    assert (int(a), int(b)) == (a, b)
    return int(a), int(b)


def flashes(plot, tag):
    """Only KiCad 9 X2 metric 4.6 output. Refuse a different coordinate format."""
    assert "%FSLAX46Y46*%" in plot and "%MOMM*%" in plot
    flashes = defaultdict(list)
    active = None
    for line in plot.splitlines():
        if line.startswith("%TO." + tag + ","):
            fields = line[:-2].split(",")
            active = fields[1] if tag == "C" else tuple(fields[1:3])
        elif line == "%TD*%":
            active = None
        elif line.endswith("D03*"):
            if tag == "C":
                assert active and active.isascii(), line
            if active:
                x, y, _ = COORD.fullmatch(line).groups()
                flashes[active].append((int(x), int(y)))
    return flashes


def artwork(path, board, pose, *, layout=None):
    name, w, h, base, refs, count, total = BOARDS[board] if layout is None else layout
    assert len(pose) == refs
    with ZipFile(path) as z:

        def read(layer):
            return z.read(name + "-" + layer + ".gbr").decode()

        edges = [(int(x), int(y)) for x, y, _ in COORD.findall(read("Edge_Cuts"))]
        x, y = zip(*edges)
        assert (min(x), max(x)) == point(0, w) and (min(y), max(y)) == point(base, base + h)
        copper = {side: flashes(read(side + "_Cu"), "P") for side in ("F", "B")}
        paste = flashes(read("F_Paste"), "C")
        if name + "-B_Paste.gbr" in z.namelist():
            assert not flashes(read("B_Paste"), "C")
    assert len(paste) == count and sum(map(len, paste.values())) == total
    assert paste.keys() <= pose.keys()
    for ref, r in pose.items():
        side = r["side"]
        assert side in {"F.Cu", "B.Cu"}
        pads = copper[side[0]]
        assert point(r["pad_x"], r["pad_y"]) in pads[ref, r["marked_pad"]], (board, ref)
        if ref not in paste:
            continue
        assert side == "F.Cu"
        positions = paste[ref]
        assert len(set(positions)) == len(positions), ref
        lands = {p for (part, _), points in pads.items() if part == ref for p in points}
        key = board + "." + ref
        if key in SPECIAL:
            assert len(positions) == SPECIAL[key]
            # Split apertures are intentionally offset from the EP and power pad centres.
            # Maintain the approved reference pattern relative to the component origin.
            ox, oy = point(r["origin_x"], r["origin_y"])
            offsets = Counter((abs(x - ox), abs(y - oy)) for x, y in positions if (x, y) not in lands)
            assert (
                offsets
                == {
                    "W.U1": Counter({(900000, 687500): 4, (712500, 875000): 4, (250000, 630000): 4}),
                    "W.U4": Counter({(250000, 1530000): 4, (0, 630000): 2}),
                    "P.U1": Counter({(875000, 875000): 4}),
                }[key]
            ), (key, offsets)
        else:
            if key == "W.J1":  # Through-slot shell tabs are a separate solder operation.
                lands -= set(pads["J1", "S1"])
            assert Counter(positions) == Counter(lands), key
    return paste


def natural(ref):
    return re.sub(r"\d+", lambda m: m[0].zfill(5), ref)


def table(path, data, save):
    text = io.StringIO()
    w = csv.DictWriter(text, fieldnames=list(data[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(data)
    if save:
        path.write_text(text.getvalue())
    assert path.read_text() == text.getvalue(), path


def generate(out, save=False):
    if save:
        SHOP.mkdir(exist_ok=True)
    manifest = index(ROOT / "manifest.csv", "ref")
    demand = [ref for r in rows(ROOT / "orders.csv") for ref in r["placements"].split()]
    assert len(demand) == len(set(demand)) == 440
    orders = {ref: r for r in rows(ROOT / "orders.csv") for ref in r["placements"].split()}
    assert set(orders) == set(manifest) and len(orders) == 440
    lots = {r["sku"]: r for f in ["sourcing.csv", "distributor.csv"] for r in rows(ROOT / f)}
    service = index(ROOT / "service.csv", "ref")
    summary = {}
    excluded = []
    for board, (name, width, height, base, n, count, total) in BOARDS.items():
        folder = out / "factory-163" if board == "P" else out
        pose = index(out / (name + "-orientation.csv"), "ref")
        paste = artwork(folder / (name + "-plots-REVIEW.zip"), board, pose)
        assert set(pose) == {k[2:] for k in manifest if k.startswith(board + ".")}
        summary[board] = dict(
            checked_markers=n, top_stencil_refs=count, flashes=total, lower_left_mm=[0, base]
        )
        if board == "P":
            factory = index(folder / "positions.csv", "Designator")
            assert (
                factory.keys()
                == paste.keys()
                == {k[2:] for k, r in manifest.items() if r["operation"] == "Panel factory"}
            )
            for k, row in factory.items():
                assert row["Layer"] == "Top"
                assert point(row["Mid X"].removesuffix("mm"), row["Mid Y"].removesuffix("mm")) == point(
                    pose[k]["origin_x"], pose[k]["origin_y"]
                )
                assert float(row["Rotation"]) % 360 == float(pose[k]["rotation"]) % 360
            continue
        if board == "W":
            assert service.keys() == paste.keys()
            for k, r in service.items():
                assert all(r[field] == x for field, x in pose[k].items())
        parts = index(ROOT / ("power" if board == "W" else "audio") / "bom.csv", "Reference")
        assert parts.keys() == pose.keys()
        revision = "C37D S2" if board == "W" else "C37"
        groups = defaultdict(list)
        place = []
        for ref in sorted(pose, key=natural):
            r = pose[ref]
            key = board + "." + ref
            m = manifest[key]
            assert (
                parts[ref]["Part_or_value"] == m["design"] == r["value"]
                and m["footprint"] == parts[ref]["Footprint"]
            )
            if ref not in paste:
                if board == "W":
                    operation = "Direct leads only" if ref == "J4" else "Owner"
                elif m["operation"] == "Insert tails":
                    operation = "Owner tails"
                else:
                    assert ref == "K1" or m["footprint"].startswith("Capacitor_THT:")
                    operation = "Optional insert through-hole"
                excluded.append(
                    dict(
                        board=board,
                        revision=revision,
                        ref=ref,
                        operation=operation,
                        side=r["side"],
                        marked_pad=r["marked_pad"],
                        pad_x_mm=r["pad_x"],
                        pad_y_mm=r["pad_y"],
                        item=m["item"]
                        if operation not in ("Direct leads only", "Owner tails")
                        else m["design"],
                        note=parts[ref]["Note"],
                    )
                )
                continue
            if board == "A":
                assert m["operation"] == "Owner"
            assert m["basis"] == "list" and orders[key]["source"] == m["source"]
            lot = m["lot"]
            if lot:
                product = lots[lot]
                assert m["item"] == product["model"] and key in product["placements"].split()
                assert product["url"] == m["source"]
                maker = product["maker"]
            else:
                assert m["source"].startswith("https://www.ti.com/") and m["source"].endswith(
                    "/" + m["item"]
                )
                maker = "Texas Instruments"
            groups[maker, m["item"], lot, m["footprint"], m["source"]].append(ref)
            place.append(
                dict(
                    board=board,
                    revision=revision,
                    ref=ref,
                    mpn=m["item"],
                    side="Top",
                    origin_x_mm=r["origin_x"],
                    origin_y_mm=r["origin_y"],
                    kicad_deg=r["rotation"],
                    marked_pad=r["marked_pad"],
                    pad_x_mm=r["pad_x"],
                    pad_y_mm=r["pad_y"],
                    paste_flashes=len(paste[ref]),
                )
            )
        grouped = [
            dict(
                board=board,
                revision=revision,
                maker=maker,
                mpn=item,
                supplier_code=sku,
                footprint=fp,
                qty_per_board=len(refs),
                refs=" ".join(refs),
                source=url,
            )
            for (maker, item, sku, fp, url), refs in groups.items()
        ]
        table(SHOP / (name + "-bom.csv"), grouped, save)
        table(SHOP / (name + "-positions.csv"), place, save)
        summary[board]["smt_lots"] = len(groups)
    assert Counter(r["operation"] for r in excluded) == {
        "Direct leads only": 1,
        "Owner": 6,
        "Owner tails": 9,
        "Optional insert through-hole": 13,
    }
    table(SHOP / "non-smt.csv", excluded, save)
    shared = []
    for sku, lot in sorted(lots.items()):
        refs = lot["placements"].split()
        w, a = ([k for k in refs if k.startswith(b + ".")] for b in "WA")
        if not (w and a):
            continue
        assert sorted(refs) == sorted(
            ref for ref, m in manifest.items() if m["lot"] == sku and not ref.startswith("P.")
        )
        buy = int(lot["buy_qty"])
        assert buy >= max(len(refs), int(lot["minimum_qty"]))
        assert all(int(orders[k]["paid_qty"]) == buy for k in refs)
        shared.append(
            dict(
                supplier_code=sku,
                maker=lot["maker"],
                mpn=lot["model"],
                value=lot["value"],
                power_refs=" ".join(sorted(w, key=natural)),
                insert_refs=" ".join(sorted(a, key=natural)),
                installed=len(refs),
                minimum=lot["minimum_qty"],
                buy_once=buy,
                extras=buy - len(refs),
                source=lot["url"],
            )
        )
    assert manifest["W.R40"]["lot"] == manifest["A.R53"]["lot"] == "C861311"
    assert manifest["W.R41"]["lot"] == manifest["A.R63"]["lot"] == "C861530"
    assert manifest["W.R42"]["lot"] == manifest["A.R51"]["lot"] == "C861590"
    table(SHOP / "shared-lots.csv", shared, save)
    summary["shared_lots"] = len(shared)
    return summary


def rfq(out, destination):
    """Package this run's A/W review files, without budget or unrelated PCB jobs."""
    assert __debug__ and (out / "checks.json").read_bytes() == (ROOT / "checks.json").read_bytes()
    assert destination.suffix == ".zip"
    files = {}
    for folder, board, symbol in (("power", "power", "RMX_C37W"), ("audio", "insert", "RMX_C37A")):
        local = ROOT / folder
        names = ["sym-lib-table", "fp-lib-table", "bom.csv", "components.json", symbol + ".kicad_sym"]
        names.extend(board + ext for ext in (".kicad_pcb", ".kicad_sch", ".kicad_pro"))
        for part in rows(local / "bom.csv"):
            library, footprint = part["Footprint"].split(":")
            if library.startswith("RMX_"):
                names.append(f"{library}.pretty/{footprint}.kicad_mod")
        for name in set(names):
            files[f"c37/{folder}/{name}"] = (local / name).read_bytes()
    for name in (
        "non-smt",
        "shared-lots",
        "power-bom",
        "power-positions",
        "insert-bom",
        "insert-positions",
    ):
        key = f"c37/shop/{name}.csv"
        files[key] = (SHOP / (name + ".csv")).read_bytes()
    for name in (
        "service.csv",
        "fit-record.html",
        "shunt-check.html",
        "relay-check.html",
        "sourcing.csv",
        "distributor.csv",
        "manifest.csv",
    ):
        files["c37/" + name] = (ROOT / name).read_bytes()
    for board, folder in (("power", "power"), ("insert", "audio")):
        assert (out / (board + "-parts.csv")).read_bytes() == files[f"c37/{folder}/bom.csv"]
        for ext in ("plots-REVIEW.zip", "schematic.pdf", "orientation.csv"):
            name = board + "-" + ext
            files["plots/" + name] = (out / name).read_bytes()
    brief = (
        (ROOT / "service.md")
        .read_text()
        .split("## Comparing")[0]
        .replace(
            "[release record](TEST.md)",
            "release record (C502 ≤10 µA and C414/C434 ≤0.30 µA each at operating bias and temperature)",
        )
    )
    assert "A.R57" not in brief and "W.R41 shares C861530 with A.R63" in brief
    assert "USB4125-GF-A-0190" in brief and "C37D POWER S2" in brief
    for link in re.findall(r"\]\((?!https?://|#)([^)]+)\)", brief):
        assert "c37/" + link in files, link
    files["c37/service.md"] = brief.encode()
    files["START-HERE.txt"] = (
        "AFX-1000C / QUOTE AND ENGINEERING REVIEW ONLY. Hold fabrication, purchasing and powered tests.\n"
        "Read c37/service.md first. Use c37/shop for the proposed BOM and positions.\n"
        "W = C37D POWER S2, 100 top placements, six USB contacts and four separately soldered stakes.\n"
        "A = C37 insert option, 118 top placements with negative Y and 13 optional through-hole parts.\n"
        "The panel is out of scope. Return an overlay, exceptions and inspection plan for review.\n"
    ).encode()
    files["SHA256SUMS"] = "".join(
        f"{sha256(b).hexdigest()}  {k}\n" for k, b in sorted(files.items())
    ).encode()
    with ZipFile(destination, "x", ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()):
            z.writestr(name, data)
    with ZipFile(destination) as z:
        assert {key: z.read(key) for key in z.namelist()} == files


if __name__ == "__main__":
    import sys

    print(generate(Path(sys.argv[1]), save=True))
