"""C09 QSPI container. First 480 KiB is the stock SRAM boot image."""

import struct
import sys
import zlib
from pathlib import Path

TABLES = """
    /* File offsets 0x80000 and 0xa0000 relative to the SRAM image origin.
       Flash the complete BIN at 0x90040000, never individual ELF sections. */
    .c09_live : AT(0x24080000)
    {
        __live_start = .;
        *(.rodata.*reverb*Controls*)
        *(.rodata.*reverb*Correction*)
        *(.rodata.*reverb*Gain*)
        . = ALIGN(4);
        __live_end = .;
    } > RAM_D2
    ASSERT(SIZEOF(.c09_live) > 0 && SIZEOF(.c09_live) <= 0x1fffc, "reverb slot")
    .c09_boot 0x900e0000 : AT(0x240a0000)
    {
        *(.rodata.*packedKernels*)
    } > QSPIFLASH
    ASSERT(SIZEOF(.c09_boot) == 177540, "unexpected kernel payload")
"""
mode, src, dest = sys.argv[1:]
if mode in ("script", "script-c53"):
    s = Path(src).read_text()
    assert s.count(".text :") == 1
    if mode == "script-c53":
        # In this image the vector table and C++ constructor lists are immutable.
        for section in (".isr_vector", ".preinit_array", ".init_array", ".fini_array"):
            if s.count(section + " :") != 1:
                raise ValueError("Unexpected SDK linker script at " + section)
            s = s.replace(section + " :", section + " (READONLY) :")
        anchor = "PROVIDE(end = .);"
        if s.count(anchor) != 1:
            raise ValueError("Missing SDK heap marker")
        s = s.replace(
            anchor,
            anchor
            + """
    .c53_heap (NOLOAD) : ALIGN(8)
    {
        __c53_heap_begin = .;
        . = ORIGIN(RAM_D2) + LENGTH(RAM_D2);
        __c53_heap_limit = .;
    } > RAM_D2
    ASSERT(__c53_heap_begin >= __live_end && SIZEOF(.c53_heap) > 0, "invalid C53 heap")
    ASSERT(__c53_heap_limit == 0x30048000, "unexpected D2 memory map")
""",
        )
    Path(dest).write_text(
        s.replace("*(.ARM.extab)", "*(.ARM.extab*)").replace(".text :", TABLES + "\n    .text :")
    )
elif mode == "pack":
    import subprocess
    import tempfile

    with tempfile.TemporaryDirectory() as folder:
        raw = Path(folder) / "image.bin"
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-S", src, raw], check=True)
        data = bytearray(raw.read_bytes())
    assert len(data) == 0xA0000 + 177540 and not any(data[0x78000:0x80000])
    assert 0x24000000 <= struct.unpack_from("<I", data, 4)[0] < 0x24078000
    struct.pack_into("<I", data, 0x9FFFC, zlib.crc32(data[0x80000:0x9FFFC]))
    Path(dest).write_bytes(data)
else:
    raise ValueError(mode)
