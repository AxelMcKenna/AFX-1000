"""Compare the linked C49 callback and packed data with the C44 reference."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]


def check(files, candidate="c49"):
    if candidate not in ("c49", "c53"):
        raise ValueError(candidate)
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    images = []
    for profile, elf in zip(("c44", candidate), files, strict=True):
        record = json.loads(
            subprocess.check_output([sys.executable, BASE / "c09/firmware/check_image.py", elf])
        )
        if record != json.loads((BASE / profile / "firmware/build-check.json").read_text()):
            raise ValueError(f"Unexpected {profile} image or section map")
        asm = subprocess.check_output(["arm-none-eabi-objdump", "-dC", elf], text=True)
        callback = asm.split("<(anonymous namespace)::audio(float const* const*, float**, unsigned int)>:\n")[
            1
        ].split("\n\n", 1)[0]
        for name, count in [
            ("GetUs", 2 if profile == "c44" else 0),
            ("GetTick", 2 if profile == candidate else 0),
        ]:
            assert callback.count(f"<daisy::System::{name}()>") == count, (profile, name)
        if profile == candidate:
            # The HAL defaults to a weak no-op. Verify the actual linked DMA
            # half-transfer path and a strong replacement from the application.
            hook = "HAL_ADC_ConvHalfCpltCallback"
            obj = subprocess.check_output(["arm-none-eabi-nm", elf], text=True)
            assert any(line.endswith(" T " + hook) for line in obj.splitlines())
            dma = asm.split("<ADC_DMAHalfConvCplt>:\n")[1].split("\n\n", 1)[0]
            assert dma.count(f"<{hook}>") == 1
            save = asm.split("<rmx::embedded::Calibration::save(unsigned short, unsigned short)>:\n")[
                1
            ].split("\n\n", 1)[0]
            assert save.count("<daisy::QSPIHandle::EraseSector(") == 1
            assert save.count("<daisy::QSPIHandle::WritePage(") == 1
            assert "<daisy::QSPIHandle::Write(" not in save
            main = asm.split("<main>:\n")[1].split("\n\n", 1)[0]
            assert main.count("<daisy::System::GetTickFreq()>") == 1
        images.append(elf.with_suffix(".bin").read_bytes())
    old, new = images
    assert old[:0x78000] != new[:0x78000] and old[0x80000:] == new[0x80000:]
    return dict(
        application_sha256=hashlib.sha256(new).hexdigest(),
        same_data_bytes=len(new) - 0x80000,
        data_sha256=hashlib.sha256(new[0x80000:]).hexdigest(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("c44", type=Path)
    p.add_argument("c49", type=Path)
    a = p.parse_args()
    print(json.dumps(check((a.c44, a.c49)), indent=2))
