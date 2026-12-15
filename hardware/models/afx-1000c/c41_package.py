"""Pack a single C41/C40/C21 set and check the extracted diagnostics."""

import os
import re

from c40_package import GITHUB, checked_zip, drawings, tracked
from c41_design import BASE

START = b"""AFX-1000C C41 engineering review. HOLD orders, fabrication, flashing and powered use.

Read c41/README.md and open c41/assembly.html in a browser.
A - c41/audio, c41/insert-bom.csv and c41/insert-positions.csv
W - c40/power, c40/power-bom.csv, c40/power-positions.csv and c40/service.csv
P - c21/controller and review/factory-163
Use c41/non-smt.csv for W and A manual operations. c41/orders.csv covers one DIY unit.
c37 diagrams cover the unchanged connectors only. c38 contains shared relay test templates.
The c40 screen and monitor limits apply to the unchanged power board.
The three plot sets are for inspection only. Do not upload to a factory.

Run sha256sum -c SHA256SUMS from this folder before editing any sheet.
Offline diagnostic self-tests use Python 3
  python3 c41/capture.py --test
  python3 c41/bench.py --test
  python3 c40/screen.py --test
Full verification needs the repository. No firmware binaries or enclosure parts are included.
"""


def package(out, archive, rev="c41"):
    assert rev in ("c41", "c42", "c43")

    def current(s):
        return s.replace("c41", rev).replace("C41", rev.upper())

    files = tracked(
        [
            current("c41/"),
            current("c41*.py"),
            current("verify_c41.py"),
            "c40/power/",
            "c40/power-*.csv",
            "c40/service.csv",
            "c40/screen.*",
            "c40/monitor.svg",
            "c40/shared-lots.csv" if rev == "c41" else rev + "/shared-lots.csv",
            "c21/controller/",
            "c33/wires.csv",
            "c37/harness.html",
            "c37/wiring.html",
            "c38/pickup.py",
            "c38/ranges.py",
            "c38/pickup.csv",
            "c38/ranges.csv",
        ]
    )
    assert files[rev + "/checks.json"] == (out / "checks.json").read_bytes()
    for f in out.rglob("*"):
        if f.is_file():
            files["review/" + f.relative_to(out).as_posix()] = f.read_bytes()
    for key in (
        rev + "/audio/insert.kicad_sch",
        rev + "/assembly.html",
        rev + "/non-smt.csv",
        rev + "/orders.csv",
    ):
        assert b"C37D S2" not in files[key] and b"C39 100 x" not in files[key]
    drawings(files, out, rev)
    for key in [k for k in files if k.startswith(rev + "/") and k.endswith("/README.md")]:
        doc = files[key].decode()
        for ref in re.findall(r"\]\((?!http|#)([^)]+)\)", doc):
            path = os.path.normpath(os.path.join(os.path.dirname(key), ref))
            name = path.split("#")[0]
            assert not name.startswith("../") and (BASE / name).is_file(), name
            if name not in files:
                doc = doc.replace("](" + ref + ")", "](" + GITHUB + path + ")")
        files[key] = doc.encode()
    files["START-HERE.txt"] = current(START.decode()).encode()
    tests = ["c40/screen.py", rev + "/bench.py"]
    if rev == "c43":
        files["START-HERE.txt"] = (
            files["START-HERE.txt"]
            .replace(b"  python3 c43/capture.py --test\n", b"")
            .replace(
                b"Read c43/",
                b"C43 passive input requires its matching polarity profile. No firmware image included.\nRead c43/",
            )
        )
    else:
        tests.append(rev + "/capture.py")
    checked_zip(archive, files, tests)
