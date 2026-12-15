"""Compare the C43 ARM image and packed tables to the verified C33 baseline."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def check(files):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    images = []
    for profile, elf in zip(("c33", "c43"), files, strict=True):
        data = json.loads(
            subprocess.check_output([sys.executable, ROOT / "c09/firmware/check_image.py", elf])
        )
        if data != json.loads((ROOT / profile / "firmware/build-check.json").read_text()):
            raise ValueError(f"Unexpected {profile} section map or image checksum")
        images.append(elf.with_suffix(".bin").read_bytes())
    earlier, new = images
    if earlier[:0x78000] == new[:0x78000] or earlier[0x80000:] != new[0x80000:]:
        raise ValueError("Expected a changed application and byte-identical packed data")
    return dict(
        bytes=len(new),
        sha256=hashlib.sha256(new).hexdigest(),
        same_data_bytes=len(new) - 0x80000,
        data_sha256=hashlib.sha256(new[0x80000:]).hexdigest(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("c33", type=Path)
    p.add_argument("c43", type=Path)
    a = p.parse_args()
    print(json.dumps(check((a.c33, a.c43)), indent=2))
