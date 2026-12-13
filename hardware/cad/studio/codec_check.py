"""Compare the actual trial layout with the S06 projection and saved return planes."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import pcbnew as pcb
import shapely as sh
from codec_mesh import BOARD, CAD, point
from pcb_review_06.codec import projected_crossings

sys.path.insert(0, str(CAD / "power_completion"))
from check_supply_planes import fill

HERE = Path(__file__).resolve().parent


def review(path):
    trial = json.loads((CAD / "ess9292_trial/review.json").read_text())
    digest = sha256(path.read_bytes()).hexdigest()
    b = pcb.LoadBoard(str(path))
    codec = b.FindFootprintByReference("A_U201")
    assert point(codec.GetPosition()) == (92.0, 72.0) and not codec.IsFlipped()
    original = pcb.LoadBoard(str(CAD / "engineering-06/signal/signal_main.kicad_pcb"))

    def refs(src):
        return sorted(fp.GetReference() for fp in src.GetFootprints() if fp.GetReference() != "A_U201")

    assert refs(original) == refs(b)
    connected = {p.GetNumber(): p.GetNetname() for p in codec.Pads() if p.GetNumber()}
    assert set(connected) == set(trial["schematic_pins"])
    for n, (_, net) in trial["schematic_pins"].items():
        assert connected[n] == net if net else connected[n].startswith("unconnected-(A_U201-")
    report = projected_crossings(b, digest)
    report.pop("actual_package_present")
    report["provisional_footprint"] = str(codec.GetFPID().GetLibItemName())
    ground = {k: fill(b, "LINK_AGND", k) for k in (pcb.In1_Cu, pcb.In4_Cu, pcb.In6_Cu, pcb.B_Cu)}
    reference = {
        pcb.F_Cu: ground[pcb.In1_Cu],
        pcb.In2_Cu: ground[pcb.In1_Cu],
        pcb.In3_Cu: ground[pcb.In4_Cu],
        pcb.In5_Cu: sh.union_all([ground[pcb.In4_Cu], ground[pcb.In6_Cu]]),
        pcb.B_Cu: ground[pcb.In6_Cu],
    }
    body = sh.box(*report["body_bounds_mm"])
    vias = [t for t in b.GetTracks() if isinstance(t, pcb.PCB_VIA)]
    earth = [sh.Point(point(t.GetPosition())) for t in vias if t.GetNetname() == "LINK_AGND"]
    underneath = [t for t in vias if body.contains(sh.Point(point(t.GetPosition())))]
    ep = []
    for via in underneath:
        pos = point(via.GetPosition())
        if via.GetNetname() != "LINK_AGND":
            continue
        ep.append(
            dict(
                xy_mm=list(pos),
                drill_mm=via.GetDrillValue() / 1e6,
                saved_plane_center=[b.GetLayerName(k) for k, g in ground.items() if g.covers(sh.Point(pos))],
            )
        )
    report["ground_vias_under_body"] = sorted(ep, key=lambda v: v["xy_mm"])
    report["other_vias_under_body"] = len(underneath) - len(ep)
    report["source_routes"] = {}
    for pin, ref in [(31, "A_R214"), (32, "A_R215"), (33, "A_R216")]:
        net = connected[str(pin)]
        endpoints = sorted(
            (p.GetParentFootprint().GetReference(), p.GetNumber())
            for p in b.GetPads()
            if p.GetNetname() == net
        )
        assert endpoints == [(ref, "1"), ("A_U201", str(pin))]
        length = 0.0
        outside = 0.0
        transitions = []
        for t in b.GetTracks():
            if t.GetNetname() != net:
                continue
            if isinstance(t, pcb.PCB_VIA):
                v = sh.Point(point(t.GetPosition()))
                transitions.append(round(min(v.distance(g) for g in earth), 4))
            else:
                line = sh.LineString([point(t.GetStart()), point(t.GetEnd())])
                length += line.length
                outside += line.difference(reference[t.GetLayer()]).length
        report["source_routes"][net] = dict(
            pin=pin,
            resistor=ref,
            planar_mm=round(length, 4),
            outside_saved_reference_mm=round(outside, 4),
            nearest_ground_via_mm=sorted(transitions),
        )
    return report


if __name__ == "__main__":
    result = json.dumps(review(BOARD), indent=2) + "\n"
    out = HERE / "codec-review.json"
    if sys.argv[1:] == ["--write"]:
        out.write_text(result)
    elif out.read_text() != result:
        raise SystemExit("Refresh the codec routing review after checking the layout change.")
