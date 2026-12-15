"""C49 Home NZ paired assembly. Reuse the three board layouts and verify both changed populations."""

import argparse
import json
import math
import re
import subprocess
import tempfile
from decimal import Decimal as D
from pathlib import Path
from zipfile import ZipFile

import c46_loss
import c48_source
import c49_alt
import c49_costs
import c49_display
import c49_fault
import c49_probes
import c49_ramp
import c49_sequence
from c37_shop import table
from c40_package import checked_zip
from c45_limits import FAST, LOW, SLOW
from c48_cost import breakdown
from c48_package import assemble
from c48_supply_card import drawing
from c49 import lever, screen
from c49.sequence.regulator import check as regulator
from c49.sourcing import compare as sourcing
from c49_fault import CHARGE, MAX_MA, MIN_MA, ROOT
from home_c48 import ORIGINAL, PART
from nz_c48 import FREE, FREIGHT, HOME, NZ, SHOP, choose, priced
from verify_c07 import check
from verify_c10 import rows

OLD = "35ZLH100MEFC6.3X11"
NEW = "35YXF47MEFC6.3X11"
MPN = "RT0805BRD07100KL"
CODE = "3496713"
URL = SHOP + "yageo/rt0805brd07100kl/res-100k-0-1-0-125w-0805-thin/dp/" + CODE
BASE = ROOT.parent


def limits():
    rmin, rmax = screen.MEASURES["r38_kOhm"]
    lo, hi = 25230 / rmax**1.016, 22980 / rmin**0.94
    assert MIN_MA < lo < hi < MAX_MA
    assert screen.MEASURES["u15_mA"] == (MIN_MA, MAX_MA)
    assert screen.MEASURES["charge_uF"] == (0, CHARGE)
    catalogue = 47 * 1.2 + 5.17 + 0.22
    assert catalogue < CHARGE
    baseline = screen.MEASURES["running_mA"][1] + 0.03
    charge = CHARGE * 5.17
    charge_ms = (CHARGE + 0.12) * 5.17 / (MIN_MA - baseline)
    previous_ms = (130 + 0.12) * 5.17 / (MIN_MA - baseline)
    filtered = baseline + charge / FAST / (-math.expm1(-90 / SLOW))
    assert charge_ms < 2.5 < 3 < previous_ms and filtered < LOW
    return dict(
        calculated_limit_mA=[round(lo, 3), round(hi, 3)],
        screen_mA=[MIN_MA, MAX_MA],
        catalogue_uF=round(catalogue, 3),
        extra_uC_per_90ms=charge,
        limit_ms=round(charge_ms, 5),
        resistor_only_ms=round(previous_ms, 5),
        filtered_mA=round(filtered, 4),
    )


def orders(save):
    orders = rows(NZ / "orders.csv")
    before = breakdown(orders)
    assert before.total() == D("792.11")

    def refs():
        return sorted(ref for row in orders for ref in row["placements"].split())

    previous = refs()
    by_part = {r["order"]: r for r in orders}
    old, new = by_part[OLD], by_part[NEW]
    assert old["placements"] == "A.C500 A.C51 A.C54" and new["paid_qty"] == "10"
    old["placements"] = "A.C51 A.C54"
    new["placements"] += " A.C500"
    assert len(new["placements"].split()) == 5
    line = by_part["RT0805BRD0764K9L"]
    assert line["placements"] == "W.R38" and line["nzd_incl_gst"] == "1.89"
    line.update(order=MPN, paid_qty="10", currency="NZD", unit="0.18055", nzd_incl_gst="1.81", source=URL)
    after = breakdown(orders)
    assert previous == refs() and len(previous) == 443
    assert after.total() == D("792.03") and before - after == {"Power": D(".08")}
    offers = rows(NZ / "offers.csv")
    offers.append(
        dict(
            code=CODE,
            mpn=MPN,
            minimum="10",
            multiple="10",
            unit_ex_gst="0.157",
            listed_stock="8822",
            placements="W.R38",
            source=URL,
        )
    )
    prices = priced(orders, offers)
    cart = rows(NZ / "element14.csv")
    cart.append(
        dict(
            code=CODE,
            qty="10",
            mpn=MPN,
            placements="W.R38",
            net_NZD="1.570",
            inclusive_NZD="1.81",
            previous_NZD="",
            previous_qty="",
            previous_source="",
            source=URL,
        )
    )
    assert {r["code"] for r in cart} == set(prices)
    for r in cart:
        p = prices[r["code"]]
        assert p["gross"] == D(r["inclusive_NZD"]) and p["net"] == D(r["net_NZD"]) and p["delta"] == 0
    net = sum(p["net"] for p in prices.values())
    assert net == D("68.580") and net >= FREE + D("2")
    alternatives = priced(rows(HOME / "orders.csv"), offers[:-1])
    alternatives[CODE] = dict(prices[CODE], delta=D("-0.08"))
    assert min(choose(alternatives, buffer=D("2")))[1] == net
    for name, records in [("orders", orders), ("element14", cart), ("offers", offers)]:
        table(ROOT / (name + ".csv"), records, save)
    for name, key in [("power-bom", "refs"), ("power-positions", "ref")]:
        data = rows(NZ / (name + ".csv") if name == "power-bom" else HOME / (name + ".csv"))
        (part,) = [r for r in data if r[key] == "R38"]
        assert part["mpn"] == "RT0805BRD0764K9L"
        part.update(mpn=MPN)
        if key == "refs":
            part.update(supplier_code=CODE, source=URL)
        table(ROOT / (name + ".csv"), data, save)
    manual = rows(BASE / "c48/non-smt.csv")
    for row in manual:
        if "C500" in row.values():
            for k, v in row.items():
                row[k] = v.replace(OLD, NEW)
    assert sum(NEW in r.values() for r in manual) == 5
    table(ROOT / "non-smt.csv", manual, save)
    return dict(
        estimated_NZD=str(after.total()),
        element14_net_NZD=str(net),
        element14_delivery_NZD="0.00",
        threshold_NZD=str(FREE),
        same_cart_with_freight_NZD=str(after.total() + FREIGHT),
    )


def firmware():
    results = {}
    with tempfile.TemporaryDirectory() as folder:
        for key, name in [
            ("rollover", "c49/firmware/test.cpp"),
            ("audio", "c44/firmware/test.cpp"),
            ("permission", "c33/firmware/permission_test.cpp"),
            ("knob_scan", "c49/firmware/scan_test.cpp"),
            ("calibration", "c49/firmware/calibration_test.cpp"),
        ]:
            exe = Path(folder) / key
            extra = ["-DAFX_C49", "-I", ROOT / "firmware/host"] if key == "calibration" else []
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    "-O2",
                    "-DAFX_C08",
                    "-DAFX_C09",
                    *extra,
                    "-I",
                    BASE.parents[1] / "firmware",
                    "-I",
                    BASE.parents[1] / "firmware/full_engine",
                    BASE / name,
                    "-o",
                    exe,
                ],
                check=True,
            )
            results[key] = subprocess.check_output([exe], text=True).splitlines()
    assert results["rollover"] == [
        f"{rate} MHz, 16200000 synthetic blocks, C44 false flags {flags}, C49 none"
        for rate, flags in [(200, 754), (240, 904)]
    ]
    return dict(
        profile="c49",
        host_tests=results,
        arm_reference=json.loads((ROOT / "firmware/build-check.json").read_text())["afx_1000c_c49"],
    )


def evaluate(save=False, spice=False, mesh=False):
    screen.test()
    supply = c48_source.check(save, root=ROOT, limits=(MIN_MA, MAX_MA))
    fault = c49_fault.verify(spice, save)
    decay = c46_loss.check(save, spice, root=ROOT, local_uF=CHARGE - 5.17)
    report = dict(
        status="C49 engineering hold. No orders, fabrication, flashing or powered use.",
        firmware=firmware(),
        combined_order=orders(save),
        sourcing_study=sourcing.verify(spice),
        u14_alternatives=c49_alt.verify(spice,save),
        insert=limits(),
        input_supply=supply,
        cold_start=c49_ramp.verify(save),
        sequence_study=c49_sequence.verify(save, spice),
        regulator_study=regulator.verify(rerun=spice),
        probe_review=c49_probes.verify(save, mesh),
        display_feed=c49_display.verify(save, spice),
        fault=fault,
        loss=decay,
    )
    c49_costs.verify_book(ROOT / "costs.xlsx")
    for name, s in [
        ("checks.json", json.dumps(report, indent=2) + "\n"),
        ("supply.svg", drawing(supply, "C49")),
    ]:
        if save:
            (ROOT / name).write_text(s)
        assert (ROOT / name).read_text() == s
    return report


def populate(files, temp):
    def replace(name, old, new, times=1):
        data = files[name]
        assert data.count(old.encode()) == times, (name, old)
        files[name] = data.replace(old.encode(), new.encode())

    # Change only the value fields of the two existing footprints.
    for name, n in [
        ("c45/service.csv", 2),
        ("c48/assembly.html", 1),
        ("review/power-orientation.csv", 1),
        ("c46/power/RMX_C45BW.kicad_sym", 1),
        ("c46/power/bom.csv", 1),
        ("c46/power/components.json", 1),
        ("c46/power/power.kicad_sch", 2),
        ("c46/power/power.kicad_pcb", 1),
    ]:
        replace(name, "64.9k 0.1%", "100k 0.1%", n)
    audio = "c47/audio/"
    replace(audio + "insert.kicad_sch", "C44 FIRMWARE ONLY", "C49 FIRMWARE ONLY")
    for name, anchor, count in [
        (audio + "RMX_C47A.kicad_sym", 'C47A_C500"', 1),
        (audio + "insert.kicad_sch", 'C47A_C500"', 2),
        (audio + "insert.kicad_pcb", '"Reference" "C500"', 1),
        (audio + "components.json", '"ref": "C500"', 1),
        (audio + "bom.csv", "C500,", 1),
        ("review/insert/insert-orientation.csv", "C500,", 1),
        ("c48/assembly.html", '"C500":', 1),
    ]:
        fragments = files[name].decode().split(anchor)
        assert len(fragments) == count + 1, name
        for j in range(1, len(fragments)):
            tail = fragments[j]
            assert "100uF 35V" in tail[:800], name
            tail = tail.replace("100uF 35V", "47uF 35V", 1)
            if OLD in tail[:320]:
                tail = tail.replace(OLD, NEW, 1)
            if "ZLH.pdf" in tail[:800]:
                tail = tail.replace("ZLH.pdf", "YXF.pdf", 1)
            fragments[j] = tail
        files[name] = anchor.join(fragments).encode()
    for name in ("c48/assembly.html", audio + "components.json", audio + "bom.csv"):
        assert files[name].count(NEW.encode()) == 1 and files[name].count(OLD.encode()) == 2, name
    assert files[audio + "insert.kicad_sch"].count(b"YXF.pdf") == 1
    # Recheck the actual projects, including unchanged net assignments, then replace both PDFs.
    for prefix, name, pdf, ref, old, new in [
        (audio, "insert", "review/insert/insert-schematic.pdf", "C500", "100uF 35V", "47uF 35V"),
        ("c46/power/", "power", "review/power-schematic.pdf", "R38", "64.9k 0.1%", "100k 0.1%"),
    ]:
        folder = temp / name
        for key, data in files.items():
            if key.startswith(prefix):
                path = folder / key.removeprefix(prefix)
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(data)
        board = name + ".kicad_pcb"
        baseline = (BASE / prefix / board).read_bytes().replace(ORIGINAL.encode(), PART.encode())
        _, right = baseline.split(f'(property "Reference" "{ref}"'.encode())
        assert (folder / board).read_bytes() == baseline[: len(baseline) - len(right)] + right.replace(
            old.encode(), new.encode(), 1
        )
        expected = json.loads((folder / "components.json").read_text())
        original = json.loads((BASE / prefix / "components.json").read_text())
        for a, b in zip(original, expected, strict=True):
            assert a["pins"] == b["pins"] and a["ref"] == b["ref"] and a["footprint"] == b["footprint"]
            if a["ref"] == ref:
                assert a["part"] == old and b["part"] == new
            elif name == "power" and a["ref"] == "U5":
                assert b["part"] == "LTC6994CS6-1#TRMPBF"
            else:
                assert a == b
        check(folder, name, expected, temp)
        output = temp / (name + ".pdf")
        subprocess.run(
            ["kicad-cli", "sch", "export", "pdf", "-o", output, folder / (name + ".kicad_sch")], check=True
        )
        files[pdf] = output.read_bytes()
        extracted = b" ".join(subprocess.check_output(["pdftotext", "-layout", output, "-"]).split())
        assert new.encode() in extracted and ref.encode() in extracted
        if name == "insert":
            assert b"C49 FIRMWARE ONLY" in extracted and b"C44 FIRMWARE ONLY" not in extracted
        assert extracted.count(old.encode()) == (2 if name == "insert" else 0)


def package(review, archive, report):
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        parent = temp / "parent.zip"
        assemble(review, parent, home=True, nz=True)
        with ZipFile(parent) as z:
            files = {k: z.read(k) for k in z.namelist() if k != "SHA256SUMS"}
        assert files["c48/orders.csv"] == (NZ / "orders.csv").read_bytes()
        populate(files, temp)
        c49_probes.locations(files["c48/assembly.html"].decode(), temp / "power/power.kicad_pcb")
        for stem in ("supply", "cold-probes"):
            output = temp / (stem + ".pdf")
            subprocess.run(["inkscape", ROOT / (stem + ".svg"), "-o", output], check=True)
            files["review/" + output.name] = output.read_bytes()
    for name in ("README.md", "demand.csv", "timing.csv", "parts.csv", "enable.cir", "sense.cir"):
        files[f"c49/sequence/{name}"] = (ROOT / "sequence" / name).read_bytes()
    for name in sourcing.FILES:
        files[f"c49/sourcing/{name}"] = (sourcing.HERE / name).read_bytes()
    for name in regulator.FILES:
        files[f"c49/sequence/regulator/{name}"] = (regulator.HERE / name).read_bytes()
    files["c49/lever.py"] = (ROOT / "lever.py").read_bytes()
    stops = lever.inspect(files.__getitem__)
    assert all(item["seat_spread_counts"] < 16 for item in stops.values())
    files["c49/lever.json"] = (json.dumps(stops, indent=2) + "\n").encode()
    # Keep the parent filenames for inherited board, schematic and bench links.
    for dest, names in [
        ("c48", "orders.csv non-smt.csv supply.svg source.csv startup.csv overlap.csv"),
        ("c46", "power-bom.csv power-positions.csv"),
        ("c45", "screen.csv screen.py"),
        (
            "c49",
            "firmware/README.md firmware/AudioTransfer.h firmware/CalibrationGate.h firmware/LeverGate.h firmware/host/daisy.h firmware/calibration_test.cpp firmware/CallbackClock.h firmware/KnobScan.h firmware/scan_test.cpp firmware/test.cpp firmware/check_image.py firmware/build-check.json",
        ),
        ("c48h/nz", "offers.csv element14.csv"),
        (
            "c49",
            "README.md costs.xlsx COLD.md cold.py cold-demand.csv cold-probes.svg probe-offsets.csv probe-copper.json DISPLAY.md display-peaks.csv display-spice.csv recharge.py checks.json crossings.csv release.csv trip.csv fine.csv",
        ),
    ]:
        for name in names.split():
            files[dest + "/" + name] = (ROOT / name).read_bytes()
    for name in ("c09/firmware/check_image.py", "c33/firmware/Permission.h"):
        files[name] = (BASE / name).read_bytes()
    for name in (
        "Calibration.h",
        "WireFormat.h",
        "RelayFeedback.h",
        "full_engine/ControlReset.h",
        "full_engine/ControlRecovery.h",
    ):
        files["review/controls/" + Path(name).name] = (BASE.parents[1] / "firmware" / name).read_bytes()
    files["c47/orders.csv"] = files["c48/orders.csv"]
    meta = json.loads(files["c48/checks.json"])
    meta.update(report, estimated_NZD=report["combined_order"]["estimated_NZD"])
    files["c48/checks.json"] = files["review/checks.json"] = (json.dumps(meta, indent=2) + "\n").encode()
    for dest in ["c48/README.md", "c48h/README.md", "START-HERE.txt"]:
        files[dest] = files[dest].replace(b"792.11", b"792.03")
    msg = "C49 HOME NZ only. Fit W.R38 = 100k 0.1% and A.C500 = 47uF 35V together. See c49/README.md."
    files["START-HERE.txt"] = (msg + "\n").encode() + files["START-HERE.txt"].replace(
        b"C48B HOME NZ.", b"C49 HOME NZ."
    )
    files["START-HERE.txt"] = (
        files["START-HERE.txt"]
        .replace(b"AFX-1000C C48B evaluation.", b"AFX-1000C C49 evaluation.")
        .replace(b"the C48B pairing caption", b"the C49 firmware caption")
    )
    files["START-HERE.txt"] += (
        b"\nUse PROFILE=c49 for review builds. See c49/firmware/README.md. C44 has a timer rollover fault.\n"
    )
    files["START-HERE.txt"] += b"\nSee c49/sourcing/README.md for updated prices and missing stock. No substitutes approved.\n"
    files["START-HERE.txt"] += b"\nCold RUN fixture review / review/cold-probes.pdf and c49/COLD.md\n"
    files["c48/service.md"] = ("**" + msg + "**\n\n").encode() + files["c48/service.md"]
    files["c48/assembly.html"] = (
        files["c48/assembly.html"]
        .replace(b"C48B + C47B + C45B", b"C49 HOME NZ")
        .replace(b"</header>", ("</header><p><strong>" + msg + "</strong></p>").encode())
    )
    files["c48h/nz/README.md"] = (
        b"# C49 Home NZ\n\nUse the [paired parts and sourcing notes](../../c49/README.md) and [one order sheet](../../c48/orders.csv). Hold fabrication.\n"
    )
    doc = files["c48/README.md"].decode().replace("C44 profile", "C49 profile")
    i = doc.index("If both converter branches")
    j = doc.index("Verify sequencing", i)
    doc = (
        doc[:i]
        + "The C49 full-display overlap estimate is 2.193 A against a provisional 2.252 A breaker floor. "
        + doc[j:]
    )
    files["c48/README.md"] = (
        "**"
        + msg
        + "**\n\n"
        + doc.replace("python3 nz_c48.py", "python3 verify_c49.py").replace(
            "C48B-HOME-NZ.zip", "C49-HOME-NZ.zip"
        )
    ).encode()
    doc = files["c48/SUPPLY.md"].decode()
    i = doc.index("**Full display")
    j = doc.index("On a clean cold start", i)
    doc = (
        doc[:i]
        + """At 305 mA on U15 and 545 mA on U2, the full 350 mA display leaves just 59.7 mA below the provisional trip estimate and 14.2 mV above the boost floor. See the [display sweep](overlap.csv) and [C49 conditions](../c49/README.md). Include ripple, row peaks and recharge in the actual measurements.

"""
        + doc[j:]
    )
    doc = (
        doc.replace("C48B · Adapter", "C49 · Adapter")
        .replace("456 mA", "305 mA")
        .replace("2.128 to 2.534", "1.909 to 2.314")
    )
    doc = doc.replace("[calculation](../c48_source.py)", "[C49 calculation](../c49/README.md)")
    i = doc.index("[updated insert limits]")
    j = doc.index(" Check U1", i)
    doc = doc[:i] + "[C49 insert limits](../c49/README.md)." + doc[j:]
    doc = doc.replace(
        "## Independent check during slew",
        """## Independent check during slew

The [C49 cold-start check](../c49/COLD.md) accounts for the rising input at W.U4. The following fixed-input examples alone cannot screen a cold start.""",
    )
    files["c48/SUPPLY.md"] = doc.encode()
    for folder, names in [
        ("c45", "screen.py screen.csv"),
        ("c48", "orders.csv non-smt.csv source.csv startup.csv overlap.csv supply.svg"),
        ("c46", "power-bom.csv power-positions.csv"),
        ("c48h/nz", "offers.csv element14.csv"),
    ]:
        for name in names.split():
            files["c49/README.md"] = files["c49/README.md"].replace(
                f"]({name})".encode(), f"](../{folder}/{name})".encode()
            )
    # The legacy library needs its own three-relay template for its self-test.
    # Never present that template or its voltage predictions as C49 instructions.
    files["c38/pickup.md"] = """# C49 Home NZ relay checks

**Engineering hold.** Only K1 and K3 are fitted. This directory contains shared checker code. Do not fill out c38/pickup.csv. It is an old three-relay test fixture.

Use the [C47B probe map](../c47/probes.svg). On a separately cleared test fixture, confirm both poles transfer from released contacts and repeat hot. Record the actual winding temperature. K3 voltage is C minus D. Ballast voltage is A minus B. Use the combined resistance of both complete parallel strings at operating temperature and record the hottest terminal of any of the four ballast parts. Check both channels in MAIN, SEND and MAIN again. Keep the underlying waveforms.

Copy these seven templates into a separate directory for one serial. Keep their original filenames.

- [Input pads](../c44/pads.csv)
- [K1 and K3 pickup](../c44/pickup.csv)
- [Gain ranges](ranges.csv)
- [C49 thresholds and charge](../c45/screen.csv)
- [Operating readings](../c46/operating.csv)
- [Thermal readings](../c47/thermal.csv)
- [Ballast bank](../c47/bank.csv)

Run `python3 c47/bench.py --unit /path/to/one-serial` from the archive root. Check [C49 recovery](../c49/README.md) and [loss of power](../c48/LOSS.md) separately. These checks cannot release the hardware.
""".encode()
    files["c49/README.md"] += b"\n[Matched relay probes and seven bench templates](../c38/pickup.md)\n"
    files["c49/COLD.md"] = files["c49/COLD.md"].replace(b"](startup.csv)", b"](../c48/startup.csv)")
    for key, data in files.items():
        if key.endswith(".md"):
            for link in re.findall(r"\]\((?!http|#)([^)]+)\)", data.decode()):
                target = (Path("/") / key).parent / link.split("#")[0]
                assert str(target.resolve()).lstrip("/") in files, (key, link)
        if key.endswith((".md", ".html", ".csv", ".kicad_sch", ".kicad_pcb", ".json", ".txt")):
            assert all(
                token not in data for token in (b"64.9k 0.1%", b"RT0805BRD0764K9L", b"792.11", b"2.413 A")
            ), key
    tests = (
        "c47/bench.py",
        "c45/screen.py",
        "c46/scan.py",
        "c32/dropout.py",
        "c48/loss_test.py",
        "c48/adapter.py",
        "c48h/qualify.py",
        "c49/recharge.py",
        "c49/cold.py",
    )
    checked_zip(archive, files, tests, "c45")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path)
    p.add_argument("--archive", type=Path)
    p.add_argument("--save", action="store_true")
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    args = p.parse_args()
    if not __debug__ or bool(args.review) != bool(args.archive):
        p.error("Enable assertions and use --review with --archive")
    result = evaluate(args.save, args.spice, args.mesh)
    if args.review:
        package(args.review.resolve(), args.archive.resolve(), result)
    print(result["status"], result["combined_order"])
