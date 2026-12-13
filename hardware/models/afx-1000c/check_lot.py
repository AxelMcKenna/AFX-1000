"""Independent regression checks for the C03 purchase and carrier schedules."""

import json
from decimal import Decimal as D
from hashlib import sha256

from design import HW
from panel import CAD, PANELS
from procurement import groups_for_quote, order, pricing, read, signal_parts

from hardware.electronics.common.sexpr import children, first, read_sexpr


def check():
    manifest = json.loads((CAD / "panel_electrical/assembly-manifest.json").read_text())
    installed = {c["instance"]: c for c in manifest["passive_board_instances"]}
    mapping = read("panels/lot-pick.csv")
    positions = read("panels/lot-placement.csv")
    available = {r["instance"] for r in positions}
    assert len(available) == len(positions) == 14
    refs = {}
    hashes = {}
    for name in ("lot-06", "lot-16"):
        path = PANELS / (name + ".kicad_pcb")
        hashes[name] = sha256(path.read_bytes()).hexdigest()
        board = read_sexpr(path.read_text())
        for f in children(board, "footprint"):
            ref = first(f, "property")[2]
            assert ref not in refs
            refs[ref] = f[1]
    assert len(refs) == 190
    seen = set()
    for r in mapping:
        a, b = installed[r["panel_position"]], installed[r["installed_at"]]
        assert r["panel_position"] in available
        assert a["pcb"] == b["pcb"] and a["design"] == r["design"] == b["design"]
        assert 1 <= int(r["copy"]) <= 5
        assert r["panel_ref"] in refs
        local = next(k for k, v in a["ref_map"].items() if v == r["panel_ref"])
        assert b["ref_map"][local] == r["installed_ref"]
        assert r["wire_net"] == b["external_ports"].get(local, "")
        seen.add((r["copy"], r["panel_ref"]))
    assert len(seen) == len(mapping) == 290
    assert {r["installed_ref"] for r in mapping} == {
        v for b in installed.values() for v in b["ref_map"].values()
    }
    assert len({(r["copy"], r["panel_position"]) for r in mapping}) == len(installed) == 34
    pins = {(c["ref"], p["number"]): p["net"] for c in manifest["components"] for p in c["pins"]}
    channels = read("panels/lot-channels.csv")
    assert len(channels) == len({r["channel"] for r in channels}) == 96
    for r in channels:
        target = manifest["channels"][r["channel"]]
        assert target["instance"] == r["installed_at"]
        assert target["net"] == r["net"] == pins[r["installed_ref"], r["pin"]]
    bom = read("power/bom.csv")
    _, rows = pricing(bom)
    assert [{k: str(v) for k, v in row.items()} for row in rows] == read("purchase.csv")
    listing = groups_for_quote(bom)
    assert [{k: str(v) for k, v in row.items()} for row in listing] == read("kitting.csv")
    indexed = [ref for row in listing for ref in row["references"].split()]
    assert len(indexed) == len(set(indexed)) == 1055
    fitted = [ref for row in rows for ref in row["references"].split()]
    expected = {
        "signal/" + ref for ref, c in signal_parts().items() if "_U" in ref and c["value"] != "DaisySeed3"
    }
    expected.update("supply/" + c["Reference"] for c in bom if c["Reference"].startswith("U"))
    assert len(expected) == 77 and expected <= set(fitted) <= set(indexed)
    assert len(fitted) == len(set(fitted)) == 108
    parts = {r["mpn"]: r for r in rows}
    offers = {r["sku"]: r for r in read("catalog.csv")}
    assert parts["B3F-1000"]["paid"] == 30
    assert parts["SN74HCS08DR"]["paid"] == 5
    assert parts["OPA4192IDR"]["required"] == 2
    assert not parts["TLC5947DAPR"]["sku"]
    assert not parts["SN74LVC1G17DCKR"]["sku"]
    assert not parts["SN74LVC8T245PWR"]["sku"]
    assert pricing(bom, {"signal"})[0]["signal"] == 0
    for r in rows:
        if r["sku"]:
            o = offers[r["sku"]]
            assert o["mpn"] == r["mpn"] and o["make"] == r["make"]
            assert r["paid"] <= int(o["stock"])
            assert r["paid"] % int(o["multiple"]) == 0
            assert r["paid"] >= max(r["required"], int(o["minimum"]))
            assert r["scenario_usd"] == r["paid"] * r["unit_usd"]
    test = dict(minimum=5, multiple=5, stock=10, usd_tiers="1=2|10=0.90")
    assert order(test, 4) == (D("9"), 10, D(".9"))
    assert order(dict(test, stock=4), 4) is None
    return dict(
        panels_sha256=hashes,
        installed_carriers=len(installed),
        led_channels=len(channels),
        kitting_positions=len(indexed),
        signal_sha256=sha256(
            (HW / "cad/engineering-06/signal/signal_main.kicad_pcb").read_bytes()
        ).hexdigest(),
    )
