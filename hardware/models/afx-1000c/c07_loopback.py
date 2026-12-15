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


def experiment(root, build, profile="c07"):
    assert profile in ("c07", "c08", "c09")
    design = "c08" if profile == "c09" else profile
    levels = json.loads((BASE.parent / design / "levels.json").read_text())
    args = [
        str(levels[mode][k]) for mode in ("master", "send") for k in ("nominal_v", "adc_gain", "output_gain")
    ]
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp) / "c07/firmware"
        d.mkdir(parents=True)
        for name in ["Insert.h", "loopback.cpp"]:
            shutil.copy(BASE / "firmware" / name, d)

        def run():
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O3",
                    *(["-DAFX_C07=1", "-DAFX_C08=1"] if design == "c08" else []),
                    *(["-DAFX_C09=1"] if profile == "c09" else []),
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

        trim = Path(temp) / profile / "firmware/Trim.h"
        trim.parent.mkdir(exist_ok=True, parents=True)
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
    experiment(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), *sys.argv[3:])
