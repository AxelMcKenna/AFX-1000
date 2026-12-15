"""Compare packed C09 images against their own ARM link outputs. No flashing."""

import hashlib
import json
import struct
import sys
import tempfile
import zlib
from pathlib import Path
from subprocess import check_output


def check(elf):
    blob = elf.with_suffix(".bin").read_bytes()
    assert len(blob) == 0xA0000 + 177540
    assert not any(blob[0x78000:0x80000])
    reset = struct.unpack_from("<I", blob, 4)[0]
    assert reset & 1 and 0x24000000 <= reset < 0x24078000
    assert zlib.crc32(blob[0x80000:0x9FFFC]) == struct.unpack_from("<I", blob, 0x9FFFC)[0]
    lines = check_output(["arm-none-eabi-objdump", "-h", elf], text=True).splitlines()
    sections = {}
    for i, line in enumerate(lines):
        fields = line.split()
        if not fields or not fields[0].isdigit():
            continue
        size, vma, lma = [int(x, 16) for x in fields[2:5]]
        flags = lines[i + 1]
        if "CODE" in flags:
            assert 0x24000000 <= vma and vma + size <= 0x24078000
        if "LOAD" not in flags or not size:
            continue
        offset = lma - 0x24000000
        if fields[1] == ".c09_live":
            assert offset == 0x80000 and vma == 0x30008000 and size <= 0x1FFFC
        elif fields[1] == ".c09_boot":
            assert offset == 0xA0000 and vma == 0x900E0000 and size == 177540
        else:
            assert 0 <= offset and offset + size <= 0x78000
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "section"
            check_output(
                [
                    "arm-none-eabi-objcopy",
                    "--dump-section",
                    fields[1] + "=" + str(target),
                    elf,
                    Path(td) / "copy",
                ]
            )
            assert target.read_bytes() == blob[offset : offset + size]
        sections[fields[1]] = size
    assert {".text", ".c09_live", ".c09_boot", ".isr_vector"} <= sections.keys()
    return dict(sha256=hashlib.sha256(blob).hexdigest(), bytes=len(blob), checked_bytes_by_section=sections)


if __name__ == "__main__":
    results = {Path(arg).stem: check(Path(arg)) for arg in sys.argv[1:]}
    assert results
    print(json.dumps(results, indent=2, sort_keys=True))
