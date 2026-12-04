"""Verify the LT3090 SET input against its feedback filter in KiCad."""
import argparse
from pathlib import Path

from hardware.fabrication.verify_power_pad_joins import verify


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path, help="Revision 649 PCB")
    parser.add_argument("board", type=Path, help="Revision 650 PCB")
    args = parser.parse_args()
    result = verify(args.parent, args.board, [("P_U11:4", "P_C55:1")])
    print(f"Verified {result['native_opens']} opens after independent refill")
