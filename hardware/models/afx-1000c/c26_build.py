"""One-unit C26 sourcing model. IC prices are list snapshots, freight is provisional."""

import json

from c22_build import FX, TAX, D, cents, estimate, rows, write
from c26_design import POWER, ROOT, previous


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
        file(name, (previous.ROOT / name).read_text().replace("C25 ", "C26 "))
    order = rows(previous.ROOT / "orders.csv")
    for r in order:
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        r["order"] = (
            r["order"]
            .replace("C25 ", "C26 ")
            .replace("TI parcel for U6 and U7", "TI parcel for U6-U10 and U13")
        )
        if "W.R3" in r["placements"].split():
            r["order"] = r["order"].replace("three 100k", "60.4k, 12k, two 100k")
        if "W.C14" in r["placements"].split():
            r["placements"] += " W.C25 W.C26 W.C27 W.C28 W.C29 W.C30"
            assert len(r["placements"].split()) <= int(r["paid_qty"])
    for family, part, price, ref in [
        ("SN74HCS74", "SN74HCS74PWR", "0.39", "W.U8"),
        ("TLV9022", "TLV9022PWR", "1.933", "W.U9"),
        ("REF3425", "REF3425IDBVR", "3.757", "W.U10"),
        ("SN74LVC1G14", "SN74LVC1G14DCKR", "0.109", "W.U13"),
        ("LCSC", "SN74LVC1G06DCKR", "0.1695", "W.U11 W.U12"),
        (
            "",
            "Protection passive lots including 10k and 8.96k 0.1% 0603, reset X7R and local bypasses",
            "4",
            " ".join([f"W.R{i}" for i in range(22, 34)] + [f"W.C{i}" for i in (*range(20, 25), 31, 32, 33)]),
        ),
    ]:
        qty = 5 if family == "LCSC" else 1
        link = f"https://www.ti.com/product/{family}/part-details/{part}" if family else ""
        if family == "LCSC":
            link = "https://www.lcsc.com/product-detail/C7828.html"
        order.append(
            dict(
                group="Power",
                order=part,
                paid_qty=qty,
                currency="USD",
                unit=price,
                basis="list" if family else "allowance",
                nzd_incl_gst=cents(FX * TAX * D(price) * qty),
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
            .replace("C25 ", "C26 ")
            .replace("50 W", "82 W")
            .replace("inspect U5, U6 and U7", "inspect U5 through U13")
            .replace("U6 and U7, confirm", "U6 through U13, confirm")
            .replace("W.C12-C19 and R19.", "W.C12-C19, C25-C30 and R19.")
        )
        if r["group"] == "Power":
            r["include"] += (
                " Check R3 60.4k, R8 12k, R22-R33 and protection capacitor lots. Verify reference and comparator grades."
            )
    table("quote.csv", quotes)
    return summary


if __name__ == "__main__":
    print(generate(True))
