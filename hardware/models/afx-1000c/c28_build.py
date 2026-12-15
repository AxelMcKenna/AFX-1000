"""One-unit C28 sourcing model. IC prices are list snapshots, freight is provisional."""

import json

from c22_build import FX, TAX, D, cents, estimate, rows, write
from c28_design import POWER, ROOT, previous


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
        file(name, (previous.ROOT / name).read_text().replace("C27 ", "C28 "))
    order = rows(previous.ROOT / "orders.csv")
    for r in order:
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        refs = r["placements"].split()
        r["order"] = r["order"].replace("C27 ", "C28 ")
        if "W.R4" in refs:
            r["order"] += ", R4 150k 1% 0805"
        if "W.R34" in refs:
            r["order"] = "6.81k 1% 0603 R34 resistor lot"
        if "W.R32" in refs:
            r["placements"] += " W.R37"
        if "W.R20" in refs:
            r["placements"] += " W.R35"
        r["order"] = r["order"].replace("TI parcel for U6-U10 and U13", "TI parcel for U6-U10 and U13-U14")
    for name, price, ref, link in [
        (
            "TLV803EA29DCKR",
            "0.645",
            "W.U14",
            "https://www.ti.com/product/TLV803E/part-details/TLV803EA29DCKR",
        ),
        ("365k 1% 0603 R36 resistor lot", "0.50", "W.R36", ""),
    ]:
        order.append(
            dict(
                group="Power",
                order=name,
                paid_qty=1,
                currency="USD",
                unit=price,
                basis="list" if link else "allowance",
                nzd_incl_gst=cents(FX * TAX * D(price)),
                source=link,
                placements=ref,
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
            .replace("C27 ", "C28 ")
            .replace("84 W", "88 W")
            .replace("through U13", "through U14")
            .replace("28.7k R34", "6.81k R34, 68.1k R35, 365k R36, 33k R37, 150k R4, TLV803EA29DCKR U14")
        )
    table("quote.csv", quotes)
    return summary


if __name__ == "__main__":
    print(generate(True))
