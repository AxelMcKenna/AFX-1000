"""One-unit order and full C33 reference reconciliation against a frozen distributor snapshot."""

import json
import re
from collections import Counter

from c22_build import FX, TAX, D, cents, estimate, rows, write
from c33_design import ROOT

BASE = ROOT.parent
BEFORE = BASE / "c32"
LCSC = "https://www.lcsc.com/product-detail/"


def passive(part, lot):
    footprint = part["Footprint"]
    spec = part["Part_or_value"]
    qty = spec.split()[0]
    if footprint.startswith(("Resistor_SMD:", "Capacitor_SMD:")):
        assert footprint.split("_")[2] == lot["package"], lot
    if footprint.startswith("Capacitor_THT:"):
        dia, pitch = re.search(r"D([\d.]+)mm_P([\d.]+)mm", footprint).groups()
        assert float(pitch) == float(lot["pitch"].removesuffix("mm"))
        assert float(dia) == float(re.search(r"D([\d.]+)x", lot["package"])[1])
    shunt = footprint == "RMX_C12:WSL0805_40m"
    if shunt:
        assert lot["sku"] == "C4203251" and lot["model"] == "WSL0805R0400FEA"
        assert lot["package"] == "0805" and lot["power"] == "125mW" and lot["tempco"] == "±75ppm/°C"
    if shunt or footprint.startswith("Resistor"):

        def ohms(text):
            value, scale = re.fullmatch(r"([\d.]+)([RkM]?)Ω?", text).groups()
            return D(value) * {"": 1, "R": 1, "k": 1000, "M": 1000000}[scale]

        assert ohms(qty) == ohms(lot["value"]), lot
        if "0.1%" in spec:
            assert float(lot["tempco"].split("ppm")[0].lstrip("±")) <= 25, lot
        if "0.25W" in spec:
            assert lot["power"] == "250mW"
        if "1.5W" in spec:
            assert lot["power"] == "1.5W" and lot["model"].endswith("HP")
    elif footprint.startswith("Capacitor"):
        assert qty.rstrip("F") == lot["value"].rstrip("F"), lot
        for material in ("X7R", "X5R", "C0G"):
            if material in spec:
                assert material == lot["tempco"], lot
        if m := re.search(r"(\d+)V", spec):
            assert float(m[1]) <= float(lot["voltage"].rstrip("V")), lot
    else:
        return False
    if m := re.search(r"([\d.]+)%", spec):
        assert float(lot["tolerance"].strip("±%")) <= float(m[1]), lot
    return True


def model_matches(ref, part, lot):
    """Package, voltage and shipment suffixes that are absent from the schematic label."""
    variants = {
        "A.F1": "1206L075/16WR",
        "A.K1": "G5V-2-H1 DC5" if part["Part_or_value"] == "G5V-2-H1 DC5" else "G5V-2-DC5",
        "A.K2": "G6K-2F-Y DC5 BY OMZ/C",
        "A.K3": "G6K-2F-Y DC5 BY OMZ/C",
        "A.D1": "SMAJ12A",
        "A.D2": "SS16-E3/61T",
        "A.U22": "74LVC2G08DP,125",
        "A.U23": "74LVC1G08GV,125",
        "A.U24": "74LVC74APW,118",
        "P.S30": "SS12D07VG4 087",
        "P.S31": "SS12D07VG4 087",
        "W.J3": "B2B-PH-K-S(LF)(SN)",
        "W.J24": "B3B-PH-K-S(LF)(SN)",
    }
    model = variants.get(ref, part["Part_or_value"])
    if ref.startswith("P.J"):
        model = f"B{ref[-1]}B-XH-A(LF)(SN)"
        assert model.split("(")[0] in part["Footprint"]
    if ref.startswith("A.J"):
        model = "2.54-1*40P"
        assert "P2.54mm" in part["Footprint"]
    if ref in ("A.Q1", "A.Q2", "A.D1"):
        assert lot["maker"] == ("Littelfuse" if ref == "A.D1" else "AOS")
    assert lot["model"] == model, (ref, model, lot)


def nz_cut_tape(root, parts, by_ref, order):
    """NZD list prices exclude GST. NZD order lines include GST. Mouser and element14 parcels."""
    required = {
        "W.J1": "USB4125-GF-A-0190",
        "W.R6": "CRCW25128R20FKEGHP",
        "W.R14": "RT0805BRD0793K1L",
        "A.D24": "STPS2L40AF",
    }
    checked = 0
    for lot in rows(root / "distributor.csv"):
        key = lot["placements"]
        assert key not in by_ref and required.pop(key) == lot["model"]
        if key == "W.J1":
            assert (
                lot["sku"] == "3777661"
                and lot["url"].startswith("https://nz.element14.com/")
                and lot["url"].endswith("/3777661")
            )
            assert parts[key]["Footprint"] == "RMX_C12:USB4125_GF_A_0190_HandShell"
        else:
            assert lot["sku"].split("-", 1)[1] in lot["model"]
            assert (
                lot["url"].startswith("https://nz.mouser.com/en/ProductDetail/")
                and lot["model"] in lot["url"]
            )
        assert int(lot["minimum_qty"]) == int(lot["buy_qty"]) == 1 <= int(lot["stock_seen"])
        if key == "W.J1":
            model_matches(key, parts[key], lot)
        elif key == "A.D24":
            model_matches(key, parts[key], lot)
            assert parts[key]["Footprint"] == "RMX_C13:STPS2L40AF" and lot["package"] == "SMA Flat"
        else:
            assert passive(parts[key], lot)
            checked += 1
        by_ref[key] = lot
        price = cents(cents(D(lot["nzd_unit_ex_gst"])) * TAX)
        assert price > 0
        order.append(
            dict(
                group="Power" if key.startswith("W.") else "Audio",
                order=lot["model"],
                paid_qty=1,
                currency="NZD",
                unit=price,
                basis="list",
                nzd_incl_gst=price,
                source=lot["url"],
                placements=key,
            )
        )
    assert not required and checked == 2
    order.append(
        dict(
            group="Delivery",
            order="Mouser NZ cut tape parcel",
            paid_qty=1,
            currency="NZD",
            unit="30.00",
            basis="allowance",
            nzd_incl_gst=D("30.00"),
            source="",
            placements="",
        )
    )
    freight = cents(D("26") * TAX)
    order.append(
        dict(
            group="Delivery",
            order="element14 NZ standard delivery for W.J1",
            paid_qty=1,
            currency="NZD",
            unit=freight,
            basis="allowance",
            nzd_incl_gst=freight,
            source="https://nz.element14.com/help/delivery-information",
            placements="",
        )
    )
    return checked


def generate(save=False, *, root=ROOT, buffered=False, monitor=None, power_revision="C35", inline_sku=None):
    def table(name, records):
        if save:
            write(root / name, records)
        assert rows(root / name) == [{k: str(v) for k, v in r.items()} for r in records], name

    h1 = power_revision == "C37"
    power_label = "C37D S2" if h1 else power_revision
    insert_revision = "C37" if h1 else "C34"
    parts = {
        label + "." + p["Reference"]: p
        for label, folder in (
            ("A", (root / "audio" if h1 else "c34/audio") if buffered else "c32/audio"),
            ("W", root / "power" if monitor else "c33/power"),
            ("P", "c21/controller"),
        )
        for p in rows(BASE / folder / "bom.csv")
    }
    shop = {"W." + r["ref"] for r in rows((root if monitor else ROOT) / "service.csv")}
    old = rows(BEFORE / "orders.csv")
    lots = rows(root / "sourcing.csv")
    assert len({l["sku"] for l in lots}) == len(lots) == (109 if inline_sku else 106)
    by_ref = {}
    if h1:
        (relay,) = [r for r in old if r["placements"] == "A.K1"]
        assert relay["source"] == LCSC + "C27269.html"
        old.remove(relay)
        (jack,) = [r for r in old if r["placements"] == "W.J1"]
        assert jack["source"] == LCSC + "C3151650.html"
        old.remove(jack)
    prior = {r["source"]: r for r in old if r["source"].startswith(LCSC)}
    assert prior.keys() <= {l["url"] for l in lots}
    order = []
    checked = 0
    for lot in lots:
        sku = lot["sku"]
        assert lot["url"] == LCSC + sku + ".html"
        refs = lot["placements"].split()
        inline = inline_sku and sku == inline_sku
        if inline:
            assert not refs and monitor and lot["url"] not in prior
        assert refs or inline or (sku == "C18080" and lot["model"] == "AV-5")
        assert D(lot["usd_unit"]) > 0
        count = int(lot["buy_qty"])
        assert int(lot["minimum_qty"]) <= count <= int(lot["stock_seen"])
        if sku == "C2337":
            assert lot["model"] == "2.54-1*40P" and count * 40 >= 25 + 40
        else:
            assert len(refs) <= count, lot
        for key in refs:
            assert key not in by_ref
            by_ref[key] = lot
            if passive(parts[key], lot):
                checked += 1
            else:
                model_matches(key, parts[key], lot)
        before = prior.get(lot["url"])
        if before:
            assert set(before["placements"].split()) <= set(refs)
            assert count >= int(before["paid_qty"])
            group = before["group"]
            item = before["order"]
        else:
            group = "Audio" if refs and refs[0].startswith("A.") else "Power"
            item = lot["model"] + (" inline at P.J4 pins 3 (+) and 4 (-)" if inline else "")
        order.append(
            dict(
                group=group,
                order=item,
                paid_qty=count,
                currency="USD",
                unit=lot["usd_unit"],
                basis="list",
                nzd_incl_gst=cents(FX * TAX * D(lot["usd_unit"]) * count),
                source=lot["url"],
                placements=lot["placements"],
            )
        )
    if h1:
        checked += nz_cut_tape(root, parts, by_ref, order)
    assert by_ref["W.U5"]["model"] == "LTC6994IS6-1#WTRMPBF"
    assert by_ref["W.U2"]["model"] + "-1" == by_ref["W.U15"]["model"] == "TPS2553DBVR-1"
    assert by_ref["A.U21"]["model"] == "TPS3435AFACADDFRQ1"
    assert by_ref["A.C434"]["buy_qty"] == "10"
    for r in old:
        if r["source"] in prior or r["order"] == "Timer cut tape parcel":
            continue
        refs = r["placements"].split()
        rest = [k for k in refs if k not in by_ref or r["group"] == "Panel SMT"]
        if refs and not rest:
            continue
        if rest != refs:
            r["order"] = {
                ("W.R6",): "CRCW25128R20FKEGHP pulse-rated lot",
                ("W.R14",): "93.1k 0805 0.1% 25ppm lot for U7",
                ("A.D24",): "STPS2L40AF lot, confirm exact suffix",
            }[tuple(rest)]
            r["placements"] = " ".join(rest)
            assert r["basis"] == "allowance"
        r["order"] = r["order"].replace("C29 94", "C33 94").replace("W.U13-U15", "W.U13-U14")
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        if buffered:
            r["order"] = (
                r["order"]
                .replace("C32 100 x", f"{insert_revision} 100 x")
                .replace("and A.U35", "and A.U35/A.U38")
            )
            if r["placements"] == "A.U35":
                assert (
                    r["order"] == "SN74LVC1G17DBVR" and parts["A.U38"]["Part_or_value"] == "SN74AUP1G17DBVR"
                )
                order.append(
                    dict(
                        r,
                        order="SN74AUP1G17DBVR",
                        placements="A.U38",
                        paid_qty=1,
                        unit="0.119",
                        source="https://www.ti.com/product/SN74AUP1G17/part-details/SN74AUP1G17DBVR",
                        nzd_incl_gst=cents(FX * TAX * D("0.119")),
                    )
                )
        order.append(r)
    if monitor:
        assert buffered
        if inline_sku:
            assert {inline_sku, by_ref["W.C7"]["sku"], by_ref["W.C8"]["sku"]} <= {l["sku"] for l in lots}
            assert sum("inline" in r["order"] for r in order) == 1
            assert not any("47u 10V, 220u" in r["order"] for r in order)
        order.extend(monitor)
        for row in order:
            row["order"] = (
                row["order"]
                .replace("C33 94 x", f"{power_label} 94 x")
                .replace("W.U13-U14 and A.U35", "W.U13-U14, W.U16-U17 and A.U35")
            )
    order.sort(key=lambda r: r["group"])
    paid = {k: r for r in order for k in r["placements"].split()}
    assert (
        len(parts)
        == len(paid)
        == sum(len(r["placements"].split()) for r in order)
        == (440 if monitor else 431 if buffered else 427)
    )
    manifest = []
    for key, p in parts.items():
        r = paid[key]
        lot = by_ref.get(key, {})
        task = "Owner"
        if key in shop:
            task = "Power service"
        if r["group"] == "Panel SMT":
            task = "Panel factory"
        if key.startswith("P.E"):
            task = "Copper only"
        if key == "W.J4":
            task = "Direct tails"
        if key.startswith("A.J"):
            task = "Insert tails"
        manifest.append(
            dict(
                ref=key,
                operation=task,
                design=p["Part_or_value"],
                footprint=p["Footprint"],
                lot=lot.get("sku", r["source"].split("/")[-1] if task == "Panel factory" else ""),
                item=lot.get("model", r["order"]),
                group=r["group"],
                basis=r["basis"],
                source=r["source"],
            )
        )
    assert Counter(m["operation"] for m in manifest) == {
        "Owner": 159 if buffered else 155,
        "Power service": 100 if monitor else 91,
        "Panel factory": 163,
        "Copper only": 8,
        "Direct tails": 1,
        "Insert tails": 9,
    }
    factory = {
        "P." + ref: (r["LCSC Part #"], r["Comment"])
        for r in rows(BASE / "c21/controller/assembly-bom.csv")
        for ref in r["Designator"].split(",")
    }
    assert factory == {
        r["ref"]: (r["lot"], r["item"]) for r in manifest if r["operation"] == "Panel factory"
    }
    table("manifest.csv", manifest)
    table("orders.csv", order)
    cost = estimate(order)
    if save:
        (root / "cost-check.json").write_text(cost)
    assert (root / "cost-check.json").read_text() == cost
    info = json.loads(cost)
    q = rows(BEFORE / "quote.csv")
    for r in q:
        r["estimated_nzd"] = f"{info['by_group'][r['group']]:.2f}"
        r["include"] = (
            r["include"]
            .replace("C29", "C33")
            .replace(
                "Verify both new parcels",
                "Verify TI, loose components, factory, local and any additional parcels",
            )
            .replace("U5 LTC6994IS6-1,", "U5 LTC6994IS6-1#WTRMPBF,")
        )
        if r["group"] == "Audio":
            r["include"] = (
                r["include"].split("Include the shared")[0]
                + "Use manifest.csv for shared W lots. Include leakage screening and spares."
            )
        if r["group"] == "Power":
            r["include"] += (
                " Confirm W.R22 12.6k, R23 11.3k and the unpriced R6, R14, C7/C8 and inline capacitor lots."
            )
        if buffered:
            r["include"] = (
                r["include"]
                .replace("136 C32", f"140 {insert_revision}")
                .replace("C32 100x", f"{insert_revision} 100x")
                .replace("at U35,", "at U35 and SN74AUP1G17DBVR at U38,")
            )
            if r["group"] == "Audio":
                r["include"] += " Confirm R73 and C36 from the R55 and C22 lots respectively."
        if h1 and r["group"] == "Audio":
            r["include"] += " Require G5V-2-H1 DC5 at K1. Verify 166.7 ohm winding."
        if monitor:
            r["include"] = (
                r["include"]
                .replace("C33 94x", f"{power_label} 94x")
                .replace("C33 power", f"{power_label} power")
            )
            if r["group"] == "Power":
                if inline_sku:
                    r["include"] = r["include"].replace(
                        "R6, R14, C7/C8 and inline capacitor lots.",
                        f"R6 and R14. Verify {by_ref['W.C7']['sku']} and {by_ref['W.C8']['sku']} on W "
                        f"and {inline_sku} on the P.J4 cable. Include insulated taps and strain relief.",
                    )
                r["include"] += (
                    f" Confirm U16 and U17 order codes and R39 {paid['W.R39']['order']} minimum and freight."
                )
            if r["group"] == "Board service":
                if h1:
                    r["include"] = (
                        r["include"]
                        .replace("91 W placements", "100 W placements")
                        .replace(
                            "through U15 orientation.",
                            "through U17 orientation. Quote four-wire measurements and screening separately.",
                        )
                    )
                    assert "100 W placements" in r["include"] and "91 W" not in r["include"]
                else:
                    r["include"] += (
                        " Quote 100 W placements, four-wire measurements and screening separately."
                    )
        if h1:
            if r["group"] == "Power":
                r["include"] += (
                    " Use USB4125-GF-A-0190 and S2 stencil at J1. Screen W.R39 installed at 39.40 to 40.90 mOhm. Use R40 309k, R41 6.19k and R42 8.45k at 0.1%."
                )
            r["include"] = (
                r["include"]
                .replace("and the unpriced R6 and R14.", "and the Mouser cut tape for R6 and R14.")
                .replace("TI, loose components", "TI, Mouser, element14, loose components")
            )
    table("quote.csv", q)
    return dict(
        estimated_nzd=info["total"],
        allowances_nzd=info["allowances"],
        loose_lots=len(lots) + (4 if h1 else 0),
        loose_refs=len(by_ref),
        passives_checked=checked,
        manifest=len(manifest),
    )


if __name__ == "__main__":
    print(generate(True))
