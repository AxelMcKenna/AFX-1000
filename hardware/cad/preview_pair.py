"""Generate an unselected OpenSCAD assembly study from verified PCB reports."""
import hashlib
import json
from pathlib import Path
import sys


def build(folder):
    def data(name):
        return json.loads((folder / (name + '.json')).read_text())

    pair, boxes, contacts, fresh = map(data, ('pair', 'envelopes', 'contact-options', 'mechanical-freshness'))
    assert not fresh['errors']
    assert boxes['freshness_key'] == fresh['freshness_key'] == contacts['freshness_key']
    assert pair['power']['sha256'] == contacts['board_sha256']
    root = Path(__file__).resolve().parents[2]
    path = fresh['mechanical_capture']
    assert hashlib.sha256((root/path).read_bytes()).hexdigest() == fresh['source_sha256'][path]
    capture = json.loads((root/path).read_text())
    out = ['// Review only. Inherited heights. No enclosure, codec or qualified interfaces.',
           'use <contact-options.scad>', 'show_parts = true;', 'show_tails = true;',
           'show_contacts = true;', 'show_boards = true;', '$fn = 32;']
    levels = {}
    for row in capture['boards']:
        name, z = row['id'], row['z']
        levels[name] = z
        assert pair[name]['sha256'] == fresh['source_sha256'][fresh['selected_pcbs'][name]]
        profile = [[x, -y] for x, y in pair[name]['profile_mm']]
        out += [f'if (show_boards) color("#32685f") translate([0,0,{z}])',
                f'linear_extrude({row["thickness"]}) difference() {{', f'  polygon({profile});']
        for x, y, d in row['holes']:
            out.append(f'  translate([{x},{-y}]) circle(d={d});')
        out.append('}')
    review = {ref for pair in boxes['courtyard_check'] for ref in pair['references']}
    for field, switch in [('component_envelopes', 'show_parts'), ('tail_envelopes', 'show_tails')]:
        out.append(f'if ({switch}) {{')
        for ref, (x, y, X, Y), (z, Z) in boxes[field]:
            color = ('#db5035' if ref in review else '#d8af65' if switch == 'show_tails'
                     else '#4782b6' if ref in boxes['poses'] else '#aeb8c4')
            size = [round(v, 7) for v in (X-x, Y-y, Z-z)]
            assert min(size) > 0
            out.append(f'  color("{color}") translate([{x},{-Y},{z}]) cube({size}); // {ref}')
        out.append('}')
    out += ['// A 0.05 mm visual marker on the rear surface. No physical thickness implied.',
            f'if (show_contacts) color("#00eac0") translate([0,0,{levels["power"]-.05}])',
            '  linear_extrude(.05) insulated_contact_options();']
    return '\n'.join(out)


if __name__ == '__main__':
    print(build(Path(sys.argv[1])))
