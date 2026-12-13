"""Ideal distributed-line sensitivity study for the S05 bit clock.

Run after clock.py. Frequencies are in GHz and times in ns. Voltages are
fractions of an ideal, unloaded source step. This is not an IBIS simulation.
"""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SERIES = (22,33,47,68)
RISE = (.5,1.,2.)
PERIOD = 128.0  # synthetic pulse train for reconstructing one isolated rising edge
N = 8192


def transfer(w, sections, z, delay, via, header, load, source):
    """Cascade lossless lines with ideal shunt capacitors at their junctions.

    Start at the load with unit voltage. Transform the voltage and current
    back through each section to recover the required open-circuit drive.
    A capacitance in pF times GHz introduces a factor of 0.001.
    """
    v = np.ones_like(w,dtype=complex)
    i = 1j*w*load*.001
    for row in reversed(sections):
        angle = w * row['length_mm'] * delay / 1000
        c, s = np.cos(angle), 1j*np.sin(angle)
        v,i = c*v+z*s*i, s*v/z+c*i
        node = row['start']
        cap = 0 if node=='A_R214.2' else via if node=='via' else header
        i += 1j*w*cap*.001*v
    return 1/(v+source*i)


def pulse(h, rise, n=N, period=PERIOD):
    # Fourier series of a 50% pulse smoothed with a Gaussian. Its 10–90
    # transition spans 2.5631 standard deviations. Suppress the Nyquist bin.
    bins = np.arange(1,n//2,2)
    w = 2*np.pi*bins/period
    coeff = np.zeros(n//2+1,dtype=complex)
    coeff[0] = .5
    coeff[bins] = h*np.exp(-.5*(w*rise/2.56310313)**2)/(1j*np.pi*bins)
    y = np.fft.irfft(coeff*n,n)
    axis = np.arange(-round(4*n/period),round(40*n/period))
    return axis*period/n,y[axis]


def metrics(t,y):
    def crossing(level):
        j = np.flatnonzero(y>=level)[0]
        return t[j-1]+(level-y[j-1])*(t[j]-t[j-1])/(y[j]-y[j-1])
    outside = np.flatnonzero(abs(y-1)>.1)
    settled = int(outside[-1]+1)
    if settled>=len(t) or t[settled]>35:
        raise ValueError('Increase reconstruction window')
    return dict(peak_fraction=round(float(y.max()),5),
                t50_ns=round(float(crossing(.5)),4),
                settle10_ns=round(float(t[settled]),4),
                half_level_crossings=int(np.count_nonzero(np.diff(y>=.5))))


def assess():
    folder = HERE/'signal'
    clock = json.loads((folder/'clock.json').read_text())['after']
    if clock['board_sha256'] != sha256((folder/'signal_main.kicad_pcb').read_bytes()).hexdigest():
        raise ValueError('Refresh clock.json')
    sections = clock['sections']
    length = sum(r['length_mm'] for r in sections)
    w = 2*np.pi*np.arange(1,N//2,2)/PERIOD
    matched = transfer(w,sections,50,6,0,0,0,50)
    error = float(np.max(abs(matched-np.exp(-1j*w*length*.006))))
    if error>1e-10:
        raise ValueError('Matched-line control failed')
    scenarios = []
    for z,delay,driver,header,load in product((40,55,70),(5.5,7.),(10,25,40),(1,6),(5,15)):
        for rs in SERIES:
            h = transfer(w,sections,z,delay,.5,header,load,driver+rs)
            for rise in RISE:
                t,y = pulse(h,rise)
                scenarios.append(dict(z_ohm=z,ps_per_mm=delay,driver_ohm=driver,
                    each_header_pF=header,receiver_pF=load,series_ohm=rs,
                    source_rise_ns=rise,**metrics(t,y)))
    summary = {}
    for rs in SERIES:
        subset = [row for row in scenarios if row['series_ohm']==rs]
        summary[rs] = dict(cases=len(subset),
            max_peak=max(r['peak_fraction'] for r in subset),
            peak_over_110_percent=sum(r['peak_fraction']>1.1 for r in subset),
            max_settle10_ns=max(r['settle10_ns'] for r in subset),
            nonmonotonic_half_crossing=sum(r['half_level_crossings']>1 for r in subset))
    return dict(board_sha256=clock['board_sha256'], length_mm=length,
        via_pF=.5,matched_complex_error=error, summary=summary, scenarios=scenarios)


if __name__=='__main__':
    print(json.dumps(assess(),indent=2))
