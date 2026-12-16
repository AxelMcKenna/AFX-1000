"""Run C53 reset through engine preparation, with hardware calls replaced at their entry points."""

import argparse
import hashlib
import json
import struct
import subprocess
from pathlib import Path

from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_THUMB, UC_PROT_READ, Uc
from unicorn.arm_const import (
    UC_ARM_REG_C1_C0_2,
    UC_ARM_REG_FPEXC,
    UC_ARM_REG_LR,
    UC_ARM_REG_PC,
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_R2,
    UC_ARM_REG_SP,
    UC_CPU_ARM_MAX,
)

LOCAL = "(anonymous namespace)::"
ALLOC = "rmx::FixedArena::do_allocate(unsigned int, unsigned int)"
FAIL = LOCAL + "initializationFailed()"
LED = "daisy::DaisySeed::SetLed(bool)"
CONFIG = "daisy::DaisySeed::SetAudioSampleRate(daisy::SaiHandle::Config::SampleRate)"
WRITE = "daisy::GPIO::Write(bool)"
TABLES = "panel::restoreTables()"
KERNELS = "rmx::sample_reader::initializeTable()"
READY = "rmx::sample_reader::" + LOCAL + "ready"
RAM = (
    (0x24000000, 0x78000),
    (0x20000000, 0x20000),
    (0x30000000, 0x48000),
    (0x38800000, 0x1000),
    (0xC0000000, 0x4000000),
)


def trial(sym, blob, scenario, sweep=False):
    # Unicorn 2.1.4's M7 model rejects VMOV.F64. Use the generic Thumb core
    # with double precision. Clocks, peripherals and interrupts are not modeled.
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.ctl_set_cpu_model(UC_CPU_ARM_MAX)
    cpu.reg_write(UC_ARM_REG_C1_C0_2, 0xF00000)
    cpu.reg_write(UC_ARM_REG_FPEXC, 0x40000000)
    for base, length in RAM:
        cpu.mem_map(base, length)
        cpu.mem_write(base, b"\xa5" * length)
    cpu.mem_write(0x24000000, blob[:0x78000])
    cpu.mem_map(0x90040000, 0xD0000, UC_PROT_READ)
    flash = bytearray(blob)
    if scenario in ("reverb", "checksum", "kernel"):
        flash[{"reverb": 0x80000, "checksum": 0x9FFFC, "kernel": 0xA0000}[scenario]] ^= 1
    cpu.mem_write(0x90040000, bytes(flash))
    sp, reset = struct.unpack_from("<II", blob)
    assert sp == sym["_estack"] and reset == sym["Reset_Handler"] | 1
    cpu.reg_write(UC_ARM_REG_SP, sp)
    begin, end = sym["__live_start"], sym["__live_end"]
    live = blob[0x80000 : 0x80000 + end - begin]
    hz = {"clock": 180000000, "slow": 200000000}.get(scenario, 240000000)
    stubs = {
        "daisy::DaisySeed::Init(bool)": 0,
        "rmx::embedded::BoardIO::initialize()": int(scenario != "io"),
        "daisy::System::GetTickFreq()": hz,
        WRITE: 0,
    }
    events = []
    writes = []
    damaged = False
    skip = False

    def word(name, size=4):
        return int.from_bytes(cpu.mem_read(sym[name], size), "little")

    def hook(uc, addr, size, name):
        nonlocal skip, damaged
        if name == ALLOC and skip:
            skip = False
            return
        if name == "memcmp":
            if not damaged and uc.reg_read(UC_ARM_REG_R0) == begin:
                assert uc.reg_read(UC_ARM_REG_R2) == len(live)
                assert cpu.mem_read(begin, len(live)) == live
                uc.mem_write(end - 1, bytes([live[-1] ^ 1]))
                damaged = True
            return
        events.append(name)
        if name in stubs:
            if name == WRITE:
                # Pinned C53 debug layout: offset of BoardIO::permit, checked
                # against the first pin configured by BoardIO::initialize.
                assert uc.reg_read(UC_ARM_REG_R0) == sym[LOCAL + "io"] + 0xE8
                writes.append(uc.reg_read(UC_ARM_REG_R1))
            uc.reg_write(UC_ARM_REG_R0, stubs[name])
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        elif name not in (FAIL, TABLES, KERNELS, "main", "__cxa_throw"):
            uc.emu_stop()

    watched = [*stubs, "main", TABLES, KERNELS, FAIL, LED, CONFIG, "std::terminate()", "abort", "_exit"]
    if scenario == "copy":
        watched.append("memcmp")
    if sweep:
        watched.extend([ALLOC, "__cxa_throw"])
    for name in watched:
        cpu.hook_add(UC_HOOK_CODE, hook, name, sym[name], sym[name])

    def run(address):
        cpu.emu_start(address | 1, 0, timeout=60_000_000)
        pc = cpu.reg_read(UC_ARM_REG_PC)
        assert events and pc == sym[events[-1]], (scenario, hex(pc), events[-5:])
        for var in ("requestProcessing", "permitOutput"):
            assert word(LOCAL + var, 1) == 0
        return events[-1]

    def failed():
        assert events[-3:] == [FAIL, WRITE, LED] and writes == [0], (scenario, events[-5:], writes)
        assert word(LOCAL + "fault", 1) == 1 and cpu.reg_read(UC_ARM_REG_R1) == 1
        assert word(LOCAL + "audioHeapBytes") == 0

    stop = run(reset)
    assert events[0] == "main"
    if scenario not in ("normal", "slow"):
        failed()
        assert (TABLES in events) == (scenario not in ("io", "clock"))
        assert (KERNELS in events) == (scenario == "kernel")
        assert damaged == (scenario == "copy")
        assert not word(READY, 1) and not word(LOCAL + "engine")
        return

    faults = 0
    while stop == ALLOC:
        # Fork this exact allocator call. Run the unmodified throw and unwind
        # path, then restore all mutable RAM and registers and let it succeed.
        registers = cpu.context_save()
        ram = [bytes(cpu.mem_read(base, length)) for base, length in RAM]
        count = len(events)
        assert not writes
        cpu.reg_write(UC_ARM_REG_R1, 64 * 1024 * 1024)
        skip = True
        run(sym[ALLOC])
        failed()
        assert events[count] == "__cxa_throw"
        faults += 1
        del events[count:]
        writes.clear()
        cpu.context_restore(registers)
        for (base, _), data in zip(RAM, ram, strict=True):
            cpu.mem_write(base, data)
        del ram, data
        skip = True
        stop = run(sym[ALLOC])
    assert stop == CONFIG and not writes and FAIL not in events and not word(LOCAL + "fault", 1)
    assert word(READY, 1) == 1 and cpu.mem_read(begin, len(live)) == live
    assert word(LOCAL + "engine") == sym[LOCAL + "engineStorage"]
    assert word(LOCAL + "controls") == sym[LOCAL + "controlStorage"]
    assert 0 < word(LOCAL + "audioHeapBytes") < 60 * 1024 * 1024
    if sweep:
        assert faults == 85
    assert end <= word("_sbrk::next") <= sym["__c53_heap_limit"]
    return dict(audio_bytes=word(LOCAL + "audioHeapBytes"), heap_bytes=word("_sbrk::next") - end), faults


def check(elf):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    blob = elf.with_suffix(".bin").read_bytes()
    record = json.loads(Path(__file__).with_name("build-check.json").read_text())[elf.stem]
    assert hashlib.sha256(blob).hexdigest() == record["sha256"]
    nm = subprocess.check_output(["arm-none-eabi-nm", "-C", elf], text=True)
    sym = {r[2]: int(r[0], 16) for line in nm.splitlines() if len(r := line.split(maxsplit=2)) == 3}
    cases = ["io", "clock", "reverb", "checksum", "copy", "kernel"]
    for case in cases:
        trial(sym, blob, case)
    normal, count = trial(sym, blob, "normal", sweep=True)
    slow, _ = trial(sym, blob, "slow")
    assert normal == slow
    return dict(**normal, timer_MHz=[200, 240], fault_cases=cases, allocation_failures=count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elf", type=Path)
    print(json.dumps(check(parser.parse_args().elf), indent=2))
