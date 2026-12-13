"""Native T4 copper, OUTS topology, bypass domains and plotted mask/paste."""
# ruff: noqa: E402

import json
import sys
from math import dist
from pathlib import Path
from tempfile import TemporaryDirectory

COOLING = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(COOLING / "windows"), str(COOLING.parents[1] / "power_completion")]

import audit
import pcbnew as pcb
import shapely as sh
from check_feed_corridors import pad_shape, xy
from check_kelvin import ANALOG, inspect
from check_mount_layout import check_fills
from check_supply_planes import fill
from project import ID, ROOT, SITE, board
from verify_routing import pad_groups, placements, tracks


def domains(b):
    result = {}
    for ref, rail in [("N_U19", "N19"), ("N_U24", "N12")]:
        ic = b.FindFootprintByReference(ref)
        assert ic.GetValue() == "ISO7721FDR"
        nets = {p.GetNumber(): p.GetNetname() for p in ic.Pads()}
        expected = {
            "1": f"/N_negative_startup_protection/{rail}_INTVCC",
            "4": f"PWR_{rail}_SOURCE",
            "8": "PWR_NF_RAW5",
            "5": "PWR_AGND",
        }
        assert all(nets[k] == v for k, v in expected.items())
        pairs = []
        for power, ret in [("1", "4"), ("8", "5")]:
            caps = []
            for part in b.GetFootprints():
                if not part.GetReference().startswith("N_C") or not part.GetValue().startswith("100nF"):
                    continue
                pads = {p.GetNetname(): xy(p.GetPosition()) for p in part.Pads()}
                if set(pads) == {nets[power], nets[ret]}:
                    distances = [
                        dist(xy(ic.FindPadByNumber(pin).GetPosition()), pads[nets[pin]])
                        for pin in (power, ret)
                    ]
                    caps.append((sum(distances), part.GetReference(), [round(d, 3) for d in distances]))
            _, cap, distance = min(caps)
            pairs.append(dict(pins=[power, ret], nearest_100nF=cap, pad_distances_mm=distance))
        result[ref] = dict(nets=expected, pairs=pairs)
    return result


def check(project):
    path = project / board.PCB
    old = pcb.LoadBoard(str((board.BASE / board.PCB).resolve()))
    new = pcb.LoadBoard(str(path.resolve()))
    assert placements(old) == placements(new) and pad_groups(old) == pad_groups(new)
    a, b = tracks(old), tracks(new)
    via = b.pop(ID)
    assert (
        a == b
        and via[0] == ANALOG
        and via[1] == tuple(round(v * 1e6) for v in SITE)
        and via[4:] == (600000, 300000)
    )
    pad = new.FindFootprintByReference("P_C254").FindPadByNumber("1")
    site = sh.Point(SITE)
    assert pad.GetNetname() == ANALOG and pad.IsOnLayer(pcb.B_Cu) and pad_shape(pad).covers(site.buffer(0.30))
    assert all(fill(new, ANALOG, l).covers(site) for l in [pcb.F_Cu, pcb.In4_Cu, pcb.In5_Cu])
    kelvin = inspect(new)
    print("Sense", kelvin, flush=True)
    refs = domains(new)
    print("Domains", refs, flush=True)
    changes, _ = check_fills(old, new, {})
    assert not any(r["lost"] or r["splits"] for r in changes), [
        r for r in changes if r["lost"] or r["splits"]
    ]
    agnd = fill(new, "PWR_AGND", pcb.B_Cu)
    for bounds in board.WINDOWS.values():
        assert agnd.covers(sh.box(*bounds).buffer(audit.EDGE, join_style="mitre"))
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        base = work / "power"
        base.mkdir()
        (base / board.PCB).write_text(board.layout())
        for name in ["power_protection.kicad_pro", "power_protection.kicad_dru"]:
            (base / name).write_bytes((board.BASE / name).read_bytes())
        audit.export(base, work / "before")
        audit.export(project, work / "after")
        for suffix in ["gtp", "gbp", "gts", "gbs"]:

            def plot(side):
                return audit.normalized(next((work / side).glob("*." + suffix)))

            assert plot("before") == plot("after"), suffix
    return dict(
        board_sha256=board.digest(path),
        new_via=ID,
        xy_mm=SITE,
        pad="P_C254.1",
        via_land_to_pad_edge_mm=round(site.distance(pad_shape(pad).boundary) - 0.30, 4),
        kelvin=kelvin,
        reference_domains=refs,
        checked_fills=len(changes),
        changed_fills=[r for r in changes if r["area_delta_mm2"]],
        unchanged_plots=["F.Mask", "B.Mask", "F.Paste", "B.Paste"],
    )


if __name__ == "__main__":
    result = check(Path(sys.argv[1]))
    (ROOT / "inspection.json").write_text(json.dumps(result, indent=2) + "\n")
