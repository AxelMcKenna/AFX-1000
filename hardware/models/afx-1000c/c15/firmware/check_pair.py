"""Inspect paired application images built with the same pinned ARM tools. Does not flash."""

import argparse
import json
import re
from pathlib import Path
from subprocess import check_output


def verify(earlier, latest):
    root = Path(__file__).resolve().parents[2]
    for elf, revision in ((earlier, "c09"), (latest, "c15")):
        data = json.loads(check_output(["python3", root / "c09/firmware/check_image.py", elf]))
        if data != json.loads((root / revision / "firmware/build-check.json").read_text()):
            raise ValueError(
                f"{revision} binary or section mismatch. Review the compiler and source revision."
            )
    first, last = (p.with_suffix(".bin").read_bytes() for p in (earlier, latest))
    changes = [i for i, (a, b) in enumerate(zip(first, last, strict=True)) if a != b]
    if not changes or changes != list(range(changes[0], changes[0] + 4)):
        raise ValueError("Expected only the four-byte cold-start delay instruction to differ")
    address = 0x24000000 + changes[0]
    for elf, ms in ((earlier, 7500), (latest, 12500)):
        out = check_output(
            [
                "arm-none-eabi-objdump",
                "-d",
                f"--start-address={address}",
                f"--stop-address={address + 8}",
                elf,
            ],
            text=True,
        )
        if not re.search(rf"movw\s+r0, #{ms}\b", out) or "System5Delay" not in out:
            raise ValueError(f"Expected delay of {ms} ms at {address:#x}")
    return dict(only_changed_instruction=hex(address), old_ms=7500, new_ms=12500, packed_bytes=len(last))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python without optimisation")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("c09", type=Path)
    parser.add_argument("c15", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.c09, args.c15), indent=2))
