"""Review the routed C36 supply with the exact C34 insert, C21 panel and C33 firmware."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import c29_probes
import c31_probes
import c36_build
import c36_dc
import c36_design
import c36_fault
import verify_c35
from c36_design import BASE, ROOT
from verify_c10 import rows
from verify_c22 import inspect_plots, quote_checks
from verify_c33 import artwork


def check_fit_record():
    """Preserve all four paths and replace only the loaded isolation pair."""
    card = (ROOT / "reservoirs.svg").read_text()
    for lot in c36_build.reservoirs():
        assert lot["model"] in card
        assert f"{lot['value'].removesuffix('uF')} µF" in card
    cable = [r for r in rows(BASE / "c33/wires.csv") if r["from"] == "P.J4"]
    assert [r["signal"] for r in cable] == ["VIN5", "GND", "+5V", "GND"]
    assert all(r["pin"] == r["target_pin"] == str(i) and r["to"] == "W.J4" for i, r in enumerate(cable, 1))
    wanted = []
    for row in rows(BASE / "c33/harness.csv"):
        if row["plug"] != "P.J4":
            continue
        a, b = "P.J4." + row["contact"], row["other"]
        if row["test"] == "path":
            wanted.append(["Path", a, b + " tail", "≤" + row["limit"] + " mΩ"])
        elif (a, b) == ("P.J4.3", "P.J4.4"):
            wanted.append(["Capacitance", a + " (+)", b + " (−)", "376–564 µF"])
        else:
            wanted.append(["Isolation", a, b, "≥" + row["limit"] + " MΩ"])
    table = (ROOT / "fit-record.html").read_text().split("</table>")[0]
    entries = [re.findall(r"<td>(.*?)</td>", line) for line in table.splitlines() if "<td>" in line]
    assert len(entries) == 10 and entries == [r + ["", ""] for r in wanted]


def drawings(save=False):
    check_fit_record()
    for name, s in {
        "monitor.svg": c31_probes.draw(ROOT, "C36", monitor=True),
        "probes.svg": c29_probes.guide(False, ROOT).replace("C29", "C36"),
        "protection.svg": c29_probes.guide(True, ROOT).replace("C29", "C36"),
        "wiring.html": (BASE / "c33/wiring.html")
        .read_text()
        .replace("C33", "C36")
        .replace("470 µF 10 V capacitor", "470 µF 16 V capacitor after loose tests")
        .replace("Use pad numbers,", "Keep capacitor leads out of crimps. Use pad numbers,"),
        "harness.html": (BASE / "c33/harness.html")
        .read_text()
        .replace("C33", "C36")
        .replace(
            "Keep cables separate and disconnected from every PCB.",
            "Test before fitting the P.J4 capacitor. Keep all cables separate and off boards.",
        ),
    }.items():
        if save:
            (ROOT / name).write_text(s)
        assert (ROOT / name).read_text() == s


def export(out, old, spice=False, mesh=False):
    previous = BASE / "c35/checks.json"
    assert previous.read_bytes() == (old / "checks.json").read_bytes()
    parent = json.loads(previous.read_text())
    drawings()
    subprocess.run(["python3", ROOT / "screen.py", "--test"], check=True)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        carrier = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c36_inspect.py", tmp]))
        inspect_plots(ROOT, c36_design.contract(), carrier, tmp, out)
        prior = rows(old / "power-orientation.csv")
        assert len(prior) == 107
        for row in prior:
            if row["ref"] in c36_design.VALUES:
                row["value"] = c36_design.VALUES[row["ref"]][0]
        assert prior == rows(out / "power-orientation.csv")
        carrier["same_artwork"] = artwork(old, out)
        for f in old.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.is_file() and f.name.startswith(("panel-", "insert-")):
                shutil.copy(f, out)
        result = dict(
            status=parent["status"],
            assembly=parent["assembly"] | {"power": "C36"},
            baseline="c35/checks.json",
            baseline_sha256=hashlib.sha256(previous.read_bytes()).hexdigest(),
            power=carrier,
            wire_count=parent["wire_count"],
            supply=c36_dc.check(),
            fault=c36_fault.check(spice),
            order=c36_build.generate(),
            quote_tests_passed=quote_checks(tmp, ROOT),
        )
        (out / "checks.json").write_text(json.dumps(result, indent=2) + "\n")
        return result


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use a new review directory and enable assertions")
    with tempfile.TemporaryDirectory() as d:
        old = Path(d)
        verify_c35.verify(old, spice, mesh)
        return export(out, old, spice, mesh)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    a = p.parse_args()
    a.review.mkdir(exist_ok=True)
    print(verify(a.review, a.spice, a.mesh)["status"])
