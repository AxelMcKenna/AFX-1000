# C53 Home · SRAM allocation review

**Review candidate only.** The 129k drawings retain C49 as their firmware reference. C53 is a separate build for comparison. Neither image is cleared for flashing or powered use. This change adds no parts.

## Why bound the heap?

The C49 binary links the bare-metal library's default `_sbrk`. It advances the allocation cursor without checking the end of SRAM. A large request can appear to succeed and lead to an invalid write later. The 60 MiB audio arena in SDRAM has separate limits and cannot protect this heap. We have no evidence of a failure during a set.

C53 reserves the remainder of D2 SRAM at link time. Its ordinary heap starts immediately after 120,832 bytes of reverb data. The available range is **0x30025800 through 0x30047FFF**, or **138 KiB** before allocator overhead. The cursor may reach 0x30048000. Growth or shrinkage outside the range fails with `ENOMEM` and leaves the cursor unchanged. Only foreground code may use this allocator. The change does not make newlib interrupt-safe.

The application uses FatFs directly. The newlib hooks explicitly reject unsupported descriptor operations, signal delivery and OS entropy requests. The vector and constructor tables are marked read-only in the ELF. The one executable load segment now has read and execute permissions. These flags describe the image. The processor's memory protection settings are unchanged.

## One byte beyond the limit

A separate comparison ran the two linked `_sbrk` routines in fresh emulator instances. Each test queried the current cursor, requested 141,313 bytes, then queried the cursor again. No write was attempted through the returned address.

| Build | Starting cursor | Request result | Final cursor |
| --- | --- | --- | --- |
| C49 | 0x30025800 | 0x30025800, accepted | 0x30048001, out of range |
| C53 | 0x30025800 | 0xFFFFFFFF, failed | 0x30025800, unchanged |

## What passed

- C44 and C49 rebuild to their previous binary hashes. The 24 shared object files matched after stripping debug information in the comparison builds. C53 adds Runtime.o and has different linked executable code. Its 308,612 packed bytes from offset 0x80000 match C49, including reverb data and kernels. All three images are 832,900 bytes.
- The C53 image check inspects section placement, reset address, CRC, timer and ADC callbacks, calibration writes and executable segment flags. The archive build rejects compiler and linker diagnostics for this profile.
- Unicorn executes the linked Thumb routines with initialized data and zeroed BSS. Thirteen direct requests cover zero, exact capacity, both signed extremes, overflow and underflow. Six requests fail as expected. A 4 KiB allocation survives an oversized request and can be freed and reused.
- A deterministic sequence of 2,048 allocation and free operations reaches 141,272 of 141,312 heap bytes. All 436 failed allocations return the expected error. The test checks address ranges, alignment, overlap, stored contents and the adjacent reverb data. This deliberately stressful sequence gives no estimate of normal usage.

## Reproduce

Use Python 3.12 with `unicorn==2.1.4`, xPack Arm GCC 14.2.1 (20241119) and a built libDaisy at commit `f715e4875b2d28445d0c11a0a17f064a248f69d0`. The general firmware dependency file describes another toolchain. Set `LIBDAISY_DIR` to the absolute SDK path. Start at `hardware/firmware/full_engine` in the repository or `source/hardware/firmware/full_engine` in the archive.

```sh
set -eu
out=$(mktemp -d)
for profile in c44 c49 c53
do
    make -j4 PROFILE="$profile" LIBDAISY_DIR="$LIBDAISY_DIR" BUILD_DIR="$out/$profile"
done
python3 ../../models/afx-1000c/c53/firmware/check_image.py \
    "$out/c44/afx_1000c_c44.elf" "$out/c49/afx_1000c_c49.elf" "$out/c53/afx_1000c_c53.elf"
```

Compare with `c53_candidate` in the 129k kit report. The legacy builds still emit syscall and writable executable segment warnings. The emulator skips board startup, interrupts and peripherals. On a qualified fixture measure the actual heap and stack peaks, verify dry bypass after an allocation failure and test cold boot, sample loading, calibration recovery, peak callback time, noise, latency and distortion. A clean build cannot establish these results.
