"""Check the disconnect timer join and the translated decoupling capacitor."""
from pathlib import Path
import hashlib
import pcbnew as k
from hardware.fabrication.verify_power_pad_joins import physical_partitions
from hardware.fabrication.verify_power_surface_refill import filled_polygons,same_filled_area


def compare(parent, candidate):
    before, groups = physical_partitions(parent)
    opens, current = physical_partitions(candidate)
    reference = "E_C59"
    source = {p.number:p for g in groups for p in g if p.reference==reference}
    assert len(source)==2
    def restore(p):
        if p.reference != reference:
            return p
        old = source[p.number]
        assert p.x==old.x and p.y-old.y==-500000
        assert p._replace(x=old.x, y=old.y)==old
        return old
    restored = {frozenset(restore(p) for p in g) for g in current}
    joined = [next(g for g in groups if any(p.terminal==who for p in g)) for who in ("E_U20:5","E_C65:1")]
    a,b=joined
    assert a!=b and opens==before-1 and restored==((groups-{a,b})|{a|b})
    return dict(parent_opens=before,native_opens=opens,all_other_physical_land_groups_preserved=True,joined_parent_groups=[sorted({p.terminal for p in g}) for g in joined],translated_component=reference,translation_mm=[0,-.5])


def verify(parent,board):
    previous=k.LoadBoard(str(parent.resolve()));candidate=k.LoadBoard(str(board.resolve()));proof=compare(previous,candidate)
    old=filled_polygons(candidate)
    k.ZONE_FILLER(candidate).Fill(candidate.Zones())
    after=filled_polygons(candidate)
    assert old.keys()==after.keys() and all(same_filled_area(g,after[key]) for key,g in old.items())
    assert compare(previous,candidate)==proof
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    return dict(**proof,parent_sha256=sha(parent),board_sha256=sha(board),zone_layers=len(old),independent_refill_matches_saved=True)


if __name__=='__main__':
    import argparse,json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent",type=Path)
    parser.add_argument("board",type=Path)
    args=parser.parse_args()
    print(json.dumps(verify(args.parent,args.board),indent=2))
