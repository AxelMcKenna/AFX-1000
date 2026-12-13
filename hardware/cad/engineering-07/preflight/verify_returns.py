"""Verify the revised ground connections, trace geometry and drill / stencil exposure."""

# ruff: noqa: E402
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import NAMESPACE_URL, uuid5

import pcbnew as pcb
import shapely as sh
from returns import HERE, SITES, SOURCE

sys.path[:0] = [str(HERE.parent / "qualification"), str(HERE.parents[1] / "power_completion")]
import production
from check_feed_corridors import xy
from check_mount_layout import check_fills
from check_supply_planes import fill
from verify_routing import pad_groups, placements, tracks

G = "LINK_AGND"


def check(path):
    for name in ["reload", "refill"]:
        r = json.loads((path.parent / (name + ".json")).read_text())
        assert not any(
            r[k] for k in ("violations", "unconnected_items", "ignored_checks", "schematic_parity")
        )
    old, new = [pcb.LoadBoard(str(p)) for p in [SOURCE, path]]
    assert placements(old) == placements(new) and pad_groups(old) == pad_groups(new)
    a, b = tracks(old), tracks(new)
    layers = [pcb.In1_Cu, pcb.In4_Cu, pcb.In6_Cu]
    planes = {k: fill(new, G, k) for k in layers}
    sites = {}
    for label, pos in SITES.items():
        v = b.pop(str(uuid5(NAMESPACE_URL, "afx1000/s7r/" + label)))
        assert v[0] == G and v[1] == tuple(round(p * 1e6) for p in pos) and v[4:] == (600000, 300000)
        assert all(f.covers(sh.Point(pos)) for f in planes.values())
        if label == "D_J1005.2":
            pin = new.FindFootprintByReference("D_J1005").FindPadByNumber("2")
            assert pin.GetNetname() == "LINK_BCLK" and pin.GetDrillSize().x
            target = sh.Point(xy(pin.GetPosition()))
        else:
            target = min(
                (
                    sh.Point(xy(t.GetPosition()))
                    for t in new.GetTracks()
                    if isinstance(t, pcb.PCB_VIA) and t.GetNetname() == label
                ),
                key=sh.Point(pos).distance,
            )
        gaps = []
        for board in (old, new):
            gaps.append(
                round(
                    min(
                        target.distance(sh.Point(xy(v.GetPosition())))
                        for v in board.GetTracks()
                        if isinstance(v, pcb.PCB_VIA) and v.GetNetname() == G
                    ),
                    4,
                )
            )
        assert gaps[0] > gaps[1] == round(target.distance(sh.Point(pos)), 4)
        sites[label] = dict(
            transition_mm=list(target.coords[0]),
            via_mm=pos,
            nearest_before_mm=gaps[0],
            nearest_after_mm=gaps[1],
        )
    assert a == b
    changes, _ = check_fills(old, new, {})
    assert not any(r["lost"] or r["splits"] for r in changes), [
        r for r in changes if r["lost"] or r["splits"]
    ]
    lengths = {}
    for net in ["LINK_BCLK", "A__DAC_RP", "A__DAC_RN", "A__DAC_LP", "A__DAC_LN"]:
        ts = [t for t in new.GetTracks() if t.GetNetname() == net]
        assert ts, net
        lengths[net] = dict(
            planar_mm=round(sum(t.GetLength() for t in ts if not isinstance(t, pcb.PCB_VIA)) / 1e6, 4),
            vias=sum(isinstance(t, pcb.PCB_VIA) for t in ts),
        )
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        holes = production.verify(path)
        lands = production.screen(path)
        review = work / "land-check.json"
        review.write_text(json.dumps(lands))
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "export",
                "gerbers",
                "--layers",
                "F.Mask,B.Mask,F.Paste,B.Paste",
                "-o",
                tmp + "/",
                path,
            ],
            check=True,
        )
        plots = production.inspect(path, work, review)["plotted_layer_check"]
    baseline = json.loads((HERE.parent / "qualification/production.json").read_text())["signal"]
    assert baseline["contacts"] == lands["contacts"]
    for layer, p in plots.items():
        assert set(p["intersecting_via_uuids"]) == set(baseline["plotted"][layer]["intersecting_via_uuids"])
    return dict(
        parent=sha256(SOURCE.read_bytes()).hexdigest(),
        trial=sha256(path.read_bytes()).hexdigest(),
        refill_and_reload="clear",
        sites=sites,
        planes=[new.GetLayerName(k) for k in layers],
        routes=lengths,
        checked_fills=len(changes),
        changed_fills=[r for r in changes if r["area_delta_mm2"]],
        drills=holes,
        plotted=plots,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Require assertions")
    result = check(Path(sys.argv[1]).resolve() / SOURCE.name)
    (HERE / "returns.json").write_text(json.dumps(result, indent=2) + "\n")
