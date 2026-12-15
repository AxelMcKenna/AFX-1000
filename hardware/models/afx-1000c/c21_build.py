"""Compile the C21 fit variant. No credit for the removed carrier header."""

import json

from c11_costs import FX, TAX, D, cents, totals
from c17_design import write
from c19_costs import ROOT as PRIOR
from c21_dc import HARNESS, ROOT
from verify_c10 import rows


def wire_card(wires):
    lines = []
    for row in wires:
        plug = row["from"]
        pin = row["pin"]
        signal = row["signal"]
        if plug == "P.J4":
            signal = ["Seed 5 V", "Seed return", "LED 5 V", "LED return"][int(pin) - 1]
        elif plug == "W.J24" and pin == "1":
            signal = "24 V"
        elif plug == "W.J3" and pin == "1":
            signal = "5 V"
        elif plug == "P.J6":
            signal = {"D13": "D13 pulse", "D26": "D26 ready", "D28": "D28 permit", "D14": "D14 send"}.get(
                signal, signal
            )
        start = ' class="start"' if pin == "1" else ""
        lines.append(f"""<tr{start}><td>{row["plug"]}</td><th>{plug} · {pin}</th><td>{signal}</td>
<td>{row["to"]} · {row["target_pin"]}</td><td>{row["length_mm"]} / {row["awg"]}</td><td>□</td></tr>""")
    return (ROOT.parent / "c21_card.html").read_text().replace("<!--WIRES-->", "\n".join(lines))


def generate(save=False):
    def table(name, items):
        path = ROOT / name
        if save:
            write(path, items)
        assert rows(path) == [{k: str(v) for k, v in item.items()} for item in items]

    power = rows(ROOT.parent / "c14/power/bom.csv")
    (j,) = [r for r in power if r["Reference"] == "J4"]
    assert j["Part_or_value"] == "B4B-XH-A"
    j.update(
        Part_or_value="Four direct tails (omit header)",
        Note="22 AWG to P.J4 pins 1 through 4 in order. Anchor on tray. Fit XH4 header at panel only.",
    )
    table("power-parts.csv", power)
    wires = rows(ROOT.parent / "c12/harness.csv")
    for wire in wires:
        port = wire["from"].split(".")[1]
        length, gauge, mates = ({**HARNESS["direct"], "J2": (200, 26, 1)})[port]
        assert mates == 1
        wire.update(
            length_mm=length,
            awg=gauge,
            plug={"J2": "XHP-2", "J4": "XHP-4", "J5": "XHP-5", "J6": "XHP-6", "J3": "PHR-2", "J24": "PHR-3"}[
                port
            ],
            termination="W.J4 direct solder" if port == "J4" else "A insulated tail",
        )
    table("wires.csv", wires)
    card = ROOT / "wiring.html"
    if save:
        card.write_text(wire_card(wires))
    assert card.read_text() == wire_card(wires)
    prices = rows(ROOT / "sourcing.csv")
    selected = {r["designator"]: r for r in prices if r["designator"] != "alternative only"}
    order = []
    for r in rows(PRIOR / "orders.csv"):
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        refs = r["placements"].split()
        matches = [ref for ref in refs if ref in selected]
        if matches:
            assert r["basis"] == "allowance"
            for ref in matches:
                item = selected.pop(ref)
                cost = D(item["unit_usd"]) * int(item["minimum"])
                price = cents(cost * FX * TAX)
                order.append(
                    dict(
                        r,
                        order=item["part"],
                        paid_qty=item["minimum"],
                        unit=item["unit_usd"],
                        currency="USD",
                        basis="list",
                        source=f"https://www.lcsc.com/product-detail/{item['code']}.html",
                        placements=ref,
                        nzd_incl_gst=price,
                    )
                )
                r["nzd_incl_gst"] -= price
                refs.remove(ref)
            assert r["nzd_incl_gst"] > 0
            r.update(
                order={
                    "Assembly": "XHP-2/4/5/6 preterminated sets including four 22 AWG XHP-4 leads",
                    "Power": "PHR-2/3 preterminated 24 AWG leads, four M3 screws. W.J4 direct solder only",
                    "Audio": "TVS, FETs, D24 STPS2L40AF and other Schottkys",
                }[r["group"]],
                currency="NZD",
                unit=r["nzd_incl_gst"],
                placements=" ".join(refs),
            )
        if r["order"].startswith("326 x"):
            r["order"] = "C21 " + r["order"]
        if r["order"].startswith("Shielded"):
            r["order"] = "Shielded audio pairs, 24 AWG equivalent return, wire and strain relief"
        order.append(r)
    assert not selected
    table("orders.csv", order)
    cost = totals(order)
    path = ROOT / "cost-check.json"
    if save:
        path.write_text(cost)
    assert path.read_text() == cost
    quotes = rows(PRIOR / "quote.csv")
    for r in quotes:
        assert D(r["estimated_nzd"]) == json.loads(cost, parse_float=D)["by_group"][r["group"]]
        r["include"] = r["include"].replace("326x149", "C21 326x149") + dict(
            Assembly=" Include all preterminated XH sets per wires.csv and strain relief.",
            Power=" Include PH sets. No header on W.J4.",
            Audio=" Check 1206L075/16WR and warm resistance.",
        ).get(r["group"], "")
    table("quote.csv", quotes)
    return json.loads(cost)


if __name__ == "__main__":
    print(generate(True))
