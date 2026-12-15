"""Use KiCad to check every unchanged pad and signal route against C16."""

import json
import sys
from pathlib import Path

from c16_inspect import compare
from c17_design import AUDIO, prior

if __name__ == "__main__":
    print(
        json.dumps(
            compare(
                Path(sys.argv[1]),
                AUDIO,
                prior.AUDIO,
                {
                    "/" + n
                    for n in "A24 SHUNT MID_OK MID_SENSE OV_SENSE VMID BIAS_FIRST BIAS_FILTERED LINE_BIAS GND +3V3 TIMER_VDD".split()
                },
                set("U34 U37 R65 R66 R67 R68 R69 R70 R71 R72 C57 C58 C59 C60".split()),
                {("U29", "3"), ("U29", "5"), ("U33", "6")},
            )
        )
    )
