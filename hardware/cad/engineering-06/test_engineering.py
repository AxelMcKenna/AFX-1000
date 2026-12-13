"""Portable checks on frozen reports. Use check.py after changing either board."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
from math import dist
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
        for name, drill, count in [('power',3458,41),('signal',1673,45)]:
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
        self.assertEqual((signal['through_vias'],power['through_vias']),(1327,3252))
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
        def ends(pieces):
            return {xy for xy,count in Counter(tuple(e[key]) for e in pieces
                                              for key in ('a','b')).items() if count==1}
        for name in ['power','signal']:
            delta = read(f'{name}/changes.json')
            report = read(f'{name}/verification.json')
            pcb, = (HERE.parent/'engineering-05'/name).glob('*.kicad_pcb')
            self.assertEqual(hashlib.sha256(pcb.read_bytes()).hexdigest(),report['parent_sha256'])
            for op,edit in zip(report['operations'],delta,strict=True):
                self.assertEqual((op['net'],op['width_mm']),(edit['net'],edit['width']))
                self.assertLess(min(op['old_angles']),90)
                self.assertGreaterEqual(min(op['new_angles'],default=180),89.99)
                self.assertLessEqual(op['after_mm'],op['before_mm']+.000001)
                for key in ('before','after'):
                    length = sum(dist(edge['a'],edge['b']) for edge in op[key])
                    self.assertAlmostEqual(length,op[key+'_mm'],places=5)
                self.assertEqual([q['w'] for q in op['before']],edit['old_widths'])
                self.assertTrue(all(q['w']==max(edit['old_widths']) for q in op['after']))
                old,new = ends(op['before']),ends(op['after'])
                if op['junction']=='M_R79':
                    self.assertEqual(new-old,{(229.5875,32.5)})
                    self.assertEqual(len(new & old),2)
                    self.assertEqual(op['net'],'/M_rail_monitor/V3V3_IO')
                elif op['junction']=='ground':
                    self.assertEqual((op['net'],op['layer'],len(op['before']),op['after']),
                                     ('LINK_AGND','In1.Cu',6,[]))
                else:
                    self.assertEqual(new,old)
                    self.assertEqual(len(new),2)
            total = sum(op['before_mm']-op['after_mm'] for op in report['operations'])
            self.assertAlmostEqual(total,report['shortened_mm'],places=4)

    def test_bends(self):
        for name,count in [('signal',12),('power',64)]:
            x = read(f'{name}/bends.json')
            v = read(f'{name}/verification.json')
            self.assertEqual(x['before']['board_sha256'],v['parent_sha256'])
            self.assertEqual(x['after']['board_sha256'],v['board_sha256'])
            self.assertEqual(x['before']['exposed'],count)
            self.assertEqual(x['after']['sites'],[])
            self.assertEqual(x['after']['exposed'],0)
            self.assertLessEqual(x['after']['covered'],x['before']['covered'])

    def test_merged_copper(self):
        for name in ('signal','power'):
            x = read(f'{name}/bends.json')
            r = read(f'{name}/copper.json')
            before = after = 0
            self.assertEqual((r['radius_mm'],r['half_mm']),(.8,2.25))
            for phase in ('before','after'):
                self.assertEqual(x[phase]['board_sha256'],r['hashes'][phase])
            for site,entry in zip(x['before']['sites'],r['sites'],strict=True):
                self.assertEqual(site,{k:entry[k] for k in site})
                center = site['xy_mm']
                for phase in ('before','after'):
                    for point in entry[phase]['pockets']:
                        self.assertLessEqual(dist(center,point['xy_mm']),.800001)
                        self.assertLess(point['degrees'],90)
                old = entry['before']['pockets']
                new = entry['after']['pockets']
                self.assertLessEqual(len(new),len(old))
                if new:
                    self.assertGreaterEqual(min(q['degrees'] for q in new)+.01,
                                            min(q['degrees'] for q in old))
                before += bool(entry['before']['pockets'])
                after += bool(entry['after']['pockets'])
            self.assertLess(after,before)
            if name=='power':
                self.assertEqual((before,after),(48,11))
            else:
                self.assertEqual((before,after),(6,1))
                for entry in r['sites']:
                    if entry['after']['pockets']:
                        self.assertEqual(entry['net'],'LINK_AGND')
                        self.assertEqual(entry['after']['pockets'],entry['before']['pockets'])

    def test_etch_register(self):
        with (HERE/'etch-review.csv').open(newline='') as f:
            register = list(csv.DictReader(f))
        self.assertEqual(len(register),13)
        unmatched = []
        for name in ['signal','power']:
            sites = read(name+'/copper.json')['sites']
            for index,site in enumerate(sites,1):
                rows = [r for r in register if r['board']==name and int(r['site'])==index]
                for r,tip in zip(rows,site['after']['pockets'],strict=True):
                    self.assertEqual([r['net'],r['layer']],[site['net'],site['layer']])
                    self.assertEqual([float(r['x_mm']),float(r['y_mm'])],tip['xy_mm'])
                    self.assertEqual(float(r['gap_deg']),tip['degrees'])
                    same = any(dist(tip['xy_mm'],q['xy_mm'])<=.005 and
                               abs(tip['degrees']-q['degrees'])<=.1 for q in site['before']['pockets'])
                    self.assertEqual(r['prior_gap_within_5um'],str(same))
                    if not same:
                        unmatched.append(r['net'])
        self.assertEqual(unmatched,['/P_power_supply/RAW_N22'])

    def test_mounts(self):
        previous = read('../engineering-05/mounts.json')['boards']
        for name,row in read('mounts.json')['boards'].items():
            old = previous[name]['minimum_conservative_gap_mm']
            now = row['minimum_conservative_gap_mm']
            self.assertEqual(old.keys(),now.keys())
            self.assertEqual((row['washer_outer_max_mm'],row['registration_max_mm']),(4.5,.15))
            for ref,val in now.items():
                self.assertGreaterEqual(val['gap'],min(.115,old[ref]['gap']),ref)

    def test_reference_distances(self):
        x = read('signal/verification.json')
        self.assertEqual((x['assigned_pads'],x['groups'],x['stitches']),(1631,425,7))
        for net, a in x['before'].items():
            b = x['after'][net]
            self.assertEqual(a['transitions'],b['transitions'])
            self.assertLessEqual(b['planar_mm'],a['planar_mm'])
            self.assertLessEqual(b['outside_projection_mm'],a['outside_projection_mm']+.00001)
        self.assertEqual(x['before'],x['after'])

    def test_clock_study(self):
        clock = read('signal/clock.json')
        study = read('signal/clock-load.json')
        self.assertEqual(clock['after']['board_sha256'],study['board_sha256'])
        self.assertEqual(study['board_sha256'],read('pair.json')['signal']['sha256'])
        self.assertEqual(clock['before']['sections'],clock['after']['sections'])
        self.assertLess(study['matched_complex_error'],1e-10)
        self.assertEqual(len(study['scenarios']),864)
        for rs in ['22','33','47','68']:
            self.assertEqual(study['summary'][rs]['cases'],216)
        self.assertLess(study['summary']['47']['max_peak'],study['summary']['33']['max_peak'])

    def test_pours(self):
        for name in ('power','signal'):
            report = read(f'{name}/pours.json')
            self.assertEqual(len(report['planes']),13 if name=='power' else 4)
            self.assertEqual(report['board_sha256'],read('pair.json')[name]['sha256'])
            for key,r in report['planes'].items():
                self.assertEqual([v['erosion_mm'] for v in r['via_pairs']],[0,.1,.2,.3])
                for v in r['via_pairs']:
                    self.assertEqual(v['losses'],0,key)
                self.assertEqual(*r['regions'])
                if name=='signal':
                    self.assertLess(r['removed_mm2'],.002)
                else:
                    self.assertAlmostEqual(r['removed_mm2']+r['added_mm2'],0,places=5)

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
