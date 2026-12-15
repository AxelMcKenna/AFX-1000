"""Buy U5 separately unless a consolidated order is confirmed."""

import json

from c22_build import FX, TAX, D, cents, estimate, rows, write
from c24_design import POWER, ROOT, previous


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
        file(name, (previous.ROOT / name).read_text().replace("C23 ", "C24 "))
    order = rows(previous.ROOT / "orders.csv")
    for r in order:
        r["order"] = r["order"].replace("C23 ", "C24 ")
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        for anchor, extra in {"A.R413": "W.R19", "A.R414": "W.R20", "W.C17": "W.C19"}.items():
            if anchor in r["placements"].split():
                r["placements"] += " " + extra
                if extra == "W.C19":
                    r["order"] = r["order"].replace("0805 100n", "two 0805 100n")
                else:
                    assert int(r["paid_qty"]) >= len(r["placements"].split())
    for group, item, usd, url, ref in [
        (
            "Power",
            "TLV7011DBVR",
            "0.869",
            "https://www.ti.com/product/TLV7011/part-details/TLV7011DBVR",
            "W.U5",
        ),
        ("Delivery", "Extra parcel if U5 ships separately", "15", "", ""),
    ]:
        order.append(
            dict(
                group=group,
                order=item,
                paid_qty=1,
                currency="USD",
                unit=usd,
                basis="list" if ref else "allowance",
                nzd_incl_gst=cents(FX * TAX * D(usd)),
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
        row["include"] = row["include"].replace("C23 ", "C24 ").replace("C12-C18", "C12-C19 and R19/R20")
        row["include"] += {
            "Power": " Include U5 TLV7011DBVR, confirm minimum quantity.",
            "Delivery": " Verify U5 parcel or document consolidated shipping.",
            "Board service": " Include all 47 W placements and inspect U5 orientation.",
        }.get(group, "")
    table("quote.csv", quotes)
    return summary


if __name__ == "__main__":
    print(generate(True))
