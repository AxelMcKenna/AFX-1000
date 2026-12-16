"""Static and dynamic checks of an unrouted C52 power gate option."""

import argparse
import csv
import io
import itertools
import json
from decimal import Decimal
from pathlib import Path

if __package__:
    from .transient import fast_sweep, sweep
else:
    from transient import fast_sweep, sweep

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def corners(tolerance, selected=False, *, nominal=130, legs=0.002, extra_mV=0, added_uA=0, box=(4.57, 5.1)):
    # V, mA and kOhm. Each input current is positive into its pin.
    def ends(x, t=legs):
        return (x * (1 - t), x * (1 + t))

    added = added_uA / 1000
    rows = []
    for a, b, f, d, p, v, i, j, low in itertools.product(
        (128.05, 130.0) if selected else ends(nominal, tolerance),
        ends(499),
        ends(309),
        ends(309),
        ends(68.1, 0.015),
        (2.48175 - extra_mV / 1000, 2.51825 + extra_mV / 1000),
        (-0.00005, 0.00005),
        (-0.012 - added, 0.012 + added),
        (0, 0.175),
    ):
        # At transition the non-inverting input equals effective reference v.
        x = v * (1 + a / b + a / f) + a * i
        up = x - low * a / f
        z = 1 / (1 / f + 1 / d + 1 / p)
        down = (x - a / f * z * (v / f - j)) / (1 + a / f * z / p)
        gate = z * (down / p + v / f - j)
        assert abs((v - down) / a + v / b + (v - gate) / f + i) < 1e-12
        assert abs((gate - down) / p + gate / d + (gate - v) / f + j) < 1e-12
        # U11 sinks at full rail, U18 off. Budget an additional 1 uA injection.
        sense = (5.5 / a - i) / (1 / a + 1 / b + 1 / f)
        cut = 5.5 / p + sense / f + 0.001 + added
        # Upper bound independent of how far SENSE decays during override.
        hard = 5.5 / p + 5.51 / f + 0.001 + added
        # Bound charge on the sense node before KILL. With VANA <=5.5 and
        # worst positive injection, both node derivatives point inward at
        # the upper faces of the box. Static resistors only, no pickup.
        sense_max, en_max = box
        margin_s = (sense_max - 5.5) / a + sense_max / b + (sense_max - en_max) / f - 0.00005
        margin_e = (en_max - 5.5) / p + en_max / d + (en_max - sense_max) / f - 0.012 - added
        assert margin_s > 0 and margin_e > 0
        bounded = 5.5 / p + sense_max / f + 0.001 + added
        assert up > 4.05 and up < 4.3 and down < 3.4 and gate > 1.2 and bounded < 0.1
        rows.append(
            dict(
                rise_V=up,
                reset_V=down,
                high_at_reset_V=gate,
                hold_uA=1000 * cut,
                loose_uA=1000 * hard,
                resistive_uA=1000 * bounded,
                sense_box_margin_nA=margin_s * 1e6,
                en_box_margin_nA=margin_e * 1e6,
            )
        )
    assert len(rows) == 512
    return {k: [round(op(row[k] for row in rows), 6) for op in (min, max)] for k in rows[0]}


def components():
    items = json.loads((ROOT / "power/components.json").read_text())
    nets = {p["ref"]: [pin["net"] for pin in p["pins"]] for p in items}
    assert nets["U17"] == ["BAD_N", "GND", "I_TRIP", "I_AVG", "PROTECTED"]
    assert nets["U11"][3] == "REG_EN" and nets["U4"][5] == "REG_EN"
    assert nets["R30"] == ["VANA", "REG_EN"] and "REF25" in nets["U10"]
    with (ROOT / "estimate.csv").open() as f:
        cart = list(csv.DictReader(f))
    prices = {ref: r for r in cart for ref in r["placements"].split()}
    changes = [
        ("U18", "W.U17", "TLV9021DCKR", "REG_EN GND START_SENSE REF25 PROTECTED"),
        ("C39", "W.C37", "CC0805KRX7R9BB104", "PROTECTED GND"),
        ("R43", "W.R10", "0805W8F1303T5E", "VANA START_SENSE"),
        ("R44", "A.R68", "TD03G4993BT", "START_SENSE GND"),
        ("R45", "A.R53", "RT0603BRD07309KL", "REG_EN START_SENSE"),
        ("R46", "A.R53", "RT0603BRD07309KL", "REG_EN GND"),
    ]
    parts = []
    for ref, example, mpn, pins in changes:
        assert ref not in nets and mpn == prices[example]["order"]
        line = prices[example]
        additions = sum(r[2] == mpn for r in changes)
        qty = int(line["paid_qty"])
        count = len(line["placements"].split())
        assert count + additions <= qty + (ref == "U18")
        parts.append(
            dict(
                proposal=ref,
                mpn=mpn,
                share_with=example,
                pin_order=pins,
                present_qty=qty,
                needed=count + additions,
            )
        )
    unit = prices["W.U17"]
    assert unit["currency"] == "USD" and unit["unit"] == "1.384" and unit["paid_qty"] == "1"
    total = sum(Decimal(r["nzd_incl_gst"]) for r in cart)
    adjusted = (Decimal(unit["unit"]) * 2 * Decimal("1.856944") * Decimal("1.15")).quantize(Decimal(".01"))
    new = total - Decimal(unit["nzd_incl_gst"]) + adjusted
    assert str(total) == "797.79" and str(new) == "800.74"
    return parts, str(new)


def table(rows):
    file = io.StringIO()
    w = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return file.getvalue()


def analyze(rows):
    assert len(rows) == 16
    pairs = list(zip(rows[::2], rows[1::2], strict=True))
    for lo, hi in pairs:
        assert lo["step_ns"] == 100 and hi["step_ns"] == 25
        assert all(lo[k] == hi[k] for k in ("corner", "enable_pF", "leak_uA"))
        for r in (lo, hi):
            assert 4.05 < r["on_STAR_V"] < 4.30 and r["off_STAR_V"] < 3.4
            assert r["held_mV"] < 100 and r["held_uA"] < 100
            assert not any(v for k, v in r.items() if k.endswith("_recross"))
            assert min(v for k, v in r.items() if k.endswith("_en_V")) > 1.2
    keys = [
        "on_STAR_V",
        "on_VANA_V",
        "off_STAR_V",
        "off_VANA_V",
        "held_mV",
        "held_uA",
        "override_ns",
        "rearm_us",
    ]
    return dict(
        fixtures=len(rows) * 4,
        envelope={k: [min(r[k] for r in rows), max(r[k] for r in rows)] for k in keys},
        step_delta={k: round(max(abs(a[k] - b[k]) for a, b in pairs), 6) for k in keys},
        sag_min_after_50us_V=min(v for r in rows for k, v in r.items() if k.endswith("_en_V")),
        sag_min_vana_V=min(v for r in rows for k, v in r.items() if k.endswith("_vana_V")),
    )


def build(rows, fast):
    assert len(fast) == 24
    margin = {
        part: min(r["margin_mV"] for r in fast if r["selection"] == part)
        for part in ("standard", "centered", "selected")
    }
    assert margin["standard"] < 0 and 0 < margin["centered"] < 1 and margin["selected"] > 10
    parts, estimate = components()
    report = dict(
        scope="Unrouted option. No fabrication or powered use.",
        estimated_NZD=estimate,
        static=corners(0.015),
        centered_R43=corners(0.0075),
        selected_R43=corners(0.015, True),
        fast_margin_mV=margin,
        spice=analyze(rows),
    )
    return {
        "parts.csv": table(parts),
        "transients.csv": table(rows),
        "fast.csv": table(fast),
        "results.json": json.dumps(report, indent=2) + "\n",
    }


def main(spice, save):
    def read(name):
        with (HERE / name).open() as stream:
            return [
                {
                    k: s if k in ("corner", "selection") else float(s) if "." in s else int(s)
                    for k, s in row.items()
                }
                for row in csv.DictReader(stream)
            ]

    rows = sweep() if spice else read("transients.csv")
    fast = fast_sweep() if spice else read("fast.csv")
    for name, data in build(rows, fast).items():
        if save:
            (HERE / name).write_text(data)
        assert (HERE / name).read_text() == data, name
    print("C52 candidate gate records matched.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--save", action="store_true")
    args = p.parse_args()
    if not __debug__ or (args.save and not args.spice):
        p.error("Enable assertions and use --spice when saving.")
    main(**vars(args))
