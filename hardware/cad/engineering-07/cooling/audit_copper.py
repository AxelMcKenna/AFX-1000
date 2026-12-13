"""Inspect the reopened native derivative with pcbnew, including fan and NTC nets."""

import hashlib
import json
import sys
from pathlib import Path

import pcbnew as pcb
import shapely as sh
from design import CAD, REGISTRATION, SPREAD
from power import EXPECTED, HERE, JOINS, NECKS, PCB, POWER, RETURNS, WIDTH

sys.path[:0] = [str(CAD / "power_completion"), str(CAD / "pcb_review_06")]
from check_supply_planes import fill  # noqa: E402
from verify_routing import pad_groups, placements, tracks  # noqa: E402


def read(p):
    return json.loads(p.read_text())


def audit(out):
    for name in ("refill", "reload"):
        report = read(out / (name + ".json"))
        assert all(
            not report[field]
            for field in ("violations", "unconnected_items", "ignored_checks", "schematic_parity")
        )
    assert hashlib.sha256((POWER / PCB).read_bytes()).hexdigest() == EXPECTED
    before = pcb.LoadBoard(str(POWER / PCB))
    after = pcb.LoadBoard(str((out / PCB).resolve()))
    assert placements(before) == placements(after) and pad_groups(before) == pad_groups(after)
    old, new = tracks(before), tracks(after)
    assert new.keys() == old.keys() | set(NECKS)
    assert {k for k in old if old[k] != new[k]} == set(RETURNS)
    for key, neck, join in zip(RETURNS, NECKS, JOINS):
        n, a, b, l, width, drill = old[key]
        assert (n, l, width, drill) == ("PWR_AGND", pcb.F_Cu, 400000, None)
        middle = tuple(round(v * 1e6) for v in join)
        assert new[key] == (n, a, middle, l, int(WIDTH * 1e6), None)
        assert new[neck] == (n, middle, b, l, width, None)
        assert all(5 * (middle[i] - a[i]) == 4 * (b[i] - a[i]) for i in (0, 1))
    center = [178.85, 132.85]
    size = [4.4, 2.0]
    x, y = center
    w, h = size
    e = REGISTRATION + SPREAD
    sweep = sh.box(x - w / 2 - e, y - h / 2 - e, x + w / 2 + e, y + h / 2 + e)
    region = sh.geometry.shape(
        read(CAD / "engineering-06/power/contact-options.json")["options"]["P_U20"]["polygon"]
    )
    assert region.covers(sweep)
    copper = fill(after, "PWR_AGND", pcb.B_Cu)
    tip = sh.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    assert copper.covers(tip)
    caps = []
    gaps = []
    for via in after.GetTracks():
        if not isinstance(via, pcb.PCB_VIA):
            continue
        p = via.GetPosition()
        a, b = p.x / 1e6, p.y / 1e6
        gap = sweep.distance(sh.Point(a, b)) - via.GetDrillValue() / 2e6
        if gap < 0.30:
            assert via.GetNetname() == "PWR_AGND" and via.GetDrillValue() == 300000
            caps.append([a, b])
        else:
            gaps.append(gap)
    assert sorted(caps) == [[179.5, 133.8], [180.5, 133.8]], caps
    pins = {}
    for ref in [
        "F_J202",
        "F_J203",
        "F_J2",
        "F_J3",
        "F_J4",
        "F_U1",
        "F_U15",
        "F_U201",
        "F_U301",
        "P_U20",
        "P_L20",
        "P_R202",
        "P_R203",
    ]:
        fp = after.FindFootprintByReference(ref)
        pins[ref] = [
            fp.GetValue(),
            {p.GetNumber(): p.GetNetname().split("/")[-1] for p in fp.Pads() if p.GetNumber()},
        ]
    for r in ("F_U201", "F_U301"):
        assert pins[r][1]["3"] == pins[r][1]["1"] == "PWR_5V_DIG_SRC"
    assert pins["P_U20"][0] == "TPS543620RPYR"
    result = dict(
        parent=EXPECTED,
        candidate=hashlib.sha256((out / PCB).read_bytes()).hexdigest(),
        return_ids=RETURNS,
        return_width_mm=[0.4, WIDTH],
        center=center,
        size=size,
        capped=sorted(caps),
        uncapped_gap_mm=round(min(gaps), 5),
        nominal_AGND_fill_mm2=round(copper.intersection(tip).area, 5),
        pins=pins,
    )
    (HERE / "copper.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["uncapped_gap_mm"], pins["P_L20"])


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
