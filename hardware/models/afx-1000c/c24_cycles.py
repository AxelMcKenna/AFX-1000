"""Check intermittent FAULT_N and READY delay against the C24 schematic."""

import itertools
import math
import re
import subprocess
import tempfile
from pathlib import Path

from c24_design import contract
from c24_power import ERROR, FRACTION_MAX, FRACTION_MIN

PATTERNS = ((10, 10), (100, 100), (200, 100), (400, 200), (500, 500), (900, 100))
CORNERS = {
    # R10, R9, C11, low-state voltage, leakage per path, reference fraction, offset
    "fast": (98500, 10150, 4.15e-6, 0, 1e-6, FRACTION_MAX, ERROR),
    "typ": (100000, 10000, 4.7e-6, 0, 0, 36.5 / 136.5, 0),
    "slow": (101500, 10150, 5.17e-6, 0.18, -1e-6, FRACTION_MIN, -ERROR),
}


def pulse(edge, on_ms, off_ms, spice):
    r, pull, cap, low, leak, fraction, offset = CORNERS[edge]
    star, series = 4.5, 2233
    # 'warn' low is forced. When released both input and flag leakage load R9.
    start = star - (r + 2 * pull) * leak
    floor = low - r * leak
    threshold = star * fraction + offset + series * leak
    a = math.exp(-on_ms / (1000 * r * cap))
    b = math.exp(-off_ms / (1000 * (r + pull) * cap))
    # Limit of trough[n+1] = floor + (start + (trough[n]-start)*b - floor)*a.
    trough = (floor * (1 - a) + a * (1 - b) * start) / (1 - a * b)
    margin = trough - threshold
    assert abs(margin) > 1e-4
    if spice:
        # Keep injecting after a theoretical trip to check the free-running RC
        # fixed point. The physical latch would have interrupted this sequence.
        period = (on_ms + off_ms) / 1000
        stop = (math.ceil(10 / period) + 1) * period
        with tempfile.TemporaryDirectory() as work:
            deck = Path(work) / "repeat.cir"
            deck.write_text(f"""C24 interrupted flag. No latch feedback.
Vcc star 0 {star}
Vlow lo 0 {low}
Vrun drv 0 PULSE(0 1 0 10n 10n {on_ms}m {period})
Ssink warn lo drv 0 sw
.model sw sw(ron=0.01 roff=1e12 vt=0.5 vh=0.1)
Rpull star warn {pull}
Iflag warn 0 {leak}
R10 warn hold {r}
C11 star hold {cap}
R14 hold tin {series}
Iinput tin 0 {leak}
Bref margin 0 V=v(tin)-({star * fraction + offset})
.tran 0.25m {stop}
.meas tran trough MIN v(margin) FROM={stop - period} TO={stop}
.end
""")
            log = subprocess.check_output(["ngspice", "-b", deck], text=True, stderr=subprocess.STDOUT)
            result = re.search(r"^trough\s*=\s*([-+0-9.eE]+)", log, re.M)
            if not result or abs(float(result[1]) - margin) > 0.0001:
                raise ValueError((edge, on_ms, off_ms, margin, log[-500:]))
    return round(1000 * margin, 3)


def check(spice=False):
    parts = {p["ref"]: p for p in contract()}
    assert [x["net"] for x in parts["U3"]["pins"]].count("READY") == 2
    assert [parts[r]["part"] for r in ("R8", "R13", "C10")] == ["470k 1%", "2.2k 1%", "1u 16V X7R"]
    margins = {f"{a}/{b}": {k: pulse(k, a, b, spice) for k in CORNERS} for a, b in PATTERNS}
    assert all(v > 0 for v in margins["100/100"].values())
    assert all(v < 0 for v in margins["900/100"].values())
    times = []
    for sign, uf in itertools.product((-1, 1), (0.8, 1.2)):
        # High and low RC/threshold corners at a constant 4.5 V. Treat
        # the end-point leakage specification as an assumed DC bias.
        r = 470000 * (1 + 0.015 * sign)
        bias = sign * 2e-6
        target = 4.5 - r * bias
        threshold = (3.15 if sign > 0 else 1.55) + 2233 * bias
        times.append(-1e-3 * uf * r * math.log1p(-threshold / target))
    assert min(times) < 125 and max(times) > 630
    return {
        "steady_minimum_margin_mV": margins,
        "no_trip": sum(v > 0 for values in margins.values() for v in values.values()),
        "ready_from_step_ms": [round(t, 3) for t in (min(times), max(times))],
        "example_off_ms_to_121p8mV": round(110000 * 4.7e-3 * math.log(3.3 / 0.1218), 3),
    }


if __name__ == "__main__":
    print(check(True))
