"""One-unit C27 sourcing model. IC prices are list snapshots, freight is provisional."""

import json

from c22_build import FX, TAX, D, cents, estimate, rows, write
from c27_design import POWER, ROOT, previous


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
        file(name, (previous.ROOT / name).read_text().replace("C26 ", "C27 "))
    order = rows(previous.ROOT / "orders.csv")
    for r in order:
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        refs = r["placements"].split()
        r["order"] = r["order"].replace("C26 ", "C27 ")
        if "W.U13" in refs:
            assert refs == ["W.U13"]
            r.update(
                order="SN74LVC2G14DCKR",
                unit="0.135",
                source="https://www.ti.com/product/SN74LVC2G14/part-details/SN74LVC2G14DCKR",
                nzd_incl_gst=cents(FX * TAX * D("0.135")),
            )
        if "W.C30" in refs:
            r["placements"] += " W.C34"
            assert len(refs) + 1 <= int(r["paid_qty"])
    order.append(
        dict(
            group="Power",
            order="28.7k 1% 0603 R34 resistor lot",
            paid_qty=1,
            currency="USD",
            unit="0.50",
            basis="allowance",
            nzd_incl_gst=cents(FX * TAX * D("0.50")),
            source="",
            placements="W.R34",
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
            .replace("C26 ", "C27 ")
            .replace("82 W", "84 W")
            .replace("C25-C30 and R19", "C25-C30, C34 and R19")
        )
        if r["group"] == "Power":
            r["include"] += " Check 28.7k R34 and six-pin SN74LVC2G14DCKR U13."
    table("quote.csv", quotes)
    return summary


if __name__ == "__main__":
    print(generate(True))
