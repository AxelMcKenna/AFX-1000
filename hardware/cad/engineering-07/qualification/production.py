"""Generate inspection data only. All CAM files and rule experiments are temporary."""

import json
import shutil
import subprocess
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[1]
ROOT = CAD.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "hardware/fabrication/staging/two-board-via-assembly-review-01")]
from measure_lands import screen  # noqa: E402
from measure_openings import inspect  # noqa: E402
from verify_drill_export import verify  # noqa: E402

BOARDS = {
    "signal": HERE.parent / "signal/signal_main.kicad_pcb",
    "power": CAD / "p06_contact_trial/power/power_protection.kicad_pcb",
}


def run(role, source, work, *, expected_sha256=None):
    digest = sha256(source.read_bytes()).hexdigest()
    expected = expected_sha256 or json.loads((HERE.parent / "assembly.json").read_text())["boards"][role]
    if digest != expected:
        raise ValueError(f"Unexpected {role} board digest {digest}")
    shutil.copytree(source.parent, work)
    board = work / source.name

    def cli(*args):
        subprocess.run(["kicad-cli", *args], cwd=work, check=True)

    def report(name, *args):
        path = work / (name + ".json")
        cli(
            *args,
            "--severity-all",
            "--format",
            "json",
            "-o",
            path,
            board if args[0] == "pcb" else board.with_suffix(".kicad_sch"),
        )
        result = json.loads(path.read_text())
        assert not result["ignored_checks"]
        if args[0] == "sch":
            return [item for sheet in result["sheets"] for item in sheet["violations"]]
        assert not result["unconnected_items"] and not result["schematic_parity"]
        return result["violations"]

    drc = ("pcb", "drc", "--schematic-parity", "--all-track-errors")
    assert not report("native", *drc)
    assert not report("refilled", *drc, "--refill-zones")
    warnings = report("electrical", "sch", "erc")
    assert all(v["severity"] == "warning" for v in warnings)
    holes = verify(board)
    lands = screen(board)
    path = work / "land-check.json"
    path.write_text(json.dumps(lands))
    cli("pcb", "export", "gerbers", "--layers", "F.Mask,B.Mask,F.Paste,B.Paste", "-o", str(work) + "/", board)
    plots = inspect(board, work, path)
    # Repeat without pad-to-pad exceptions, leaving all non-clearance rules intact.
    rules = board.with_suffix(".kicad_dru")
    rules.write_text(rules.read_text().replace("(min 0.15mm)", "(min 0.20mm)"))
    strict = report("uniform", *drc)
    assert digest == sha256(board.read_bytes()).hexdigest()
    return dict(
        drills=holes,
        through_vias=lands["through_vias"],
        contacts=lands["contacts"],
        plotted=plots["plotted_layer_check"],
        native_and_refill_drc="clear",
        erc=warnings,
        uniform_020_counts=dict(Counter(v["type"] for v in strict)),
        uniform_020=[
            dict(description=v["description"], items=[(i["description"], i["pos"]) for i in v["items"]])
            for v in strict
        ],
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    with TemporaryDirectory() as tmp:
        data = {name: run(name, path, Path(tmp) / name) for name, path in BOARDS.items()}
    (HERE / "production.json").write_text(json.dumps(data, indent=2) + "\n")
