"""Cross-check the offline trace screen with an exported ngspice deep interruption."""

import subprocess
import tempfile
from pathlib import Path

from c51 import restart

ROOT = Path(__file__).resolve().parent / "c51"


def fixture():
    deck = (
        (ROOT / "switch.cir")
        .read_text()
        .split(".tran ")[0]
        .replace("295m 5.35 295.001m", "286m 5.35 286.001m")
        .replace(".300-v(timer)", ".240-v(timer)")
    )
    deck += """
.control
tran 5u 620m 275m 5u
set wr_singlescale
wrdata trace.txt v(prot) v(on) v(main) v(deadline)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            ["ngspice", "-b"], cwd=tmp, input=deck, capture_output=True, text=True, check=True
        )
        assert "aborted" not in (result.stdout + result.stderr).lower()
        with (Path(tmp) / "trace.txt").open() as f:

            def records():
                for line in f:
                    t, *v = map(float, line.split())
                    yield [t * 1e6, *[x * 1000 for x in v]]

            return restart.inspect(records(), 5, 50, 1)
