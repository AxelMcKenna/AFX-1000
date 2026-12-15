"""One C25 DIY unit with separate timer and TI delivery allowances."""

import json

from c22_build import FX, TAX, D, cents, estimate, rows, write
from c25_design import POWER, ROOT, previous


def generate(save=False):
    def table(name, entries):
        path = ROOT / name
        if save:
            write(path, entries)
        assert rows(path) == [{k: str(v) for k, v in r.items()} for r in entries]

    def file(name, data):
        if save:
            (ROOT / name).write_text(data)
        assert (ROOT / name).read_text() == data

    for name in ("quote.py", "wires.csv", "wiring.html", "tones.py"):
        file(name, (previous.ROOT / name).read_text().replace("C24 ", "C25 "))
    order = rows(previous.ROOT / "orders.csv")
    for r in order:
        r["order"] = r["order"].replace("C24 ", "C25 ")
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        if "W.R20" in r["placements"].split():
            r["placements"] = r["placements"].replace(" W.R20", "")
        if "W.R10" in r["placements"].split():
            r["placements"] = r["placements"].replace(" W.R14", "").replace(" W.R10", "")
            r["order"] = r["order"].replace("two 100k, screened 4.7u", "three 100k, two 100nF X7R 25V")
    assert order.pop()["order"] == "Extra parcel if U5 ships separately"
    assert order.pop()["placements"] == "W.U5"
    for group, item, currency, price, url, ref in [
        (
            "Power",
            "LTC6994IS6-1#TRMPBF",
            "NZD",
            "12.35",
            "https://nz.element14.com/analog-devices/ltc6994is6-1-trmpbf/delay-block-1-timer-tsot-23/dp/4023698",
            "W.U5",
        ),
        (
            "Power",
            "SN74LVC1G97DBVR",
            "USD",
            "0.238",
            "https://www.ti.com/product/SN74LVC1G97/part-details/SN74LVC1G97DBVR",
            "W.U6",
        ),
        (
            "Power",
            "TPS3808G01DBVR",
            "USD",
            "1.891",
            "https://www.ti.com/product/TPS3808/part-details/TPS3808G01DBVR",
            "W.U7",
        ),
        (
            "Power",
            "Additional resistor lots including 130k 0805 1%, 93.1k 0805 0.1%, 68.1k 0603 1%, 10k 0603 0.1%",
            "USD",
            "2",
            "",
            "W.R10 W.R14 W.R20 W.R21",
        ),
        ("Delivery", "Timer cut tape parcel", "NZD", "20", "", ""),
        ("Delivery", "TI parcel for U6 and U7", "USD", "15", "", ""),
    ]:
        order.append(
            dict(
                group=group,
                order=item,
                paid_qty=1,
                currency=currency,
                unit=price,
                basis="list" if url else "allowance",
                nzd_incl_gst=cents((FX if currency == "USD" else 1) * TAX * D(price)),
                source=url,
                placements=ref,
            )
        )
    assert sorted(
        ref[2:] for r in order for ref in r["placements"].split() if ref.startswith("W.")
    ) == sorted(r["Reference"] for r in rows(POWER / "bom.csv"))
    table("orders.csv", order)
    cost = estimate(order)
    file("cost-check.json", cost)
    summary = json.loads(cost)
    quotes = rows(previous.ROOT / "quote.csv")
    for row in quotes:
        group = row["group"]
        row["estimated_nzd"] = f"{summary['by_group'][group]:.2f}"
        row["include"] = (
            row["include"]
            .replace("C24 ", "C25 ")
            .replace("R19/R20.", "R19.")
            .replace(" and screened C11", "")
            .replace(" Use the C25 C11 screen.", "")
            .replace("R10 100k", "R10 130k")
            .replace("U5 TLV7011DBVR", "U5 LTC6994IS6-1, U6 and U7")
            .replace("U5 parcel", "both new parcels")
            .replace("47 W", "50 W")
            .replace("inspect U5", "inspect U5, U6 and U7")
        )
    table("quote.csv", quotes)
    return summary


if __name__ == "__main__":
    print(generate(True))
