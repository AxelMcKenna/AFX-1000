"""Reproduce the LT3090 SHDN connection and saved copper in KiCad."""
import argparse
from pathlib import Path

from hardware.fabrication.verify_power_pad_joins import verify


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path, help="Revision 646 PCB")
    parser.add_argument("board", type=Path, help="Revision 647 PCB")
    args = parser.parse_args()
    result = verify(args.parent, args.board, [("P_U11:5", "P_C30:1")])
    print(f"Verified {result['native_opens']} open connections after independent refill")
