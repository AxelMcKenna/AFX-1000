"""Check native C06 power files, C05 signal baseline and one-unit BOM."""

import json
import subprocess
import tempfile
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from c04_analysis import check_sources
from c05_signal import NEW
from c06_analysis import raw_pair
from c06_costs import report
from c06_power import NAME, ROOT, circuit
from model import PORTS
from procurement import read, signal_parts
from verify import check_monitor, exported

from hardware.electronics.common.netlists import netlist


def switch_stage(pins):
    expected = {
        "U1": "AGND RAW_P_SW BOOST_IN AGND ADP_REG ADP_REG RAW_P_FB COMP_P ADP_EN ADP_SS ADP_EN COMP_N RAW_N_FB ADP_REF AGND ADP_REG VIN_PROTECTED VIN_PROTECTED VIN_PROTECTED RAW_N_SW AGND",
        "L1": "BOOST_IN RAW_P_SW",
        "L2": "RAW_N_SW AGND",
        "D1": "RAW_P22 RAW_P_SW",
        "D2": "RAW_N_SW RAW_N22",
        "R1": "RAW_P22 RAW_P_FB",
        "R3": "RAW_P_FB AGND",
        "R4": "ADP_REF RAW_N_FB",
        "R5": "RAW_N_FB RAW_N22",
        "R8": "RAW_P22 RAW_P17",
        "R9": "RAW_N22 RAW_N17",
        "R6": "COMP_P ZERO_P",
        "C13": "ZERO_P AGND",
        "R7": "COMP_N ZERO_N",
        "C15": "ZERO_N AGND",
        "C11": "ADP_REF AGND",
        "C12": "ADP_REG AGND",
        "R44": "5V_DIG_SRC ADP_EN",
        "R45": "ADP_EN AGND",
        "R49": "ADP_SS AGND",
    }
    for ref, values in expected.items():
        assert pins[ref] == {str(i): n for i, n in enumerate(values.split(), 1)}, ref
    assert pins["U8"]["4"] == "RAW_P17" and pins["U11"]["1"] == "RAW_N17"


def electrical(xml):
    parts, pins = netlist(xml)
    switch_stage(pins)
    design = circuit()
    assert len(parts) == len(design) == 403
    assert {c["ref"]: c["part"] for c in design if c["ref"] != "J103"} == {
        r["Reference"]: r["Part_or_value"] for r in read("c06/bom.csv")
    }
    monitor = check_monitor(*exported(xml, design))
    result = check_sources(parts, pins, raw_check=raw_pair)
    for ref, val in (("R9", "68R"), ("R1", "200k"), ("R49", "47k"), ("R7", "180k")):
        changed = deepcopy(parts)
        changed[ref].find("value").text = val
        try:
            check_sources(changed, pins, raw_check=raw_pair)
        except AssertionError:
            continue
        raise AssertionError("Missed " + ref)
    wrong = deepcopy(pins)
    wrong["D2"]["1"], wrong["D2"]["2"] = wrong["D2"]["2"], wrong["D2"]["1"]
    try:
        switch_stage(wrong)
    except AssertionError:
        pass
    else:
        raise AssertionError("Inverter diode reversed")
    signal = json.loads((NEW.parent / "verification.json").read_text())
    for name, digest in signal["files"].items():
        assert sha256((NEW / name).read_bytes()).hexdigest() == digest
    assert signal["signal_pin_assignments"] == 1680 and signal["loom"]["led_channels"] == 96
    sig = signal_parts()
    for ref, i, other, j, src, dst, *_ in PORTS:
        assert pins[ref][str(i)] == src and any(p[:2] == [str(j), dst] for p in sig[other]["pins"])
    result.update(
        monitor_corners=monitor["threshold_corners"],
        ports=len(PORTS),
        power_fitted=len(parts) - 1,
        signal_files_checked=len(signal["files"]),
        audio_qualified=False,
        fabrication_released=False,
    )
    return result


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    pcb = ROOT / (NAME + ".kicad_pcb")
    sch = ROOT / (NAME + ".kicad_sch")

    def run(*args):
        subprocess.run(["kicad-cli", *args], check=True)

    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        run("sch", "erc", "--exit-code-violations", "-o", t / "erc", sch)
        run("sch", "export", "netlist", "--format", "kicadxml", "-o", t / "net", sch)
        result = electrical(t / "net")
        run("pcb", "drc", "--schematic-parity", "--format", "json", "-o", t / "drc", pcb)
        drc = json.loads((t / "drc").read_text())
        assert not drc["unconnected_items"] and not drc["schematic_parity"]
        warnings = Counter(x["type"] for x in drc["violations"])
        assert all(
            v["severity"] == "warning" and v["type"] == "lib_footprint_mismatch" for v in drc["violations"]
        ), warnings
        result.update(
            kicad=subprocess.check_output(["kicad-cli", "version"], text=True).strip(),
            erc=0,
            opens=0,
            schematic_parity=0,
            drc_errors=0,
            warnings=warnings,
            board_sha256=sha256(pcb.read_bytes()).hexdigest(),
            schematic_sha256=sha256(sch.read_bytes()).hexdigest(),
        )
    (ROOT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(report())


if __name__ == "__main__":
    main()
