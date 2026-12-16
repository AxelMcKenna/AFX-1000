"""Run the linked C53 newlib hooks on an emulated ARM core. No board I/O."""

import argparse
import json
import random
import runpy
import subprocess
from pathlib import Path

from unicorn import UC_ARCH_ARM, UC_MODE_MCLASS, UC_MODE_THUMB, Uc
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP

BASE = Path(__file__).resolve().parents[2]
MASK = 0xFFFFFFFF


def check(c44, c49, c53):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    compare = runpy.run_path(str(BASE / "c49/firmware/check_image.py"))["check"]
    reference = compare((c44, c49))
    result = compare((c44, c53), "c53")
    assert reference["data_sha256"] == result["data_sha256"]
    headers = subprocess.check_output(["arm-none-eabi-readelf", "-lW", c53], text=True)
    loads = [line.split() for line in headers.splitlines() if line.strip().startswith("LOAD ")]
    executable = [row for row in loads if "E" in "".join(row[6:-1])]
    assert len(executable) == 1 and executable[0][6:-1] == ["R", "E"]
    assert int(executable[0][2], 16) == 0x24000000
    symbols = subprocess.check_output(["arm-none-eabi-nm", c53], text=True)
    sym = {row[2]: int(row[0], 16) for line in symbols.splitlines() if len(row := line.split()) == 3}
    start, end = sym["__c53_heap_begin"], sym["__c53_heap_limit"]
    assert sym["__live_end"] == start == 0x30025800 and end == 0x30048000
    size = end - start

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    # Mirror reset-time initialized data and BSS, without running board startup.
    blob = c53.with_suffix(".bin").read_bytes()
    cpu.mem_map(0x24000000, 0x78000)
    cpu.mem_write(0x24000000, blob[:0x78000])
    cpu.mem_map(0x20000000, 0x20000)
    cpu.mem_write(sym["_sdata"], bytes(cpu.mem_read(sym["_sidata"], sym["_edata"] - sym["_sdata"])))
    cpu.mem_map(0x30008000, 0x40000)
    live = blob[0x80000 : 0x80000 + start - sym["__live_start"]]
    cpu.mem_write(sym["__live_start"], live)

    def word(address):
        return int.from_bytes(cpu.mem_read(address, 4), "little")

    def call(name, a=0, b=0):
        stop = 0x24077000
        for reg, val in [
            (UC_ARM_REG_R0, a),
            (UC_ARM_REG_R1, b),
            (UC_ARM_REG_LR, stop | 1),
            (UC_ARM_REG_SP, sym["_estack"]),
        ]:
            cpu.reg_write(reg, val & MASK)
        cpu.emu_start(sym[name] | 1, stop, count=50000)
        assert cpu.reg_read(UC_ARM_REG_PC) == stop and cpu.reg_read(UC_ARM_REG_SP) == sym["_estack"], name
        return cpu.reg_read(UC_ARM_REG_R0)

    reent = word(sym["_impure_ptr"])
    assert sym["_sdata"] <= reent < sym["_edata"]
    current = start
    rejected = 0
    requests = [0, -1, -(1 << 31), (1 << 31) - 1, size + 1, size, 0, 1, -1, 2, 1, -size, 0]
    for change in requests:
        cpu.mem_write(reent, bytes(4))
        previous = call("_sbrk_r", reent, change)
        if start <= current + change <= end:
            assert previous == current
            current += change
        else:
            assert previous == MASK and word(reent) == 12  # ENOMEM on pinned newlib
            rejected += 1
        assert call("_sbrk", 0) == current
    assert current == start

    # Exercise the actual malloc path. A failed allocation must preserve live
    # storage, allow reuse and leave the adjacent reverb tables untouched.
    first = call("malloc", 4096)
    assert start <= first <= end - 4096 and first % 8 == 0
    marker = bytes(range(256)) * 16
    cpu.mem_write(first, marker)
    cpu.mem_write(reent, bytes(4))
    assert call("malloc", size) == 0 and word(reent) == 12
    assert cpu.mem_read(first, len(marker)) == marker
    call("free", first)
    second = call("malloc", 4096)
    assert second == first
    call("free", second)
    # Vary sizes and free order. Check every live allocation on retirement.
    rng = random.Random(53)
    active = {}
    failures = 0
    high = start
    operations = 2048

    def retire(address):
        data = active.pop(address)
        assert cpu.mem_read(address, len(data)) == data
        call("free", address)

    for i in range(operations):
        if active and rng.randrange(5) < 2:
            retire(rng.choice(list(active)))
        else:
            count = rng.randrange(1, 16385)
            cpu.mem_write(reent, bytes(4))
            ptr = call("malloc", count)
            if ptr:
                assert start <= ptr <= end - count and ptr % 8 == 0
                assert all(ptr + count <= addr or addr + len(data) <= ptr for addr, data in active.items())
                active[ptr] = (i.to_bytes(2, "little") * ((count + 1) // 2))[:count]
                cpu.mem_write(ptr, active[ptr])
            else:
                assert word(reent) == 12
                failures += 1
        cursor = call("_sbrk", 0)
        assert start <= cursor <= end and all(addr + len(data) <= cursor for addr, data in active.items())
        high = max(high, cursor)
    for address in list(active):
        retire(address)
    assert failures and high - start >= size * 0.95
    assert cpu.mem_read(sym["__live_start"], len(live)) == live
    for name in ("_read", "_write", "_fstat", "_lseek", "_close", "_isatty"):
        cpu.mem_write(sym["errno"], bytes(4))
        assert call(name) == (0 if name == "_isatty" else MASK)
        assert word(sym["errno"]) == 9  # EBADF
    assert call("_getpid") == 1 and call("_kill", 1, 6) == MASK and word(sym["errno"]) == 88
    return dict(
        **result,
        startup=runpy.run_path(str(Path(__file__).with_name("boot.py")))["check"](c53),
        heap_bytes=size,
        requests=len(requests),
        rejected=rejected,
        malloc_failure_and_reuse=True,
        stress_operations=operations,
        stress_allocation_failures=failures,
        stress_high_water_bytes=high - start,
        executable_segment="R E",
        live_bytes_preserved=len(live),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for profile in ("c44", "c49", "c53"):
        p.add_argument(profile, type=Path)
    print(json.dumps(check(**vars(p.parse_args())), indent=2))
