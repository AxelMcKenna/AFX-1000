"""C41 stored bias, input-current, contact timing and noise sensitivity study."""

import csv
import itertools
import json
import math
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from c17_design import write
from c41_design import AUDIO, ROOT
from scipy.linalg import expm
from scipy.optimize import brentq

MIN_R = 470 * 0.98
MAX_R = 470 * 1.02
PARAMS = "revision fall_ms ref_uF initial_V knee_V path_ohm".split()
RESULTS = "peak_A charge_C rail_zero_ref_V rail_zero_pin_V".split()


def population():
    parts = {r["ref"]: r for r in json.loads((AUDIO / "components.json").read_text())}
    for ref, desc in {
        "U28": "TLV9062IDR BUF_L PAD_L BIAS_IN GND BIAS_IN PAD_R BUF_R +5V",
        "U26": "TPS3808G18DBVR PG_OK GND MANUAL_N CT_5V SENSE5 +3V3",
        "R542": "470 VREF_2V5 BIAS_IN",
        "R500": "9.1k +5V VREF_2V5",
        "R60": "2.67k VREF_2V5 REF_SENSE",
        "R501": "7.32k REF_SENSE GND",
        "C502": "100uF VREF_2V5 GND",
        "C503": "100nF VREF_2V5 GND",
        "R57": "4.99k +5V SENSE5",
        "R58": "3.01k SENSE5 GND",
        "C500": "100uF +5V GND",
        "K1": "G5V-2-H1 +5V COIL_LOW OUT_L IN_L WET_L OUT_R IN_R WET_R",
    }.items():
        p = parts[ref]
        assert [p["part"].split()[0]] + [q["net"] for q in p["pins"]] == desc.split(), ref
    for r in ("R410", "R430", "R411", "R419", "R431", "R439"):
        assert parts[r]["part"].split()[0] == ("22.1k" if r.endswith("0") else "6.19k")


def cases():
    return itertools.product(
        ("C39", "C41"), (0.05, 1, 10, 100, 500), (80, 120.11), (2.5, 2.8), (0.2, 0.5), (2, 30)
    )


def deck(case, fine=False):
    rev, fall, c, v, knee, path = case
    r = MIN_R if rev == "C41" else 0
    # Ideal rail sink. Combined clamp model, no claim of current sharing.
    # Model input pin at the clamp knee plus the entire assumed slope drop.
    t = fall / 1000
    return f"""C41 externally imposed insert supply collapse
Vrail vcc 0 PWL(0 5.25 {t} 0)
R500 vcc ref 9100
R60 ref sense 2670
R501 sense 0 7320
C502bank ref 0 {c}u IC={v}
Bclamp ref vcc I=max(0,(v(ref)-v(vcc)-{knee})/{r + path})
Bamps amps 0 V=max(0,(v(ref)-v(vcc)-{knee})/{r + path})
Bpin pin 0 V=v(ref)-{r}*v(amps)
.options reltol=1e-6 abstol=1e-11
.tran {t / (8000 if fine else 2000)} {t * 1.01} uic
.meas tran peak_A MAX v(amps) TO={t * 1.01}
.meas tran charge_C INTEG v(amps) FROM=0 TO={t}
.meas tran rail_zero_ref_V FIND v(ref) AT={t}
.meas tran rail_zero_pin_V FIND v(pin) AT={t}
.end
"""


def run(case, fine=False):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "reference.cir"
        path.write_text(deck(case, fine))
        p = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, check=True)
        log = (p.stdout + p.stderr).lower()
        assert "aborted" not in log
        result = dict(zip(PARAMS, case, strict=True))
        for key in RESULTS:
            m = re.search("^" + key.lower() + r"\s*=\s*([-0-9.e+]+)", log, re.M)
            assert m, (key, log[-700:])
            result[key] = float(m[1])
        return result


def ramps(spice, save):
    file = ROOT / "collapse.csv"
    if spice:
        with ThreadPoolExecutor(4) as pool:
            live = list(pool.map(run, cases()))
        if save:
            write(file, live)
    with file.open() as stream:
        rows = list(csv.DictReader(stream))
    pins = {"C39": [], "C41": []}
    peaks = {"C39": [], "C41": []}
    for i, (case, row) in enumerate(zip(cases(), rows, strict=True)):
        assert [row[k] for k in PARAMS] == list(map(str, case))
        data = {k: float(row[k]) for k in RESULTS}
        rev, fall, c, initial, knee, path = case
        resistance = MIN_R if rev == "C41" else 0
        peak = data["peak_A"]
        pin = data["rail_zero_pin_V"]
        ref = data["rail_zero_ref_V"]
        assert 0 < peak <= (initial - knee) / (path + resistance) + 1e-6
        assert 0 < data["charge_C"] < c * 1e-6 * initial
        assert abs(pin - (ref - resistance * max(0, ref - knee) / (path + resistance))) < 0.0001
        if spice:
            for k in RESULTS:
                assert math.isclose(live[i][k], data[k], rel_tol=0.001, abs_tol=1e-10)
            if rev == "C41" and initial == 2.8 and knee == 0.2 and path == 2:
                fine = run(case, True)
                for k in RESULTS:
                    assert math.isclose(fine[k], data[k], rel_tol=0.002, abs_tol=1e-10)
        peaks[rev].append(peak)
        pins[rev].append(pin)
    assert max(peaks["C41"]) < 0.006 and max(peaks["C39"]) > 0.01
    return {
        rev: dict(
            zero_rail_over_500mV=sum(x > 0.5 for x in pins[rev]),
            max_pin_with_rail_zero_V=max(pins[rev]),
            cases=len(p),
            over_10mA=sum(x > 0.01 for x in p),
            max_mA=round(max(p) * 1000, 4),
        )
        for rev, p in peaks.items()
    }


def decay():
    # Unpowered, unloaded voltage divider networks with no clamp credit.
    # An illustrative linear network only. Validity ends at clamp conduction.
    def example(coil):
        g = 1 / 9100
        G = np.array([[g + 1 / 8000 + coil, -g], [-g, g + 1 / 9990]])
        a = -np.diag([1 / 124.83e-6, 1 / 120.11e-6]) @ G

        def state(t):
            return expm(t * a) @ np.array([5.25, 2.8])

        def crossing(v):
            return brentq(lambda t: state(t)[0] - v, 0, 5)

        return dict(
            to_4V351_ms=round(crossing(4.351) * 1000, 4),
            to_4V55_ms=round(crossing(4.55) * 1000, 4),
            rail_at_5ms_V=round(state(0.005)[0], 5),
            bias_at_5ms_V=round(state(0.005)[1], 5),
        )

    return {name: example(g) for name, g in [("open", 0), ("wet_cold", 1 / 136.47), ("wet_hot", 1 / 229)]}


def check(spice, save):
    population()
    vref = 5.25 * 9990 * 1.002 / (9100 * 0.998 + 9990 * 1.002)
    assert vref < 2.8
    # 200 mV allowance for negative excursion at the other end of R542.
    peak = 3.0 / MIN_R
    assert peak < 0.007
    noise = math.sqrt(4 * 1.380649e-23 * 298.15 * MAX_R)
    # Flat 20 Hz to 20 kHz integration, no attenuation from C411 or ADC load.
    gain = {name: 1 + r / 22100 for name, r in (("main", 3095), ("send", 6190))}
    return dict(
        max_ideal_reference_V=round(vref, 5),
        max_contribution_mA=round(peak * 1000, 4),
        resistor_mW=round(peak * 3000, 4),
        noise_nV_rtHz=round(noise * 1e9, 4),
        added_uVrms={k: round(noise * v * math.sqrt(19980) * 1e6, 4) for k, v in gain.items()},
        increase_dB_vs_10nV=round(10 * math.log10(1 + (noise / 1e-8) ** 2), 4),
        decay=decay(),
        ramps=ramps(spice, save),
    )
