"""Assemble the C47B electrical review with exactly three layouts and one power pairing."""

from zipfile import ZipFile

from c40_package import checked_zip, drawings, tracked
from c46_drills import check
from c46_package import resolve_links

START = b"""AFX-1000C C47B evaluation. HOLD fabrication, ordering, firmware and powered use.
Read c47/README.md. Extract review/C47B-TRIAL.zip separately for the unpowered fit trial.
Use bundle.pdf with soft cord only. Keep all four J4 wires uncut.
Use plugs.pdf for the six connectors and leads.pdf for the four RCA pairs. Use c47/assembly.html and review/probes.pdf for A.
A - C47B stereo insert. All four 82 ohm parts are required. Use c47/insert-*.csv.
W - C45B S2 power. C47B pairing captions. Use c46/power-*.csv and c45/service.csv.
P - C21 controller. Review plots and assembly files are under review/factory-163.
Use c47/orders.csv and c47/non-smt.csv. Wiring uses c33/wires.csv. No firmware image.
Run sha256sum -c SHA256SUMS before copying blank sheets to a separate directory.
Use python3 c47/bench.py --test. Use c47/thermal.csv for C47B. The c46 scripts
are shared supporting code. Never use a C46 single-resistor test map on C47B.
Full regeneration requires the repository. No fabrication release is included.
"""


def assemble(out, archive):
    files = tracked(
        [
            "c47/",
            "c47*.py",
            "verify_c47.py",
            "verify_c47_fit.py",
            "c46/power/",
            "c46/power-*.csv",
            "c46/monitor.svg",
            "c46/operating.*",
            "c46/bench.py",
            "c46/thermal.py",
            "c46/scan.py",
            "c45/screen.*",
            "c45/service.csv",
            "c44/input.svg",
            "c44/bench.py",
            "c44/pickup.csv",
            "c44/pads.csv",
            "c44/firmware/",
            "c44/sources.csv",
            "c44/noise.csv",
            "c38/pickup.csv",
            "c38/pickup.py",
            "c38/ranges.csv",
            "c38/ranges.py",
            "c37/tones.py",
            "c12/bench.py",
            "c33/wires.csv",
            "c21/controller/",
        ]
    )
    check(out)
    assert (out / "checks.json").read_bytes() == files["c47/checks.json"]
    paired = files.pop("c47/power.kicad_sch")
    key = "c46/power/power.kicad_sch"
    assert files[key].replace(b"C46-M1", b"C47B") == paired and b"C47B INSERT ONLY" in paired
    files[key] = paired
    assert b"C47B + C45B" in files["c47/assembly.html"]
    assert b"C47B    DUAL" in files["c47/audio/insert.kicad_pcb"]
    with ZipFile(out / "C47B-TRIAL.zip") as trial:
        assert trial.testzip() is None
        assert len([n for n in trial.namelist() if n.endswith(".stl")]) == 32
        assert trial.read("assembly.html") == files["c47/assembly.html"]
        assert trial.read("wires.csv") == files["c33/wires.csv"]
        for name in (
            "exits.csv",
            "service.csv",
            "plugs.svg",
            "bundle.svg",
            "bundle.csv",
            "leads.svg",
            "leads.csv",
            "fit.json",
            "trial.svg",
            "wiring.html",
            "harness.html",
            "reach.csv",
            "print.csv",
            "left.svg",
            "right.svg",
            "mounts.csv",
            "display.md",
        ):
            assert trial.read(name) == files["c47/mechanical/" + name]
        assert trial.read("bundle.pdf").startswith(b"%PDF")
        assert trial.read("plugs.pdf").startswith(b"%PDF")
        assert trial.read("leads.pdf").startswith(b"%PDF")
    assert b"C46 with" not in files["c47/assembly.html"] and b"C47B with C45B S2" in files["c47/non-smt.csv"]
    resolve_links(files, "c47/mechanical/README.md")
    for item in out.rglob("*"):
        if item.is_file():
            files["review/" + item.relative_to(out).as_posix()] = item.read_bytes()
    drawings(files, out, "c47", "c46", cards_from="c47")
    resolve_links(files, "c47/README.md")
    files["START-HERE.txt"] = START
    checked_zip(archive, files, ("c47/bench.py", "c45/screen.py", "c46/scan.py"), "c45")
