"""One C19 DIY build, fully populated panel order and a separate power stencil."""

import json
from pathlib import Path

from c11_costs import FX, TAX, D, cents, totals
from c17_design import ROOT as BASE
from c17_design import write
from c18_costs import lots, placements
from verify_c10 import rows

ROOT = Path(__file__).resolve().parent / "c19"


def validate(write_files=False):
    order = lots(False)
    info4 = json.loads(totals(order))
    (insert,) = [r for r in order if r["order"].startswith("100 x 100 mm 4-layer insert")]
    assert insert["paid_qty"] == 1 and insert["basis"] == "allowance" and insert["currency"] == "USD"
    estimate = D("5")
    insert.update(
        order="C19 100 x 100 mm 2-layer 1 oz insert, 5 boards, use 1",
        unit=estimate,
        nzd_incl_gst=cents(estimate * FX * TAX),
        source="https://jlcpcb.com/pcb-fabrication/fr4-pcb",
    )
    info = json.loads(totals(order))
    info.update(four_layer_factory_163_nzd=info4["total"], factory_fitted_per_panel=len(placements(False)[1]))
    template = rows(BASE / "quote.csv")
    changes = {
        "Panel": "Controls, displays, RCA, magnet, hardware, overlay, adhesive and 1 kg spool. Both sensors are on the panel SMT order.",
        "Panel SMT": "Two panels including MPR121QR2 and AS5600-ASOT, minimum buys and extra stock. Confirm sensor and LP5866 allocations.",
        "Panel assembly": "Two of five panels, 163 top placements each. Include factory stencil, setup, feeders, inspection, handling and attrition.",
        "Fabrication": "Five each 326x149 mm panel, C19 100x100 mm insert and 94x58 mm power. All two-layer. Include stackup, tooling and separate 100 mm power stencil.",
    }
    for r in template:
        r["estimated_nzd"] = f"{info['by_group'][r['group']]:.2f}"
        r["include"] = changes.get(r["group"], r["include"].replace("C17", "C19"))
    for name, items in [("orders.csv", order), ("quote.csv", template)]:
        path = ROOT / name
        if write_files:
            write(path, items)
        assert rows(path) == [{k: str(v) for k, v in r.items()} for r in items]
    cost = ROOT / "cost-check.json"
    if write_files:
        cost.write_text(json.dumps(info, indent=2) + "\n")
    assert json.loads(cost.read_text()) == info
    return info


if __name__ == "__main__":
    print(validate(True))
