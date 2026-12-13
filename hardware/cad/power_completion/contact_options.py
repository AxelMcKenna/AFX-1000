"""Make a 2D fit study for insulated rear contacts in KiCad coordinates.

Keep only complete 0.1 mm cells with 0.30 mm courtyard clearance. A 1.5 mm
square must fit in each included area. Keep the largest contiguous patch in
each original window, without reclaiming space outside the projected area.
No patch receives thermal credit. Check the actual compressed interface,
mounting force, conduction, electrical isolation and tail heights separately.
"""
import json
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pcbnew as pcb
from scipy import ndimage
import shapely as sh

from check_feed_corridors import pad_shape, xy
from check_thermal_regions import shape

STEP = .1
GAP = .30


def option(bound, obstacles):
    x0, y0, x1, y1 = bound.bounds
    x = x0 + STEP * np.arange(round((x1-x0)/STEP))
    y = y0 + STEP * np.arange(round((y1-y0)/STEP))
    cells = sh.box(x, y[:, None], x + STEP, y[:, None] + STEP)
    sh.prepare(obstacles)
    valid = ~sh.intersects(obstacles, cells)
    # Open with a square. Erosion on centers prevents point-only joints.
    size = np.ones((15, 15), dtype=bool)
    centers, count = ndimage.label(ndimage.binary_erosion(valid, structure=size))
    if not count:
        return sh.Polygon()
    members = [ndimage.binary_dilation(centers == i, structure=size) for i in range(1, count+1)]
    selected = max(members, key=np.count_nonzero)
    return sh.union_all(cells[selected], grid_size=.001).simplify(.0001)


def path(poly):
    def loop(ring):
        return 'M'+' '.join(f'{x:.3f},{y:.3f}' for x,y in ring.coords)+'Z'
    return loop(poly.exterior)+''.join(loop(r) for r in poly.interiors)


def generate(folder):
    source = folder / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(source.resolve()))
    original = json.loads((folder / 'thermal-regions.json').read_text())
    digest = sha256(source.read_bytes()).hexdigest()
    assert original['board_sha256'] == digest
    obstacles = []
    for fp in board.GetFootprints():
        court = fp.GetCourtyard(pcb.B_CrtYd)
        if court.OutlineCount():
            obstacles.append(shape(court))
        for pad in fp.Pads():
            if pad.GetDrillSize().x:
                p = pad_shape(pad)
                if pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH:
                    p = p.union(sh.Point(xy(pad.GetPosition())).buffer(2.4))
                obstacles.append(p)
            elif pad.IsOnLayer(pcb.B_Mask) or pad.IsOnLayer(pcb.B_Paste):
                obstacles.append(pad_shape(pad))
    # Include conservative inherited package and lead envelopes on the rear.
    pair = json.loads((folder / 'pair.json').read_text())
    boxes = json.loads((folder / 'envelopes.json').read_text())
    fresh = json.loads((folder / 'mechanical-freshness.json').read_text())
    assert fresh['freshness_key'] == boxes['freshness_key'] and not fresh['errors']
    assert fresh['source_sha256'][fresh['selected_pcbs']['power']] == pair['power']['sha256'] == digest
    capture = Path(__file__).resolve().parents[3] / fresh['mechanical_capture']
    assert sha256(capture.read_bytes()).hexdigest() == fresh['source_sha256'][fresh['mechanical_capture']]
    base = next(b['z'] for b in json.loads(capture.read_text())['boards'] if b['id'] == 'power')
    obstacles.extend(sh.box(*bounds) for _, bounds, levels in
                     boxes['component_envelopes'] + boxes['tail_envelopes'] if levels[0] < base)
    raw = sh.union_all(obstacles)
    avoid = raw.buffer(GAP + .002, quad_segs=16, join_style=2)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="990" height="1120" viewBox="0 0 990 1120">',
           '<rect width="100%" height="100%" fill="#f2f6f8"/>',
           '<g font-family="sans-serif" fill="#1b3650">',
           '<text x="28" y="40" font-size="24" font-weight="bold">Power board   /   Rear contact options</text>',
           '<text x="28" y="70" font-size="16">Original projection in blue · Exclusions in red · Available patch in teal · Device center marked +</text>',
           '<text x="28" y="94" font-size="15">Front view through the board. Each view has its own scale. Fit study only. No thermal or isolation approval.</text>']
    scad = ['// 2D fit study only. Millimetres, board datum, Y reflected for CAD. No fabrication approval.',
            'module insulated_contact_options() {']
    result = {}
    union = sh.Polygon()
    for i, (ref, row) in enumerate(sorted(original['projected_regions'].items())):
        bound = sh.box(*row['projection_bounds_mm'])
        region = option(bound, avoid.intersection(bound.buffer(1)))
        assert region.is_empty or (region.is_valid and bound.buffer(.0001).covers(region)), ref
        assert not union.intersects(region)
        union = union.union(region)
        center = sh.Point(row['candidate_pose_mm_deg'][:2])
        gap = region.distance(raw) if region.area else None
        assert gap is None or gap >= GAP
        result[ref] = dict(original_mm2=bound.area, patch_mm2=round(region.area, 4),
                           remaining_percent=round(100 * region.area/bound.area, 2),
                           clearance_mm=round(gap, 5) if gap is not None else None,
                           covers_device_center=bool(region.covers(center)),
                           polygon=sh.geometry.mapping(region))
        tx, ty = 25 + i%2*485, 135 + i//2*195
        x, y, X, Y = bound.bounds
        zoom = min(295/(X-x), 138/(Y-y))
        caption = f'{ref}   ·   {region.area:.1f} of {bound.area:g} mm²   ·   {region.area/bound.area:.0%}'
        svg.append(f'<text x="{tx}" y="{ty}" font-size="17" font-weight="bold">{caption}</text>')
        svg.append(f'<g transform="translate({tx+208} {ty+88}) scale({zoom}) translate({-(x+X)/2} {-(y+Y)/2})">')
        svg.append(f'<path d="{path(bound)}" fill="#c7ddf5" stroke="#325b80" stroke-width="{1/zoom}"/>')
        for p in sh.get_parts(bound.intersection(avoid)):
            if p.geom_type == 'Polygon':
                svg.append(f'<path fill-rule="evenodd" d="{path(p)}" fill="#edab9a"/>')
        if region.area:
            svg.append(f'<path fill-rule="evenodd" d="{path(region)}" fill="#2a9d8f"/>')
            scad.append(f'  // {ref}\n  difference() {{')
            for ring in [region.exterior, *region.interiors]:
                coords = [[round(a,3), -round(b,3)] for a,b in list(ring.coords)[:-1]]
                scad.append(f'    polygon({coords});')
            scad.append('  }')
        h = 7/zoom
        svg.append(f'<path d="M{center.x-h} {center.y}h{2*h}M{center.x} {center.y-h}v{2*h}" stroke="#172d42" stroke-width="{2/zoom}"/></g>')
    svg.append('</g></svg>')
    scad.extend(['}', 'insulated_contact_options();'])
    (folder/'contact-options.svg').write_text('\n'.join(svg)+'\n')
    (folder/'contact-options.scad').write_text('\n'.join(scad)+'\n')
    return dict(board_sha256=digest, freshness_key=boxes['freshness_key'], clearance_target_mm=GAP, thermal_performance_verified=False,
                electrical_isolation_verified=False, installed_fit_verified=False, options=result)


if __name__ == '__main__':
    print(json.dumps(generate(Path(sys.argv[1])), indent=2))
