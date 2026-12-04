"""Reproduce the physical land join and saved copper with KiCad's Python bindings."""
import argparse
from pathlib import Path

from hardware.fabrication.verify_power_pad_joins import verify

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    result = verify(args.parent, args.candidate, [("M_U12:11", "M_J4:2")])
    print(f"Verified {result['native_opens']} opens and reproduced the saved copper")
