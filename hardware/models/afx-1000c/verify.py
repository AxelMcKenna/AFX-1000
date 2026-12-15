"""Check the actual KiCad export and replay monitor thresholds, including negative tests."""

import json
import subprocess
import tempfile
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

import grades
from design import HERE, MONITOR, NAME, OUT, design, monitor_ref

from hardware.electronics.rail_monitor.analyze import screen


def ohms(value):
    token = value.split()[0]
    scale = {"k": 1e3, "M": 1e6}.get(token[-1], 1)
    return float(token if scale == 1 else token[:-1]) * scale


def exported(xml, parts):
    root = ET.parse(xml)
    components = {c.get("ref"): c for c in root.findall("./components/comp")}
    nets = {
        (node.get("ref"), node.get("pin")): net.get("name").lstrip("/")
        for net in root.findall("./nets/net")
        for node in net.findall("node")
    }
    for part in design() if parts is None else parts:
        r = part["ref"]
        assert components[r].findtext("value") == part["part"], r
        for pin in part["pins"]:
            name = nets.get((r, pin["number"]))
            if pin["net"] is None:
                assert not name or name.startswith("unconnected-"), (r, name)
            else:
                assert name == pin["net"], (r, pin, name)
    return components, nets


def verify(xml, parts=None):
    components, nets = exported(xml, parts)
    # Independently check the new regulator packages and raw divider ratios.
    assert not ({"R2", "R48"} & components.keys())
    for ref, expected in {
        "U5": ["P19_DRIVE", "P19_FB", "PREF_FILTER", "AGND", "PREF_FILTER", "P12_FB", "P12_DRIVE", "RAW_P22"],
        "U24": [None, "P03_ANA_FB", "P03_REF_FILTER", "AGND", None, "P03_ANA_DRIVE", "VIN_PROTECTED", None],
        "R1": ["RAW_P22", "RAW_P_FB"],
        "R3": ["RAW_P_FB", "AGND"],
        "R46": ["LO_REF_1V", "LO_N_FB"],
        "R47": ["LO_N_FB", "RAW_N17"],
    }.items():
        for index, net in enumerate(expected, 1):
            actual = nets.get((ref, str(index))) or ""
            if not net:
                assert not actual or actual.startswith("unconnected-")
            else:
                assert actual == net, (ref, index, actual)
    for top, bottom, ratio in [("R1", "R3", 21), ("R47", "R46", 14)]:
        assert ohms(components[top].findtext("value")) == ratio * ohms(components[bottom].findtext("value"))
    return check_monitor(components, nets)


def check_monitor(components, nets):
    mp = json.loads((MONITOR / "monitor-map.json").read_text())
    vals, pins = {}, {}
    for c in json.loads((MONITOR / "components.json").read_text()):
        r = c["ref"]
        vals[r] = components[monitor_ref(r)]
        pins[r] = {
            p["number"]: nets[(monitor_ref(r), p["number"])].removeprefix("MON_")
            for p in c["pins"]
            if p["net"]
        }
    # Retain E13 coarse supervisor, output leakage and load checks.
    screen(vals, pins, mp, ohms)
    results = grades.screen(vals, pins, mp, ohms)
    assert results["threshold_corners"] == 73728
    # The coarse supervisor pair keeps the original total allowance.
    for ref in ("R110", "R111"):
        assert vals[ref].findtext("value").endswith(" 0.05% 5ppm")
    for ref in ("R1", "R110"):
        field = vals[ref].find("value")
        saved = field.text
        field.text = "1M"
        try:
            screen(vals, pins, mp, ohms)
        except AssertionError:
            pass
        else:
            raise AssertionError("Missed bad threshold resistor " + ref)
        field.text = saved
    return {k: results[k] for k in ("threshold_corners", "thresholds", "minimum_rail_referred_hysteresis_v")}


def main():
    if not __debug__:
        raise RuntimeError("Assertions required")
    from check_lot import check
    from costs import caps, model
    from model import assembly, control_contract

    lot = check()
    assembly()
    control_contract()
    quotes = {k: str(v) for k, v in caps.items()}
    assert model(quotes)["fully_quoted_below_900"]
    assert not model(dict(quotes, supply="190"))["fully_quoted_below_900"]
    assert not model(dict(quotes, supply=""))["fully_quoted_below_900"]
    with tempfile.TemporaryDirectory() as temp:
        out = Path(temp)
        sch = OUT / (NAME + ".kicad_sch")
        subprocess.run(
            ["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", out / "net.xml", sch],
            check=True,
        )
        result = verify(out / "net.xml")
        print("Monitor corners", result["threshold_corners"])
        subprocess.run(
            ["kicad-cli", "sch", "erc", "--exit-code-violations", "-o", out / "erc.txt", sch], check=True
        )
        for f in [
            HERE / "panels" / x
            for x in ("array-06.kicad_pcb", "array-16.kicad_pcb", "lot-06.kicad_pcb", "lot-16.kicad_pcb")
        ]:
            subprocess.run(
                ["kicad-cli", "pcb", "drc", "--exit-code-violations", "-o", out / "drc.txt", f], check=True
            )
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "drc",
                "--schematic-parity",
                "--format",
                "json",
                "-o",
                out / "drc.json",
                OUT / (NAME + ".kicad_pcb"),
            ],
            check=True,
        )
        d = json.loads((out / "drc.json").read_text())
        assert not d["schematic_parity"]
        assert not d["unconnected_items"], "Unrouted copper"
        (HERE / "opens.json").write_text(
            json.dumps(
                [
                    [(i["description"], i["pos"]["x"], i["pos"]["y"]) for i in x["items"]]
                    for x in d["unconnected_items"]
                ],
                indent=1,
            )
            + "\n"
        )
        assert not [i for i in d["violations"] if i["severity"] == "error"]
        assert all(i["type"] == "lib_footprint_mismatch" for i in d["violations"]), "New DRC warning"
        from collections import Counter

        result.update(
            kicad=subprocess.check_output(["kicad-cli", "version"], text=True).strip(),
            unconnected=len(d["unconnected_items"]),
            warnings=Counter(i["type"] for i in d["violations"]),
            board_sha256=sha256((OUT / (NAME + ".kicad_pcb")).read_bytes()).hexdigest(),
            schematic_sha256=sha256(sch.read_bytes()).hexdigest(),
            schematic_parity_count=len(d["schematic_parity"]),
            drc_errors=sum(i["severity"] == "error" for i in d["violations"]),
            fabrication_released=False,
            c03=lot,
        )
        (HERE / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
        print(
            "Engineering snapshot. Fabrication blocked.", result["unconnected"], "opens", result["warnings"]
        )


if __name__ == "__main__":
    main()
