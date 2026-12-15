"""One instrument. Compare the whole paid line to the C02 fitted estimate."""

import csv
import json
import re
from collections import defaultdict
from decimal import Decimal as D

from design import HERE, HW
from panel import CAD

from hardware.electronics.common.sexpr import first, read_sexpr

# Manufacturer ordering tables and review status in SOURCING.md.
ORDER_CODES = {"OPA2992D": "OPA2992IDR", "TLV1824IDR": "TLV1824DR"}
REEL = {"TPS389033DSET": "TPS389033DSER", "TPS7A1601DGNR": "TPS7A1601DGNT"}


def read(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (HERE / name).open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def signal_parts():
    line = next(
        l
        for l in (HW / "cad/engineering-06/bench.html").read_text().splitlines()
        if l.startswith("const boards=")
    )
    return json.loads(line[13:-1])["signal"]["parts"]


def controls():
    manifest = json.loads((CAD / "panel_electrical/assembly-manifest.json").read_text())
    for c in manifest["components"]:
        if c["part"].endswith("MAIN_BOUNDARY") or c["footprint"].split(":")[-1] in (
            "M2",
            "Wire",
            "WirePad",
            "BankWirePad",
        ):
            continue
        yield c


def order(offer, needed):
    """Price only attainable breaks. Pay for surplus even if it stays in the bag."""
    minimum, step, stock = (int(offer[k]) for k in ("minimum", "multiple", "stock"))
    tiers = sorted((int(n), D(price)) for n, price in (t.split("=") for t in offer["usd_tiers"].split("|")))
    assert minimum >= 1 and step >= 1 and all(p.is_finite() and p > 0 for _, p in tiers)
    options = []
    for n, _ in tiers:
        paid = ((max(needed, minimum, n) + step - 1) // step) * step
        if paid <= stock:
            unit = next(p for q, p in reversed(tiers) if q <= paid)
            options.append((paid * unit, paid, unit))
    return min(options, default=None)


def manufacturer(code):
    if code.startswith(("LT", "ADR", "ADP")):
        return "ADI"
    if code.startswith("MCP"):
        return "MICROCHIP"
    if code == "B3F-1000":
        return "OMRON"
    if code == "SRP7050WA-330M":
        return "BOURNS"
    return "TI"


def pricing(bom, quoted=()):
    prices = {
        (lot, r["device"]): r
        for lot, name in (("supply", "ic-prices.csv"), ("signal", "signal-prices.csv"))
        for r in read(name)
    }
    groups = defaultdict(list)

    def add(lot, ref, value):
        p = prices[lot, value]
        code = ORDER_CODES.get(value, p.get("purchase_code", value))
        groups[code].append((lot, ref, D(p["usd_before_gst"])))

    for ref, c in signal_parts().items():
        if "_U" in ref and c["value"] != "DaisySeed3":
            add("signal", ref, c["value"])
    for c in bom:
        ref, value = c["Reference"], c["Part_or_value"]
        if ref.startswith("U"):
            add("supply", ref, value)
        if ref.startswith("L") and value.endswith(" SRP7050WA-330M"):
            groups["SRP7050WA-330M"].append(("supply", ref, D("1.40")))
    for c in controls():
        if c["part"] == "B3F-1000":
            groups[c["part"]].append(("panel", c["ref"], D(".18")))
    offers = read("catalog.csv")
    changes = defaultdict(D)
    rows = []
    for code, parts in sorted(groups.items()):
        # Recalculate MOQ if a separate delivered quote takes some references away.
        parts = [p for p in parts if p[0] not in quoted]
        n = len(parts)
        if not n:
            continue
        base = sum(p[2] for p in parts)
        make = manufacturer(code)
        options = []
        for o in offers:
            if o["make"] != make or o["mpn"] not in (code, REEL.get(code)):
                continue
            choice = order(o, n)
            if choice:
                options.append((*choice, o["sku"], o["mpn"]))
        sku = ""
        mpn = code
        total = base
        unit = paid = ""
        if options and (min(options)[0] < base or code in ORDER_CODES.values()):
            total, paid, unit, sku, mpn = min(options)
        for lot, _, amount in parts:
            changes[lot] += total / n - amount
        rows.append(
            dict(
                make=make,
                mpn=mpn,
                required=n,
                sku=sku,
                paid=paid,
                unit_usd=unit,
                c02_usd=base,
                scenario_usd=total,
                saving_usd=base - total,
                basis="catalog review" if sku else "unverified C02 estimate",
                references=" ".join(f"{lot}/{ref}" for lot, ref, _ in parts),
            )
        )
    return changes, rows


def groups_for_quote(bom, *, signal=None, board_path=None, omit=()):
    """Build a kitting index. Preserve every value string, footprint and board reference."""
    if signal is None:
        signal = signal_parts()
    board = (board_path or HW / "cad/engineering-06/signal/signal_main.kicad_pcb").read_text()
    seen = set()
    lines = defaultdict(list)

    def add(lot, ref, value, fp):
        key = lot + "/" + ref
        assert key not in seen
        seen.add(key)
        # Library prefix differs by source sheet. Keep all actual library IDs.
        package = re.sub(r"^TB05_[A-Z]_", "", fp)
        lines[value, package].append((key, fp))

    for block in board.split("\n\t(footprint ")[1:]:
        fp = read_sexpr("(footprint " + block.split("\n\t)")[0] + ")")
        ref = first(fp, "property")[2]
        if ref not in omit:
            add("signal", ref, signal[ref]["value"], fp[1])
    assert len(seen) + len(omit) == len(signal) == 477
    for c in bom:
        add("supply", c["Reference"], c["Part_or_value"], c["Footprint"])
    for c in controls():
        add("panel", c["ref"], c["part"], c["footprint"])
    return [
        dict(
            value=value,
            footprints=" | ".join(sorted({fp for _, fp in parts})),
            positions=len(parts),
            references=" ".join(r for r, _ in parts),
        )
        for (value, _), parts in sorted(lines.items())
    ]
