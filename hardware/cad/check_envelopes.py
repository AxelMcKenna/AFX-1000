"""Move the unapproved r125 component boxes into the new PCB coordinates.

Run with the review folder, power PCB and signal PCB as arguments after the
project's pcb_freshness comparison. The output is an unselected fit screen.
It does not supersede the housing registry or represent supplier geometry.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import STRtree, box, union_all
from shapely.affinity import rotate, scale, translate

from check_pair_outline import shape


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def transport(bounds, before, after):
    x, y, angle, side = before
    u, v, target, new_side = after
    relative = rotate(translate(box(*bounds), -x, -y), angle, origin=(0, 0))
    if side != new_side:
        # Retain a conservative envelope for an asymmetric part after a flip.
        relative = union_all([scale(relative, xfact=-1, origin=(0, 0)),
                              scale(relative, yfact=-1, origin=(0, 0))])
    return translate(rotate(relative, -target, origin=(0, 0)), u, v)


def moved_boxes(folder, power, signal):
    fresh = json.loads((folder / 'mechanical-freshness.json').read_text())
    root = Path(__file__).resolve().parents[2]
    path = root / fresh['mechanical_capture']
    if fresh['errors'] or digest(path) != fresh['source_sha256'][fresh['mechanical_capture']]:
        raise ValueError('Invalid source geometry')
    capture = json.loads(path.read_text())
    z = {b['id']: b['z'] for b in capture['boards']}
    result = {}
    counts = Counter()
    review = set()
    shifts = {}
    courts = {}
    libraries = {}
    for name, pcb_path in [('power', power), ('signal', signal)]:
        if digest(pcb_path) != fresh['source_sha256'][fresh['selected_pcbs'][name]]:
            raise ValueError('Recompute the assembly comparison')
        board = pcb.LoadBoard(str(pcb_path.resolve()))
        for item in fresh['boards'][name]['differences']:
            if item['field'] in ('library', 'properties', 'physical'):
                review.add(item['ref'])
            elif item['field'] == 'pose':
                shifts[item['ref']] = (item['before'], item['after'])
            else:
                raise ValueError('Review structural or inventory differences')
        for part in board.GetFootprints():
            ref = part.GetReference()
            side = pcb.B_CrtYd if part.GetLayer() == pcb.B_Cu else pcb.F_CrtYd
            courtyard = part.GetCourtyard(side)
            if courtyard.OutlineCount():
                courts[ref] = shape(courtyard)
                libraries[ref] = str(part.GetFPID().GetLibItemName())
            if ref not in shifts:
                continue
            old, now = shifts[ref]
            if part.GetLayerName() != now[3] or tuple(part.GetPosition()) != tuple(
                    round(x * 1e6) for x in now[:2]):
                raise ValueError(ref)
            backside = now[3] == 'B.Cu'
            court = part.GetCourtyard(pcb.B_CrtYd if backside else pcb.F_CrtYd)
            if not court.OutlineCount():
                raise ValueError(f'No courtyard on the new side of {ref}')
            rect = shape(court)
            bounds, heights = next(row[1:] for row in capture['component_envelopes'] if row[0] == ref)
            shifted = transport(bounds, old, now)
            height = z[name] - .2 - heights[0] if old[3] == 'B.Cu' else heights[1] - z[name] - 1.96
            if height <= 0:
                raise ValueError(f'Invalid inherited height at {ref}')
            levels = ([z[name] - .2 - height, z[name] + .2] if backside
                      else [z[name] + 1.24, z[name] + 1.96 + height])
            result[ref] = [ref, [round(x, 7) for x in rect.union(shifted).bounds],
                           [round(x, 7) for x in levels]]
            counts[name] += 1
            if old[3] != now[3]:
                counts[name + '_flipped'] += 1
    if result.keys() != shifts.keys() or len(result) != counts['power'] + counts['signal']:
        raise ValueError('Unaccounted pose changes')
    tails = []
    for ref, xy, levels in capture['tail_envelopes']:
        if ref in shifts:
            old, now = shifts[ref]
            if old[3] != now[3] or ref != 'F_C203':
                raise ValueError(f'Tail projection needs review at {ref}')
            xy = [round(x, 7) for x in transport(xy, old, now).bounds]
        tails.append([ref, xy, levels])
    bodies = [result.get(row[0], row) for row in capture['component_envelopes']]
    pairs = overlaps(bodies + tails, shifts)
    detail = []
    for a, b, area, dz in pairs:
        detail.append(dict(references=[a, b], footprints=[libraries[a], libraries[b]],
                           box_overlap_mm2=area, box_depth_mm=dz,
                           courtyard_gap_mm=round(courts[a].distance(courts[b]), 6)))
    return dict(freshness_key=fresh['freshness_key'], moved=dict(counts),
                poses=sorted(shifts), physical_or_property_review=sorted(review),
                component_envelopes=bodies, tail_envelopes=tails,
                inherited_heights_approved=False, installed_fit_verified=False,
                original_pairs=overlaps(capture['component_envelopes'] + capture['tail_envelopes'], shifts),
                revised_pairs=pairs, courtyard_check=detail)


def overlaps(rows, shifts):
    # Require overlap on all three axes. Board bodies and their own terminal
    # tails intentionally share space and are not tested against one another.
    shapes = [box(*r[1]) for r in rows]
    tree = STRtree(shapes)
    pairs = []
    for i, (ref, _, (z1, z2)) in enumerate(rows):
        if ref not in shifts:
            continue
        for j in tree.query(shapes[i], predicate='intersects'):
            other, _, (a, b) = rows[j]
            if ref == other or (other in shifts and j < i):
                continue
            dz = min(z2, b) - max(z1, a)
            area = shapes[i].intersection(shapes[j]).area
            if dz > 1e-6 and area > 1e-6:
                pairs.append([ref, other, round(area, 6), round(dz, 6)])
    return sorted(pairs)


if __name__ == '__main__':
    print(json.dumps(moved_boxes(*(Path(a) for a in sys.argv[1:])), indent=2))
