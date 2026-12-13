"""Run the project's main washer and NPTH checks on a specified review pair.

Run from the repo root with python -m hardware.cad.check_pair_mounts
POWER_BOARD SIGNAL_BOARD. These checks are independent of the selected
housing and cannot establish installed mechanical clearance.
"""
from importlib import import_module
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from hardware.electronics.common import sexpr
from hardware.fabrication import assembly_layout

ROOT = Path(__file__).resolve().parents[2]
CAPTURE = ROOT / 'hardware/cad/assembly_workflow/pcb_updates/r125/capture.json'
PACKAGE = 'hardware.cad.assembly_workflow.verification.main-fasteners-r1'
copper = import_module(PACKAGE + '.copper_screen')
npth = import_module(PACKAGE + '.npth_guard')


def inventory(path):
    tree, _ = assembly_layout.outline(path)
    names = set()
    count = 0
    for footprint in sexpr.children(tree, 'footprint'):
        ref = next(p[2] for p in sexpr.children(footprint, 'property') if p[1] == 'Reference')
        names.add(str(ref))
        for pad in sexpr.children(footprint, 'pad'):
            if pad[2] == 'np_thru_hole':
                npth.validate(pad)
                count += 1
    return names, count


def check_copper(path, mounts):
    """Use the historical front washer audit with KiCad 10 empty inner fills.

    That audit requires a filled polygon for every non-rule zone. Drop only
    empty single-layer internal outlines from a temporary inspection copy.
    Never drop a via, rule, filled polygon, or zone on an outside layer.
    """
    omitted = []

    def check_zone(match):
        zone = match.group(0)
        if '(filled_polygon' in zone or '(keepout' in zone:
            return zone
        node = sexpr.read_sexpr(zone.strip())
        layers = sexpr.children(node, 'layer')
        if (len(layers) != 1 or not re.fullmatch(r'In[0-9]+\.Cu', layers[0][1])
                or sexpr.children(node, 'layers') or sexpr.children(node, 'filled_polygon')):
            raise ValueError('Unexpected empty zone')
        omitted.append(str(sexpr.first(node, 'uuid')[1]))
        return ''

    filtered = re.sub(r'\n\t\(zone\n.*?\n\t\)', check_zone, path.read_text(), flags=re.S)
    with TemporaryDirectory(dir=ROOT) as tmp:
        inspection = Path(tmp) / path.name
        inspection.write_text(filtered)
        result = copper.audit(inspection, mounts)
    result['inspection_sha256'] = result.pop('source_pcb_sha256')
    result['source_pcb_sha256'] = copper.sha(path)
    result['source_pcb'] = path.name
    result['empty_inner_outlines_omitted'] = omitted
    return result


def audit(power, signal):
    if not __debug__:
        raise RuntimeError('The assembly checks require Python assertions')
    files = {'power': power, 'signal': signal}
    mounts = [m for m in json.loads(CAPTURE.read_text())['mounts'] if m[0] not in ['D_H2', 'D_H5']]
    assert len(mounts) == len({m[0] for m in mounts}) == 22
    details = {name: inventory(path) for name, path in files.items()}
    assert all(sum(m[0] in refs for refs, _ in details.values()) == 1 for m in mounts)
    results = {}
    for name, path in files.items():
        names, count = details[name]
        results[name] = check_copper(path, [m for m in mounts if m[0] in names])
        results[name]['drill_only_npth'] = count
    return dict(boards=results, capture_sha256=copper.sha(CAPTURE),
                sensor_owned_mounts_excluded=['D_H2', 'D_H5'], mechanical_fit_qualified=False)


if __name__ == '__main__':
    report = audit(*(Path(name).absolute() for name in sys.argv[1:]))
    print(json.dumps(report, indent=2))
    if any(r['hits'] for r in report['boards'].values()):
        raise SystemExit('Inspect washer bearing contact')
