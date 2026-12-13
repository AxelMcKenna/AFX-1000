"""Independent controls and resolution checks for the bit clock model."""
import json
import unittest
from pathlib import Path

import numpy as np
from clock_load import transfer, pulse, metrics

ROOT = Path(__file__).resolve().parent
CLOCK = json.loads((ROOT/'signal/clock.json').read_text())['after']
SECTIONS = CLOCK['sections']


class Model(unittest.TestCase):
    def test_matched_line(self):
        # An open load on a uniform line driven from its characteristic
        # impedance receives a delayed copy, with no reflection at the source.
        w = np.linspace(0,150,2001)
        for z in (40,55,70):
            a = transfer(w,SECTIONS,z,7,0,0,0,z)
            expected = np.exp(-1j*w*.007*sum(r['length_mm'] for r in SECTIONS))
            np.testing.assert_allclose(a, expected, atol=1e-11)

    def test_lumped_rc(self):
        # With zero propagation time all shunt capacitors are in parallel.
        w = np.linspace(0,150,2001)
        h = transfer(w,SECTIONS,55,0,.5,6,15,58)
        np.testing.assert_allclose(h,1/(1+1j*w*58*(.5*5+6*2+15)*.001),atol=1e-12)

    def test_pulse_amplitude_and_time(self):
        t,y = pulse(1,.5)
        self.assertAlmostEqual(y[t==0].item(),.5,places=9)
        self.assertAlmostEqual(float(np.max(y)),1.,places=9)
        self.assertAlmostEqual(float(np.interp(.9,y,t)-np.interp(.1,y,t)),.5,places=3)

    def test_longer_window_and_finer_time_step(self):
        rows = json.loads((ROOT/'signal/clock-load.json').read_text())['scenarios']
        for rs in (22,33,47,68):
            cases = [r for r in rows if r['series_ohm']==rs]
            for key in ('peak_fraction','settle10_ns','half_level_crossings'):
                r = max(cases,key=lambda c:c[key])
                n, period = 32768,256.
                w = 2*np.pi*np.arange(1,n//2,2)/period
                h = transfer(w,SECTIONS,r['z_ohm'],r['ps_per_mm'],.5,r['each_header_pF'],
                             r['receiver_pF'],r['driver_ohm']+rs)
                refined = metrics(*pulse(h,r['source_rise_ns'],n,period))
                self.assertLess(abs(r['peak_fraction']-refined['peak_fraction']),.001)
                self.assertLess(abs(r['settle10_ns']-refined['settle10_ns']),.02)
                self.assertEqual(r['half_level_crossings'],refined['half_level_crossings'])


if __name__=='__main__':
    unittest.main()
