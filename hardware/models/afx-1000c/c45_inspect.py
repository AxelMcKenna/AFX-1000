"""Recheck W against native geometry and map all three boards."""

import json
import sys
from pathlib import Path

import c40_inspect
import c45_design

if __name__ == "__main__":
    print(
        json.dumps(
            c40_inspect.check(Path(sys.argv[1]), "--save" in sys.argv, c45_design, "c44", "C40", "C45")
        )
    )
