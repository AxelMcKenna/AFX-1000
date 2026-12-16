# C53 Home · Startup and memory review

**Review candidate only.** The 129k drawings retain C49 as their firmware reference. C49 has a known startup fault. Use the separate C53 candidate for review of the correction. Neither image is cleared for flashing or powered use. This change adds no parts.

## Why a failed allocation could stop startup silently

During engine setup, the firmware catches `std::bad_alloc` to withdraw the relay request and signal a fault. The original C49 and first C53 binaries reached `std::terminate()` instead when the first factory drum allocation failed in emulation. The pinned compiler's nano C++ library puts `__cxa_throw` in a region marked `cantunwind`. The handler in `main` cannot be reached from there. This test forced memory exhaustion. It does not establish a failure under normal load or a relay transition.

The C53 linker now selects the full target `libstdc++.a` before the SDK libraries while keeping newlib-nano for C. The linked `__cxa_throw` has an unwind entry. This costs 40,928 bytes of application SRAM. The image occupies 451,712 of 491,520 bytes in that region, leaving **39,808 bytes**. The ordinary heap, audio arena and stack are in separate regions.

### Reset through audio setup

The test starts at the packed reset vector with a nonzero RAM pattern. It runs the linked data copy, BSS clear, constructors, table checks, sample generation, control construction and engine preparation. It stops on entry to the sample-rate setter or the first fault LED call.

| Case | Result in the emulator |
| --- | --- |
| Both supported timer rates, 200 and 240 MHz | Reached audio configuration with the processing request off. The engine reported 36,739,472 bytes in the 60 MiB audio arena. The ordinary heap cursor advanced 1,096 bytes. These readings are before audio starts. |
| Board initialization fails or the timer reports 180 MHz | Entered the initialization fault handler before table restoration. |
| One flipped bit in the reverb data, its checksum, or the RAM copy before comparison | Stopped before kernel decoding. |
| One flipped bit at the start of the compressed sample kernels | Stopped before engine construction. |
| One oversized request at each of 85 audio allocations at 240 MHz | All 85 threw, reached the fault handler, wrote the permit GPIO low and requested the fault LED. The processing request stayed off. |

For each allocation the test saves the registers and writable memory, substitutes a 64 MiB request into the real 60 MiB arena, checks the fault path and restores the state for the original request. It checks the GPIO object against the pinned BoardIO layout. The 200 MHz case runs without injected failures.

The startup test uses Unicorn's general Thumb CPU with double precision. Its Cortex-M7 model rejected a double-precision instruction in this build. Board setup, controller I/O initialization, GPIO output and the timer frequency use test doubles. Flash is a read-only memory mapping. This covers firmware decisions after the processor can run. It cannot establish bootloader behavior, physical relay state, cache or interrupt behavior, execution time or the ability of the supply to reach operating voltage.

### Audio data at the handoff

A separate comparison of the pinned C49 and revised C53 images used the same 240 MHz response, 0xA5 RAM fill and unmodified requests. At entry to `DaisySeed::SetAudioSampleRate`, both runs had byte-identical data across the two regions below. The automated test checks allocation totals and table restoration. These additional SHA-256 readings are from the comparison run with Unicorn 2.1.4.

| SDRAM address | Length in bytes | SHA-256 in both images |
| --- | ---: | --- |
| 0xC0000000, full audio arena including unused bytes | 62,914,560 | `8bc4906874b6b6c35ae2d3445c13b757c414e2ac0b8b5928e7efbc4150a34e1d` |
| 0xC3C00000, decoded sample kernels | 278,916 | `909a3f7edc05d6052906e407437c37afa3a64f9a8b763c582ed94ec2bda1df61` |

This comparison covers the generated samples and filter data before the first block. It cannot verify the subsequent audio stream, converter or analogue path.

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

Compare with `c53_candidate` in the 129k kit report. The legacy builds still emit syscall and writable executable segment warnings. The startup test in `boot.py` runs as part of the image check. Compare its section against `c53_candidate.startup`. On a qualified fixture measure the actual heap and stack peaks, verify dry bypass after an allocation failure and test cold boot, sample loading, calibration recovery, peak callback time, noise, latency and distortion. A clean build cannot establish these results.
