"""Reconcile native schematic and PCB fields without treating design values as order codes."""

import csv
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import pcbnew as pcb

HERE = Path(__file__).resolve().parent


def write(name, rows):
    with (HERE / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def reconcile(role, path, work):
    xml = work / (path.stem + ".xml")
    subprocess.run(
        [
            "kicad-cli",
            "sch",
            "export",
            "netlist",
            "--format",
            "kicadxml",
            "-o",
            xml,
            path.with_suffix(".kicad_sch"),
        ],
        check=True,
    )
    parts = {c.get("ref"): c for c in ET.parse(xml).findall("./components/comp")}
    b = pcb.LoadBoard(str(path))
    rows = []
    pins = []
    for f in sorted(b.GetFootprints(), key=lambda fp: fp.GetReference()):
        ref = f.GetReference()
        c = parts.pop(ref, None)
        props = {} if c is None else {p.get("name"): p.get("value", "") for p in c.findall("property")}
        field = f.GetField("MPN")
        board = field.GetText().strip() if field else ""
        sch = props.get("MPN", "").strip()
        value = f.GetValue()
        pkg = str(f.GetFPID().GetLibNickname()) + ":" + str(f.GetFPID().GetLibItemName())
        if c is None:
            state = "mechanical" if "MountingHole" in pkg else "pcb-only"
        elif ref == "A_U201":
            state = "ESS hold"
        elif (
            f.GetAttributes() & (pcb.FP_DNP | pcb.FP_EXCLUDE_FROM_BOM)
            or {"dnp", "exclude_from_bom"} & props.keys()
        ):
            state = "excluded"
        elif (
            c.findtext("footprint") != pkg or c.findtext("value") != value or (sch and board and sch != board)
        ):
            state = "mismatch"
        else:
            state = "review"
        rows.append(
            dict(
                board=role,
                ref=ref,
                status=state,
                value=value,
                footprint=pkg,
                sch_mpn=sch,
                pcb_mpn=board,
                sch_value=c.findtext("value") if c is not None and c.findtext("value") != value else "",
                sch_footprint=c.findtext("footprint")
                if c is not None and c.findtext("footprint") != pkg
                else "",
            )
        )
        if re.fullmatch(r"[A-Z]_J\d+", ref):
            for pad in sorted(f.Pads(), key=lambda p: p.GetNumber().zfill(6)):
                if not pad.GetNumber():
                    continue
                p = pad.GetPosition()
                pins.append(
                    dict(
                        board=role,
                        ref=ref,
                        pin=pad.GetNumber(),
                        net=pad.GetNetname(),
                        side="B" if f.IsFlipped() else "F",
                        x_mm=p.x / 1e6,
                        y_mm=p.y / 1e6,
                        footprint=pkg,
                    )
                )
    if parts:
        raise ValueError(f"Schematic-only refs: {sorted(parts)}")
    return rows, pins


def main(t4):
    rows = []
    pins = []
    checks = {
        "S07": json.loads((HERE.parent / "assembly.json").read_text())["boards"]["signal"],
        "T4": json.loads((HERE.parent / "cooling/t4/inspection.json").read_text())["board_sha256"],
    }
    with TemporaryDirectory() as tmp:
        for role, path in [
            ("S07", HERE.parent / "signal/signal_main.kicad_pcb"),
            ("T4", t4 / "power_protection.kicad_pcb"),
        ]:
            if checks[role] != sha256(path.read_bytes()).hexdigest():
                raise ValueError(role)
            r, p = reconcile(role, path, Path(tmp))
            rows += r
            pins += p
    write("parts.csv", rows)
    write("pins.csv", pins)
    print(Counter(r["status"] for r in rows))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
