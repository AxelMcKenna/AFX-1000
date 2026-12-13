"""C05 complete-unit price screen with full pack charges and explicit unknowns."""

import json
import re
from collections import Counter
from decimal import Decimal as D

from c05_signal import NEW, PCB, PROBES, RATIOS, ROOT, blocks
from costs import RATE, caps, estimate
from procurement import groups_for_quote, order, pricing, read, signal_parts, write


def money(v):
    return float(v.quantize(D("0.01")))


def stock(signal):
    # Cut one sacrificial column between pieces. Avoid press-fit or power contacts.
    rows = []
    offers = read("c05/headers.csv")
    footprints = {}
    for block in blocks((NEW / PCB).read_text()):
        header = re.match(r'\s*\(footprint "[^"]+:PinHeader_([12])x(\d+)_P2\.54mm_Vertical"', block.group())
        if header:
            ref = re.search(r'\(property "Reference" "([^"]+)"', block.group())[1]
            footprints[ref] = tuple(map(int, header.groups()))
    for columns, sku in ((1, "C2337"), (2, "C2333")):
        offer = next(x for x in offers if x["sku"] == sku)
        assert offer["mpn"] == f"2.54-{columns}*40P"
        pieces = []
        for ref, part in signal.items():
            if ref in PROBES or not re.fullmatch(r"(Header\d+|Conn_01x\d+)", part["value"]):
                continue
            width, length = footprints[ref]
            assert width * length == len(part["pins"]) and length <= 40
            assert all(pin[6] == 1.0 for pin in part["pins"])
            if width == columns:
                pieces.append((length, ref))
        bars = []
        batch = []
        for size, ref in sorted(pieces, reverse=True):
            assert all(abs(x[4] - 1.7) < 0.001 for x in signal[ref]["pins"])
            index = next((i for i, n in enumerate(bars) if n + size <= 40), len(bars))
            if index == len(bars):
                bars.append(0)
            start = bars[index] + 1
            end = start + size - 1
            batch.append(
                dict(
                    sku=sku,
                    rows=columns,
                    strip=index + 1,
                    first_column=start,
                    last_column=end,
                    reference=ref,
                    contacts=size * columns,
                )
            )
            bars[index] = end + 1
        price, paid, unit = order(offer, len(bars))
        offer.update(strips_needed=len(bars), strips_paid=paid, unit_usd=str(unit), total_usd=str(price))
        rows.extend(sorted(batch, key=lambda x: (x["strip"], x["first_column"])))
    assert len(set(r["reference"] for r in rows)) == len(rows) == 25
    write("c05/cuts.csv", rows)
    write("c05/order.csv", offers)
    return sum(D(o["total_usd"]) for o in offers)


def budget(quotes=None, generate=False):
    signal = signal_parts()
    bom = read("c04/bom.csv")
    prices = {r["device"]: D(r["usd_before_gst"]) for r in read("ic-prices.csv")}
    devices = Counter(c["Part_or_value"] for c in bom if c["Reference"].startswith("U"))
    fitted = sum(prices[k] * n for k, n in devices.items()) * RATE
    old = estimate(bom, fitted)
    for ref, value in RATIOS.items():
        assert "0.01%" in signal[ref]["value"]
        signal[ref]["value"] = value
    new = estimate(bom, fitted, signal=signal)
    # The seven headers were inside the $45 connector + loom allowance.
    # Keep that entire lot until the remaining crimps and harnesses have quotes.
    delta, purchases = pricing(bom)
    c04 = sum(old.values()) + sum(delta.values()) * RATE
    assert money(c04) == 1613.59
    current = {k: v + delta[k] * RATE for k, v in new.items()}
    inputs = (
        quotes if quotes is not None else {r["category"]: r["landed_nzd"] for r in read("c05/quotes.csv")}
    )
    if inputs.keys() != caps.keys():
        raise ValueError("Need one entry per complete lot")
    paid = {k: D(v) for k, v in inputs.items() if v.strip()}
    if any(not x.is_finite() or x < 0 or x != x.quantize(D(".01")) for x in paid.values()):
        raise ValueError("Use nonnegative NZD cents")
    partial, _ = pricing(bom, paid)
    used = {k: paid.get(k, v + partial[k] * RATE) for k, v in new.items()}
    total = sum(used.values())
    if generate:
        strips = stock(signal)
        write("c05/kitting.csv", groups_for_quote(bom, signal=signal, board_path=NEW / PCB, omit=PROBES))
        write("c05/purchase.csv", purchases)
    result = dict(
        currency="NZD",
        units=1,
        gst_percent=15,
        exchange_nzd_per_usd=1.856944,
        earlier_total=money(c04),
        signal_resistor_allowance_savings=money(c04 - sum(current.values())),
        estimated_lots={k: money(v) for k, v in current.items()},
        estimated_total=money(sum(current.values())),
        estimate_excluding_signal=money(sum(current.values()) - current["signal"]),
        estimate_without_pcb_hardware_or_freight=money(
            sum(current[k] for k in ("seed", "supply", "signal", "panel"))
        ),
        used_lots={k: money(v) for k, v in used.items()},
        scenario_total=money(total),
        gap_to_900=money(total - 900),
        unquoted=sorted(set(caps) - set(paid)),
        fully_quoted_below_900=len(paid) == 7 and total < 900,
        missing_costs_if_unquoted=json.loads((ROOT.parent / "c04/cost-check.json").read_text())[
            "missing_costs"
        ],
    )
    if generate:
        result.update(
            estimated_header_packs_inside_hardware_nzd=money(strips * RATE),
            unallocated_connector_and_wire_allowance_nzd=money((45 - strips) * RATE),
        )
        (ROOT / "cost-check.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    test = {k: str(v) for k, v in caps.items()}
    assert budget(dict(test, supply="189.99"))["fully_quoted_below_900"]
    assert not budget(dict(test, supply="190"))["fully_quoted_below_900"]
    assert not budget(dict(test, freight=""))["fully_quoted_below_900"]
    print(budget(generate=True))
