"""Independently check C44 passive decay with discrete ngspice elements."""

import csv
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def run(row):
    signs = [-1 if x == "-" else 1 for x in row["corner"]]
    values = [v * (1 + s * 0.002) for v, s in zip((4990, 3010, 9100, 2670, 7320), signs[:5], strict=True)]
    x, y, a, b, c = values
    init = 5.25 * (b + c) / (a + b + c)
    m, n = signs[-2:]
    deck = f"""Voltage decay
R57 rail sense5 {x}
R58 sense5 0 {y}
R500 rail ref {a}
R60 ref sense {b}
R501 sense 0 {c}
C500 rail 0 {100 + 20 * m}u ic=5.25
C501 rail 0 {0.1 + 0.01 * m}u ic=5.25
C30 rail 0 {0.1 + 0.01 * m}u ic=5.25
C502 ref 0 {100 + 20 * n}u ic={init}
C503 ref 0 {0.1 + 0.01 * n}u ic={init}
.tran 1m 4.1 0 1m uic
.meas tran rail_80ms_v find v(rail) at=80m
.meas tran ref_80ms_v find v(ref) at=80m
.meas tran rail_1s_v find v(rail) at=1
.meas tran ref_1s_v find v(ref) at=1
.meas tran rail_to_100mv_s when v(rail)=.1 fall=1
.meas tran ref_to_100mv_s when v(ref)=.1 fall=1
.end
"""
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "test.cir"
        src.write_text(deck)
        res = subprocess.run(["ngspice", "-b", src], capture_output=True, text=True, check=True)
    assert "aborted" not in (res.stdout + res.stderr).lower()
    return max(
        abs(float(v) - float(re.search("^" + k.lower() + r"\s*=\s*([-+\d.e]+)", res.stdout, re.M)[1]))
        for k, v in row.items()
        if k.startswith(("rail_", "ref_")) and "short" not in k
    )


def verify():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    with (Path(__file__).resolve().parent / "c45/decay.csv").open() as source:
        rows = list(csv.DictReader(source))
    with ThreadPoolExecutor(4) as pool:
        errors = list(pool.map(run, rows))
    # Voltage and time errors compared against 10 uV and 10 us respectively.
    assert len(errors) == 128 and max(errors) < 1e-5
    print("Checked 128 passive decay cases within 10 uV and 10 us")


if __name__ == "__main__":
    verify()
