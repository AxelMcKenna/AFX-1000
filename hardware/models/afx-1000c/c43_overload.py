"""Independent time-domain test of K2 transfer and two passive failure cases."""

import csv
import itertools
import math
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from c37_shop import table
from c43_design import ROOT
from c43_signal import LIMITS, transfer

FIELDS = "variant input_Vrms load_ohm phase_deg".split()
OUTPUT = "before_Vpk after_Vpk break_Vpk".split()


def cases():
    return itertools.product(
        ("C43", "open_shunt", "fixed_study"), LIMITS.values(), (10000, 20000, 47000, 1e12), (0, 45, 90, 135)
    )


def run(case):
    variant, level, load, phase = case
    # 100 ohm source. 100 pF to ground. Both poles open for 250 us.
    # The fixed alternative is a separate circuit, with no contact.
    front = """R410 src hi 11.3k
R411 hi lo 3010
R412 lo 0 {shunt}
R419 lo nc 1500
Sk2m nc adc main 0 relay
Sk2s hi adc send 0 relay""".format(shunt="1e12" if variant == "open_shunt" else "3010")
    if variant == "fixed_study":
        front = """Rupper src adc 22.1k
Rlower adc 0 4990"""
    circuit = f"""C43 ADC pin with passive load only
Vin gen 0 SIN(0 {level * math.sqrt(2)} 1k 0 0 {phase})
Rs gen src 100
{front}
R413 adc 0 100k
Radc adc 0 {load}
Ccable adc 0 100p
Vmain main 0 pwl(0 1 3m 1 3.00001m 0)
Vsend send 0 pwl(0 0 3.25m 0 3.25001m 1)
.model relay sw(ron=0.1 roff=1e12 vt=0.5 vh=0.01)
Bpeak peak 0 V=abs(v(adc))
.options reltol=1e-6 abstol=1e-12
.tran 0.5u 6m 0 0.5u
.meas tran before_Vpk MAX v(peak) FROM=1m TO=2.9m
.meas tran break_Vpk MAX v(peak) FROM=3m TO=3.25m
.meas tran after_Vpk MAX v(peak) FROM=3.5m TO=6m
.end
"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "case.cir"
        path.write_text(circuit)
        p = subprocess.run(["ngspice", "-b", path], text=True, capture_output=True, check=True)
        log = p.stdout + p.stderr
        assert "aborted" not in log.lower()
        row = dict(zip(FIELDS, case, strict=True))
        for name in OUTPUT:
            match = re.search("^" + name + r"\s*=\s*([-0-9.e+]+)", log, re.I | re.M)
            assert match, log[-600:]
            row[name] = float(match[1])
        return row


def check(spice, save):
    path = ROOT / "overload.csv"
    if spice:
        with ThreadPoolExecutor(4) as pool:
            fresh = list(pool.map(run, cases()))
        if save:
            table(path, fresh, True)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    summary = {}
    for i, (case, row) in enumerate(zip(cases(), rows, strict=True)):
        assert [row[k] for k in FIELDS] == list(map(str, case))
        variant, level, load, phase = case
        for field in OUTPUT:
            value = float(row[field])
            assert math.isfinite(value) and value >= 0
            if spice:
                assert math.isclose(value, fresh[i][field], rel_tol=0.002, abs_tol=1e-5)
            if field == "break_Vpk":
                assert value <= max(float(row[k]) for k in OUTPUT[:2]) + 0.0001
                continue
            mode = "MAIN" if field == "before_Vpk" else "SEND"
            if variant == "fixed_study":
                h = 1 / (
                    1 + (22100 + 100) * (1 / 4990 + 1 / 100000 + 1 / load + 2j * math.pi * 1e3 * 100e-12)
                )
            else:
                values = (11300, 3010, 3010 if variant == "C43" else 1e12, 1500, 100000)
                h = transfer(mode, 100, load, 100, 1000, values, 0.1)
            assert math.isclose(value, level * math.sqrt(2) * abs(h), rel_tol=2e-4), (case, field, value, h)
            key = variant + "_" + str(level) + "_" + mode
            summary[key] = max(summary.get(key, 0), value)
    assert summary["C43_6.6085_SEND"] > 1.8 > summary["fixed_study_6.6085_SEND"]
    return dict(cases=len(rows), max_Vpk=summary)
