"""One-unit C29 sourcing model. U15 is a provisional allowance, freight is provisional."""

import json

from c22_build import FX, TAX, D, cents, estimate, rows, write
from c29_design import POWER, ROOT, previous


def generate(save=False):
    def table(name, entries):
        path = ROOT / name
        if save:
            write(path, entries)
        assert rows(path) == [{k: str(v) for k, v in row.items()} for row in entries]

    def file(name, data):
        if save:
            (ROOT / name).write_text(data)
        assert (ROOT / name).read_text() == data

    for name in (
        "wires.csv",
        "wiring.html",
        "capture.py",
        "quote.py",
        "tones.py",
        "logic.csv",
        "startup.csv",
        "reduced.csv",
    ):
        data = (previous.ROOT / name).read_text().replace("C28 ", "C29 ")
        if name in ("wires.csv", "wiring.html"):
            data = data.replace("REG5", "INSERT5")
        file(name, data)
    order = rows(previous.ROOT / "orders.csv")
    for r in order:
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        refs = r["placements"].split()
        r["order"] = r["order"].replace("C28 ", "C29 ")
        if "W.C31" in refs:
            r["placements"] += " W.C35"
            r["order"] += ", C35 100nF X7R 25V 0805"
        r["order"] = r["order"].replace("U13-U14", "U13-U15")
    price = D("1.50")
    order.append(
        dict(
            group="Power",
            order="TPS2553DBVR-1 latch-off",
            paid_qty=1,
            currency="USD",
            unit=price,
            basis="allowance",
            nzd_incl_gst=cents(FX * TAX * price),
            source="https://www.ti.com/product/TPS2553-1/part-details/TPS2553DBVR-1",
            placements="W.U15",
        )
    )
    order.append(
        dict(
            group="Power",
            order="64.9k 0.1% 0805 R38, 0.2% total, resistor lot",
            paid_qty=1,
            currency="USD",
            unit="1.00",
            basis="allowance",
            nzd_incl_gst=cents(FX * TAX),
            source="",
            placements="W.R38",
        )
    )
    assert sorted(
        ref[2:] for r in order for ref in r["placements"].split() if ref.startswith("W.")
    ) == sorted(p["Reference"] for p in rows(POWER / "bom.csv"))
    table("orders.csv", order)
    cost = estimate(order)
    file("cost-check.json", cost)
    summary = json.loads(cost)
    quotes = rows(previous.ROOT / "quote.csv")
    for r in quotes:
        r["estimated_nzd"] = f"{summary['by_group'][r['group']]:.2f}"
        r["include"] = (
            r["include"]
            .replace("C28 ", "C29 ")
            .replace("88 W", "91 W")
            .replace("through U14", "through U15")
            .replace("R22-R33", "R22-R33, R38 64.9k 0.1%, C35 100n, U15 TPS2553DBVR-1")
        )
    table("quote.csv", quotes)
    return summary


if __name__ == "__main__":
    print(generate(True))
