"""Run from the model directory with python3 -m c09.firmware.calibrate MEASUREMENTS.csv."""

import csv
import sys
from pathlib import Path

from c07.firmware.calibrate import header

if __name__ == "__main__":
    with Path(sys.argv[1]).open() as data:
        result = header(csv.DictReader(data))
    Path(__file__).with_name("Trim.h").write_text(result)
