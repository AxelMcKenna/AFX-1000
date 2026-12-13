"""Portable checks on frozen reports. Use check.py after changing either board."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads((HERE/path).read_text())


class Boards(unittest.TestCase):
    def test_manifest(self):
        for name, digest in read('manifest.json').items():
            self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),digest,name)

    def test_kicad(self):
        for name in ('signal','power'):
            expected = ['missing_footprint'] if name == 'signal' else []
            for phase in ('drc','reload'):
                report = read(f'{name}/{phase}.json')
                for k in ('ignored_checks','violations','unconnected_items'):
                    self.assertEqual(report[k],[])
                self.assertEqual([r['type'] for r in report['schematic_parity']],expected)
                if expected:
                    self.assertIn('A_U201',report['schematic_parity'][0]['description'])
            erc = read(f'{name}/erc.json')
            self.assertEqual(erc['ignored_checks'],[])
            issues = [v for row in erc['sheets'] for v in row['violations']]
            self.assertCountEqual([v['items'][0]['description'].split()[1] for v in issues],
                                  ['N_U19','N_U24'] if name == 'power' else [])
            for v in issues:
                self.assertEqual((v['severity'],v['type']),('warning','ground_pin_not_ground'))

    def test_identity_and_fit(self):
        pair = read('pair.json')
        self.assertAlmostEqual(pair['outline_gap_mm'],1.6)
        self.assertFalse(pair['assembly_fit_verified'])
        self.assertFalse(any(r['touching_or_overlapping'] for r in pair['same_side_courtyards'].values()))
        mounts = read('mounts.json')['boards']
        self.assertEqual(sum(len(v['minimum_conservative_gap_mm']) for v in mounts.values()),22)
        for name, drill, count in [('power',3458,41),('signal',1670,45)]:
            board, = (HERE/name).glob('*.kicad_pcb')
            sha = hashlib.sha256(board.read_bytes()).hexdigest()
            self.assertEqual(sha,pair[name]['sha256'])
            self.assertEqual(sha,mounts[name]['source_pcb_sha256'])
            self.assertEqual(mounts[name]['hits'],[])
            for report in ('verification','openings','drill-export'):
                self.assertEqual(read(f'{name}/{report}.json')['board_sha256'],sha)
            self.assertEqual(read(f'{name}/lands.json')['sha256'],sha)
            self.assertEqual(read(f'{name}/drill-export.json')['total'],drill)
            plots = read(f'{name}/openings.json')['plotted_layer_check']
            self.assertEqual(set(plots),{'F.Mask','B.Mask','F.Paste','B.Paste'})
            self.assertFalse(any(x['drills_intersecting_openings'] for x in plots.values()))
            labels = read(f'{name}/verification.json')['label_clearance_mm']
            self.assertEqual(len(labels),count)
            self.assertGreaterEqual(min(r['obstruction'] for r in labels.values()),.15)

    def test_land_register(self):
        signal = read('signal/lands.json')
        power = read('power/lands.json')
        self.assertEqual((signal['through_vias'],power['through_vias']),(1324,3252))
        self.assertEqual(power['vias_intersecting_smd_land'],0)
        self.assertEqual(signal['vias_intersecting_smd_land'],21)
        refs = Counter()
        for via in signal['contacts']:
            self.assertEqual((via['net'],via['drill_mm']),('LINK_AGND',.3))
            pad, = via['lands']
            self.assertEqual((pad['pin'],pad['layer'],pad['pad_has_paste_layer']),('33','F.Cu',False))
            refs[pad['ref']] += 1
        self.assertEqual(refs,{'D_U3001':6,'D_U3002':4,'D_U3003':7,'D_U3004':4})

    def test_change_records(self):
        for name in ['power','signal']:
            delta = read(f'{name}/changes.json')
            report = read(f'{name}/verification.json')
            self.assertEqual(report['moves'],delta['moved'])
            self.assertEqual(report['removed'],len(delta['removed']))
            self.assertEqual(report['added'],len(delta['new']))
            parent = HERE.parent/'service-review'/name
            pcb, = parent.glob('*.kicad_pcb')
            self.assertEqual(hashlib.sha256(pcb.read_bytes()).hexdigest(),report['parent_sha256'])

    def test_reference_distances(self):
        x = read('signal/verification.json')
        self.assertEqual((x['assigned_pads'],x['groups'],x['stitches']),(1631,425,4))
        changed = set()
        for net, a in x['before'].items():
            b = x['after'][net]
            if a['planar_mm'] != b['planar_mm']:
                self.assertLess(b['planar_mm'],a['planar_mm'])
                changed.add(net)
            self.assertEqual(a['transitions'],b['transitions'])
            self.assertLessEqual(b['outside_projection_mm'],a['outside_projection_mm']+.00001)
        self.assertEqual(changed, {'LINK_BCLK', '/D_PROCESSOR/SDMMC_D3',
                                   '/D_PROCESSOR/SDMMC_CLK','/D_PROCESSOR/SDMMC_CMD'})
        for pour in x['digital_pours_mm2'].values():
            self.assertLess(pour['removed'],.00001)
        for phase in ['before','after']:
            route = read('signal/clock.json')[phase]
            self.assertEqual(route['board_sha256'],x['board_sha256' if phase=='after' else 'parent_sha256'])
            self.assertEqual(route['vias'],5)
            self.assertAlmostEqual(sum(r['length_mm'] for r in route['sections']),
                                   x[phase]['LINK_BCLK']['planar_mm'],places=4)
        self.assertEqual(read('signal/clock.json')['after']['segments'],45)

    def test_contacts(self):
        result = read('power/contact-options.json')
        self.assertEqual(result['board_sha256'],read('pair.json')['power']['sha256'])
        self.assertEqual(len(result['options']),10)
        for opt in result['options'].values():
            self.assertGreaterEqual(opt['clearance_mm'],.30)
            self.assertGreaterEqual(opt['patch_mm2'],2.25)
        for field in ('thermal_performance_verified','electrical_isolation_verified','installed_fit_verified'):
            self.assertFalse(result[field])
        self.assertEqual(read('power/mechanical-freshness.json')['errors'],[])

    def test_copper_study(self):
        sha = read('pair.json')['power']['sha256']
        for name in ('analog-stack','resistance','local-feed','thermal-regions'):
            self.assertEqual(read(f'power/{name}.json')['board_sha256'],sha)
        rows = read('power/analog-stack.json')['cases']
        self.assertEqual(len(rows),21)
        for row in rows:
            self.assertAlmostEqual(row['headroom_milliohms']+row['milliohms_85C'],1.)
            if row['outer_um']==35:
                self.assertLess(row['headroom_milliohms'],0)
            if row['outer_um']==85 and row['wall_um']==50:
                self.assertGreater(row['headroom_milliohms'],0)

    def test_supply(self):
        x = read('power/verification.json')
        self.assertEqual((x['assigned_pads'],x['groups'],x['stitches']),(3481,734,0))
        self.assertGreaterEqual(min(x['kelvin']['gap_to_other_feed_copper_mm'].values()),.2)
        for ref, pin4 in [('N_U19','PWR_N19_SOURCE'),('N_U24','PWR_N12_SOURCE')]:
            pins = x['iso7721'][ref]['pins']
            self.assertEqual((pins['4'],pins['5']),(pin4,'PWR_AGND'))

    def test_locator(self):
        html = (HERE/'bench.html').read_text()
        boards = json.loads(html.split('const boards=',1)[1].split(';\nconst el=',1)[0])
        for name,b in boards.items():
            verification = read(f'{name}/verification.json')
            self.assertEqual(b['sha'],verification['board_sha256'])
            self.assertEqual(len(b['parts']),verification['footprints'])
            for ref,mark in read(f'{name}/edits.json')['labels'].items():
                if ref != 'title':
                    self.assertEqual(b['parts'][ref]['silk'],mark)


if __name__ == '__main__':
    unittest.main()
