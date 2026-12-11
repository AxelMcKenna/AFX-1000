"""Verify the Analog Devices LT3090 DD pinout in exported KiCad XML netlists."""

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path


def read_netlist(path):
    root = ET.parse(path)
    parts = {c.get("ref"): c for c in root.findall("./components/comp")}
    libraries = {(s.get("lib"), s.get("part")): s for s in root.findall("./libparts/libpart")}
    nodes = {}
    for net in root.findall("./nets/net"):
        for node in net.findall("node"):
            key = (node.get("ref"), node.get("pin"))
            if key in nodes:
                raise ValueError(f"Duplicate pad {key}")
            nodes[key] = net.get("name")
    return parts, libraries, nodes


def check(candidate, original, assembled):
    parts, libraries, nets = read_netlist(candidate)
    old_parts, _, old_nets = read_netlist(original)
    definitions = lambda p: {k: (v.findtext("value"), v.findtext("footprint")) for k, v in p.items()}
    if definitions(parts) != definitions(old_parts) or nets.keys() != old_nets.keys():
        raise ValueError("Component, footprint or numbered pad inventory changed")
    functions = "IN IN ILIM IMONP IMONN SHDN SET GND OUT OUT EP/IN".split()
    affected = set()
    result = {}
    for designator, rail, supply in [("U10", "N19", "RAW_N22"), ("U11", "N12", "RAW_N17")]:
        ref = "P_" + designator if assembled else designator
        part = parts[ref]
        if part.findtext("value") != "LT3090IDD#PBF":
            raise ValueError(f"Wrong ordering code for {ref}")
        lib = part.find("libsource")
        symbol = libraries[lib.get("lib"), lib.get("part")]
        pins = {p.get("num"): p.get("name") for p in symbol.findall("./pins/pin")}
        local = "/P_power_supply/" if assembled else "/"
        raw = local + supply
        ground = "PWR_AGND" if assembled else "/AGND"
        enable = "PWR_5V_DIG_SRC" if assembled else "/5V_DIG_SRC"
        output = "PWR_" + rail + "_SOURCE" if assembled else "/" + rail + "_SRC"
        expected = [raw, raw, raw, raw, ground, enable, local + rail + "_SET", ground, output, output, raw]
        if len(pins) != 11:
            raise ValueError(f"Wrong pad count on {ref}")
        result[ref] = {}
        for number, (function, net) in enumerate(zip(functions, expected), 1):
            pin = str(number)
            if pins[pin] != function or nets[ref, pin] != net:
                raise ValueError(f"{ref}.{pin} expected {function} on {net}")
            result[ref][pin] = {"function": function, "net": net}
            if number != 11:
                affected.add((ref, pin))
    changed = {pin for pin in nets if nets[pin] != old_nets[pin]}
    if changed != affected:
        raise ValueError(f"Unexpected connectivity delta: {sorted(changed ^ affected)}")
    return {"components": len(parts), "numbered_pads": len(nets), "changed_pad_nets": len(changed),
            "unchanged_pad_nets": len(nets) - len(changed), "regulators": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--assembled", action="store_true")
    args = parser.parse_args()
    print(json.dumps(check(args.after, args.before, args.assembled), indent=2))
