"""Verify the routed C04 native project and regenerate its one-unit comparison."""

import json
import subprocess
import tempfile
from collections import Counter
from copy import deepcopy
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path

from c04_analysis import check_sources
from check_lot import check
from costs import RATE, caps, estimate
from design import HERE, NAME, design
from model import PORTS, SIGNAL_SHA
from procurement import groups_for_quote, pricing, read, signal_parts, write
from shared_reference import C04, REMOVED, circuit
from verify import verify

from hardware.electronics.common.netlists import netlist


def compare():
    before = read("power/bom.csv")
    bom = read("c04/bom.csv")
    expected = {p["ref"]: p["part"] for p in circuit() if p["ref"] != "J103"}
    assert {r["Reference"]: r["Part_or_value"] for r in bom} == expected
    assert len(bom) == len(expected) == 426
    prices = {r["device"]: D(r["usd_before_gst"]) for r in read("ic-prices.csv")}

    def scenario(items):
        chips = [r["Part_or_value"] for r in items if r["Reference"].startswith("U")]
        base = estimate(items, sum(prices[k] for k in chips) * RATE)
        savings, _ = pricing(items)
        return {k: base[k] + savings[k] * RATE for k in caps}

    old = scenario(before)
    surviving = scenario([r for r in before if r["Reference"] not in REMOVED])
    new = scenario(bom)
    assert set(k for k in caps if old[k] != new[k]) == {"supply"}
    assert len([r for r in bom if r["Reference"].startswith("U")]) == 30
    assert len([r for r in bom if "0.01%" in r["Part_or_value"]]) == 2
    _, purchases = pricing(bom)
    assert all("supply/U12 " not in r["references"] + " " for r in purchases)
    write("c04/purchase.csv", purchases)
    write("c04/kitting.csv", groups_for_quote(bom))

    def money(n):
        return float(n.quantize(D(".01")))

    assert money(sum(old.values())) == 1692.89
    return dict(
        currency="NZD",
        count=1,
        gst_percent=15,
        nzd_per_usd=1.856944,
        delivery="allowance",
        c03=money(sum(old.values())),
        parts_removed=sorted(REMOVED),
        savings_removed_parts=money(old["supply"] - surviving["supply"]),
        net_savings_resistor_changes=money(surviving["supply"] - new["supply"]),
        savings=money(sum(old.values()) - sum(new.values())),
        estimate={k: money(v) for k, v in new.items()},
        total=money(sum(new.values())),
        gap_to_900=money(sum(new.values()) - 900),
        excluding_supply=money(sum(new.values()) - new["supply"]),
        unquoted=list(caps),
        fully_quoted_below_900=False,
        missing_costs=json.loads((HERE / "cost-check.json").read_text())["missing_costs_if_unquoted"],
    )


def test_rejection(parts, pins):
    for ref in ("R19", "R20", "R41"):
        bad = deepcopy(parts)
        bad[ref].find("value").text = "1M"
        try:
            check_sources(bad, pins)
        except AssertionError:
            continue
        raise AssertionError("bad gain accepted " + ref)
    for ref, pin, net in (("U6", "5", "INV_REF"), ("U506", "6", "P03_REF5"), ("R36", "2", "AGND")):
        changed = deepcopy(pins)
        changed[ref][pin] = net
        try:
            check_sources(parts, changed)
        except AssertionError:
            continue
        raise AssertionError("bad connection accepted " + ref)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    pcb = C04 / (NAME + ".kicad_pcb")
    sch = C04 / (NAME + ".kicad_sch")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        xml = path / "net.xml"

        def run(*args):
            subprocess.run(["kicad-cli", *args], check=True)

        run("sch", "erc", "--exit-code-violations", "-o", path / "erc.txt", sch)
        run("sch", "export", "netlist", "--format", "kicadxml", "-o", xml, sch)
        parts, pins = netlist(xml)
        assert set(parts) == {c["ref"] for c in design()} - REMOVED
        lot = check()
        assert lot["signal_sha256"] == SIGNAL_SHA
        signal = signal_parts()
        for a, b, c, d, src, dst, *_ in PORTS:
            assert pins[a][str(b)] == src
            assert any(v[0] == str(d) and v[1] == dst for v in signal[c]["pins"])
        monitor = verify(xml, circuit())
        result = check_sources(parts, pins)
        test_rejection(parts, pins)
        run("pcb", "drc", "--schematic-parity", "--format", "json", "-o", path / "drc.json", pcb)
        drc = json.loads((path / "drc.json").read_text())
        assert not drc["schematic_parity"] and not drc["unconnected_items"]
        warnings = Counter(v["type"] for v in drc["violations"])
        assert all(
            v["severity"] == "warning" and v["type"] == "lib_footprint_mismatch" for v in drc["violations"]
        )
        result.update(
            board_sha256=sha256(pcb.read_bytes()).hexdigest(),
            schematic_sha256=sha256(sch.read_bytes()).hexdigest(),
            signal_sha256=SIGNAL_SHA,
            kicad=subprocess.check_output(["kicad-cli", "version"], text=True).strip(),
            erc=0,
            drc_errors=0,
            schematic_parity=0,
            opens=0,
            warnings=warnings,
            monitor_corners=monitor["threshold_corners"],
            endpoints_checked=len(PORTS),
            led_channels=lot["led_channels"],
            fabrication_released=False,
        )
    budget = compare()
    for name, data in [("cost-check", budget), ("verification", result)]:
        (C04 / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    print(budget)


if __name__ == "__main__":
    main()
