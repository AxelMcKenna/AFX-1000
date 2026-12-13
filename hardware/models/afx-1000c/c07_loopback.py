"""Run a repeatable F06 host calibration experiment in a temporary directory."""

import csv
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from c07.firmware.calibrate import header

BASE = Path(__file__).resolve().parent / "c07"


def experiment(root, build):
    levels = json.loads((BASE / "levels.json").read_text())
    args = [
        str(levels[mode][k]) for mode in ("master", "send") for k in ("nominal_v", "adc_gain", "output_gain")
    ]
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp)
        for name in ["Insert.h", "loopback.cpp"]:
            shutil.copy(BASE / "firmware" / name, d)

        def run():
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O3",
                    "-DRMX_EMBEDDED_COMPRESSED_KERNELS=1",
                    "-I",
                    root / "hardware/firmware/full_engine/include",
                    "-I",
                    root / "include",
                    "-I",
                    root,
                    d / "loopback.cpp",
                    build / "librmx_full_core.a",
                    "-o",
                    d / "loop",
                ],
                check=True,
            )
            text = subprocess.check_output([d / "loop", *args], text=True)
            return list(csv.DictReader(text.splitlines()))

        trim = d / "Trim.h"
        trim.write_text("inline constexpr float c07Trim[2][2]={{1,1},{1,1}};\n")
        before = run()
        trim.write_text(header(before))
        after = run()
        for a, b in zip(before, after, strict=True):

            def error(r):
                return 20 * math.log10(float(r["wet_v"]) / float(r["dry_v"]))

            print(a["mode"], a["channel"], f"{error(a):+.3f} dB -> {error(b):+.5f} dB")
            assert abs(error(b)) < 0.001


if __name__ == "__main__":
    experiment(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
