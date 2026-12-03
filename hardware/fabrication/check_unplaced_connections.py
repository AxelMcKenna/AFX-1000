"""Report schematic terminals KiCad cannot check for routing on an absent footprint."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import pcbnew


def inspect(schematic, layout):
    board = pcbnew.LoadBoard(str(layout))
    if board is None:
        raise ValueError(f"Could not load {layout}")
    placed = {fp.GetReference() for fp in board.GetFootprints()}
    with tempfile.TemporaryDirectory() as directory:
        netlist = Path(directory) / "netlist.xml"
        subprocess.run(
            ["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
             "-o", str(netlist), str(schematic)],
            check=True,
            stdout=sys.stderr,
        )
        root = ET.parse(netlist)
    missing = {}
    for comp in root.findall("./components/comp"):
        ref = comp.attrib["ref"]
        properties = {p.get("name") for p in comp.findall("property")}
        if ref in placed or "exclude_from_board" in properties:
            continue
        missing[ref] = {
            "part": comp.findtext("value"),
            "footprint": comp.findtext("footprint"),
            "connected": {},
            "no_connect": [],
        }
    for net in root.findall("./nets/net"):
        for node in net.findall("node"):
            ref = node.attrib["ref"]
            if ref not in missing:
                continue
            pin = node.attrib["pin"]
            if "no_connect" in node.get("pintype", "").split("+"):
                missing[ref]["no_connect"].append(pin)
            else:
                missing[ref]["connected"][pin] = net.attrib["name"]
    return missing


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schematic", type=Path)
    parser.add_argument("layout", type=Path)
    args = parser.parse_args()
    result = inspect(args.schematic, args.layout)
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result))
