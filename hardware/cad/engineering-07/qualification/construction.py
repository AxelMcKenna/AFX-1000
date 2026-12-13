"""Symmetric 1.60 mm stack proposals and DC sensitivity. Dimensions in micrometres."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[1]
sys.path.insert(0, str(CAD / "power_completion"))
from check_feed_corridors import pad_shape, xy  # noqa: E402
from check_local_feed import NET, solve  # noqa: E402
from check_supply_planes import fill  # noqa: E402
from check_supply_revision import ANALOG  # noqa: E402


def stack(copper, dielectric):
    assert len(copper) == len(dielectric) + 1 and copper == copper[::-1] and dielectric == dielectric[::-1]
    assert sum(copper) + sum(dielectric) == 1600
    centers = [
        round((sum(copper[:i]) + sum(dielectric[:i]) + (t - copper[0]) / 2) / 1000, 6)
        for i, t in enumerate(copper)
    ]
    return dict(copper_um=copper, dielectric_um=dielectric, center_depths_from_front_center_mm=centers)


def model(board, key, net, data, design, *, cases=None):
    spec = data[key]
    window = sh.box(*spec["window_mm"])
    inner = [pcb.In4_Cu, pcb.In5_Cu]
    if key == "analog":
        sites = [tuple(p) for p in spec["transfer_vias_mm"]]
    else:
        banks = json.loads((HERE.parent / "local23.json").read_text())
        sites = [tuple(p) for p in banks["src"] + banks["sink"]] + [(175.5, 122.6), (176.5, 122.6)]
        inner.append(pcb.In6_Cu)
    pads = []
    for name in spec["terminals"]:
        ref, num = name.split(".")
        p = board.FindFootprintByReference(ref).FindPadByNumber(num)
        assert p.GetNetname() == net
        pads.append(pad_shape(p))
    layers = [pcb.F_Cu] + inner
    available = {
        xy(t.GetPosition())
        for t in board.GetTracks()
        if isinstance(t, pcb.PCB_VIA)
        and t.GetNetname() == net
        and t.GetDrillValue() == 300000
        and t.GetViaType() == pcb.VIATYPE_THROUGH
        and all(t.GetWidth(l) == 600000 for l in layers)
    }
    assert set(sites) <= available
    shapes = []
    for layer in layers:
        sheet = fill(board, net, layer).intersection(window)
        extras = pads if layer == pcb.F_Cu else []
        shapes.append(sh.union_all([sheet, *extras, *(sh.Point(s).buffer(0.30) for s in sites)]))
    depths = design["center_depths_from_front_center_mm"][4 : 4 + len(inner)]
    rows = []
    default_cases = [
        (0.075, 35, 35, 25),
        (0.075, 70, 70, 25),
        (0.075, 70, 70, 35),
        (0.075, 70, 70, 40),
        (0.05, 70, 70, 40),
        (0.075, 63, 63, 35),
    ]
    for pitch, outer, inner_um, wall in default_cases if cases is None else cases:
        r = solve(
            shapes,
            pads,
            sites,
            pitch,
            wall,
            depths,
            outer,
            inner_um,
            window=window,
            trace_rho=18.0,
            barrel_rho=20.0,
            alpha=0.0041,
        )
        print(net, r, flush=True)
        rows.append(r)
    return rows


if __name__ == "__main__":
    path = CAD / "p06_contact_trial/power/power_protection.kicad_pcb"
    digest = sha256(path.read_bytes()).hexdigest()
    board = pcb.LoadBoard(str(path))
    feeds = json.loads((HERE.parent / "feeds.json").read_text())
    assert all(row["board_sha256"] == digest for row in feeds.values())
    power = stack([70, 35, 35, 70, 70, 70, 70, 35, 35, 70], [110, 120, 120, 110, 120, 110, 120, 120, 110])
    signal = stack([35] * 8, [110, 220, 210, 240, 210, 220, 110])
    result = dict(
        power_sha256=digest,
        power=power,
        signal=signal,
        analog=model(board, "analog", ANALOG, feeds, power),
        digital=model(board, "digital", NET, feeds, power),
    )
    (HERE / "construction.json").write_text(json.dumps(result, indent=2) + "\n")
