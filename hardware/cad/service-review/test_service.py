"""Portable checks on frozen reports. Use check.py after changing either board."""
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

    def test_reference_distances(self):
        x = read('signal/verification.json')
        self.assertEqual((x['assigned_pads'],x['groups'],x['stitches']),(1631,425,4))
        improved = []
        for net, a in x['before'].items():
            b = x['after'][net]
            self.assertEqual(a['planar_mm'],b['planar_mm'])
            self.assertLessEqual(b['outside_projection_mm'],a['outside_projection_mm']+.00001)
            for (q,prev),(pos,now) in zip(a['transitions'],b['transitions'],strict=True):
                self.assertEqual(q,pos)
                self.assertLessEqual(now,prev)
                if now < prev:
                    improved.append(net)
        self.assertCountEqual(improved,['LINK_BCLK','LINK_ADC_DATA','LINK_SDA','LINK_SDA','LINK_SCL'])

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
