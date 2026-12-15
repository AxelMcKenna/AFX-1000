"""Generate a separately identified C48B home assembly option. Keep the copper masters intact."""

import argparse
import itertools
import json
import subprocess
import tempfile
from decimal import Decimal as D
from pathlib import Path

from c37_shop import table
from c48_cost import breakdown
from c48_design import BASE, ROOT
from c48h.qualify import HEADER, PART, TESTS
from verify_c07 import check
from verify_c10 import rows

HOME = BASE / "c48h"
ORIGINAL = "LTC6994IS6-1#WTRMPBF"
SOURCE = (
    "https://nz.element14.com/analog-devices/ltc6994cs6-1-trmpbf/delay-block-1-timer-tsot-23-6/dp/4023688"
)
FOOTPRINT = "Package_TO_SOT_SMD:TSOT-23-6"


def timing(parts):
    u = parts["U5"]
    assert u["part"] == PART and u["footprint"] == FOOTPRINT
    assert {int(p["number"]): p["net"] for p in u["pins"]} == dict(
        enumerate("BOOST_EN GND TSET DIV STAR5 ARMED".split(), 1)
    )
    for ref, value, nets in [
        ("R10", "130k 1%", "TSET GND"),
        ("R19", "100k 1%", "STAR5 DIV"),
        ("R20", "68.1k 1%", "DIV GND"),
    ]:
        assert parts[ref]["part"] == value and [p["net"] for p in parts[ref]["pins"]] == nets.split()
    ratios = [
        b / (a + b) * (1 + leak * a / v)
        for a, b, leak, v in itertools.product(
            (98500, 101500), (68100 * 0.985, 68100 * 1.015), (-60e-9, 60e-9), (4.5, 5.5)
        )
    ]
    assert min(ratios) > 6.5 / 16 - 0.015 and max(ratios) < 6.5 / 16 + 0.015
    nominal = 262144 * 130 / 50 / 1000
    times = [nominal * d * r * m for d, r, m in itertools.product((0.97, 1.03), (0.985, 1.015), (0.99, 1.01))]
    assert min(times) - 588.25 > 56 and max(times) + 1 < 721
    return dict(
        mpn=PART,
        guaranteed_C=[0, 70],
        div_ratio=[round(f(ratios), 6) for f in (min, max)],
        div_code=6,
        nominal_ms=nominal,
        arming_ms=[round(f(times), 4) for f in (min, max)],
        inherited_start_limit_ms=588.25,
        model_margin_ms=round(min(times) - 588.25, 4),
        held_fault_plus_logic_ms=round(max(times) + 1, 4),
    )


def generate(save):
    original = breakdown(rows(ROOT / "orders.csv"))
    order = rows(ROOT / "orders.csv")
    (line,) = [r for r in order if r["placements"] == "W.U5"]
    assert line["order"] == ORIGINAL and line["paid_qty"] == "1" and line["nzd_incl_gst"] == "66.27"
    price = str((D("10.920") * D("1.15")).quantize(D(".01")))
    line.update(order=PART, unit=price, nzd_incl_gst=price, currency="NZD", source=SOURCE)
    (freight,) = [r for r in order if r["order"].startswith("element14 NZ parcel")]
    freight["order"] = "element14 NZ parcel for W.U5, W.J1 and insert parts"
    current = breakdown(order)
    assert original - current == {"Power": D("53.71")} and current.total() == D("820.14")
    assert current["Delivery"] == D("209.38")
    table(HOME / "orders.csv", order, save)
    for file, field in [("power-bom.csv", "refs"), ("power-positions.csv", "ref")]:
        records = rows(BASE / "c46" / file)
        (row,) = [r for r in records if r[field] == "U5"]
        assert row["mpn"] == ORIGINAL
        row["mpn"] = PART
        if field == "refs":
            assert (
                row["supplier_code"] == "C7451343"
                and row["footprint"] == FOOTPRINT
                and row["qty_per_board"] == "1"
            )
            row.update(supplier_code="4023688", source=SOURCE)
        table(HOME / file, records, save)
    table(
        HOME / "qualification.csv",
        [dict.fromkeys(HEADER, "") | dict(mpn=PART, condition=t) for t in TESTS],
        save,
    )
    data = json.loads((BASE / "c46/power/components.json").read_text().replace(ORIGINAL, PART))
    report = timing({p["ref"]: p for p in data})
    text = json.dumps(report, indent=2) + "\n"
    if save:
        (HOME / "timing.json").write_text(text)
    assert (HOME / "timing.json").read_text() == text
    return report


def apply_home(files):
    report = generate(False)
    for name in ["orders.csv", "power-bom.csv", "power-positions.csv"]:
        dest = "c48/" if name == "orders.csv" else "c46/"
        files[dest + name] = (HOME / name).read_bytes()
    files["c47/orders.csv"] = files["c48/orders.csv"]
    # Text fields only. No nets, drawn geometry, placements or routing are changed.
    for name in [
        "c45/service.csv",
        "c48/assembly.html",
        "review/power-orientation.csv",
        *(
            "c46/power/" + s
            for s in [
                "RMX_C45BW.kicad_sym",
                "bom.csv",
                "components.json",
                "power.kicad_pcb",
                "power.kicad_sch",
            ]
        ),
    ]:
        assert ORIGINAL.encode() in files[name], name
        files[name] = files[name].replace(ORIGINAL.encode(), PART.encode())
    for name in ["qualification.csv", "timing.json", "qualify.py", "README.md"]:
        files["c48h/" + name] = (HOME / name).read_bytes()
    files["c48h/README.md"] = (
        files["c48h/README.md"]
        .replace(
            b"](nz/README.md)",
            b"](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c48h/nz/README.md)",
        )
        .replace(b"](orders.csv)", b"](../c48/orders.csv)")
        .replace(b"](power-", b"](../c46/power-")
    )
    with tempfile.TemporaryDirectory() as td:
        temp = Path(td)
        project = temp / "power"
        project.mkdir()
        for name, payload in files.items():
            if name.startswith("c46/power/"):
                path = project / Path(name).relative_to("c46/power")
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(payload)
        expected = json.loads((BASE / "c46/power/components.json").read_text().replace(ORIGINAL, PART))
        check(project, "power", expected, temp)
        pdf = temp / "home.pdf"
        subprocess.run(
            ["kicad-cli", "sch", "export", "pdf", "-o", pdf, project / "power.kicad_sch"], check=True
        )
        files["review/power-schematic.pdf"] = pdf.read_bytes()
        assert PART.encode() in subprocess.check_output(["pdftotext", pdf, "-"])
    checks = json.loads(files["c48/checks.json"])
    assert checks["estimated_NZD"] == "873.85"
    checks.update(estimated_NZD="820.14", home_timer=report)
    files["c48/checks.json"] = files["review/checks.json"] = (json.dumps(checks, indent=2) + "\n").encode()
    # Keep a single purchase option in the extracted build. Cost comparison belongs to the original.
    del files["c48/cost-change.csv"]
    doc = files["c48/README.md"].decode()
    doc = (
        doc[: doc.index("The [estimate]")]
        + """## Home assembly option

**NZ$820.14 estimated including GST and delivery allowances.** Use [the home timer guide](../c48h/README.md) with this package only. The grade at W.U5 is specified from 0 to 70 °C. Confirm actual temperatures before acceptance.

"""
        + doc[doc.index("## First prototype") :]
    )
    command = " --archive /tmp/AFX-1000C-C48B-REVIEW.zip"
    assert command in doc
    files["c48/README.md"] = doc.replace(
        command, "\npython3 home_c48.py --review /tmp/afx-c48 --archive /tmp/AFX-1000C-C48B-HOME.zip"
    ).encode()
    note = f"Home assembly only. W.U5 must be {PART}, 0 to 70 C specified. Verify the full reel label. No -2 or DFN. See c48h/README.md."
    files["START-HERE.txt"] = (note + "\n").encode() + files["START-HERE.txt"]
    files["c48/service.md"] = files["c48/service.md"].replace(
        b"## Three separate jobs", note.encode() + b"\n\n## Three separate jobs"
    )
    for n in ["c48_cost.py", "verify_c48.py", "c48_package.py"]:
        files.pop(n)
    assert all(ORIGINAL.encode() not in data and b"C7451343" not in data for data in files.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--review", type=Path)
    parser.add_argument("--archive", type=Path)
    options = parser.parse_args()
    if not __debug__ or bool(options.review) != bool(options.archive):
        parser.error("Enable assertions and specify both review and archive or neither")
    print(generate(options.save))
    if options.archive:
        from c48_package import assemble

        assemble(options.review, options.archive, home=True)
