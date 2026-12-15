# C49 · Audio deadline across timer rollover

**Engineering hold.** Use `PROFILE=c49` for C49 review builds. C44 is a historical reference. No flashing, power or manufacturing release is implied by these results.

## Why a healthy set could switch to dry

The pinned libDaisy version reads a 32-bit TIM2 counter. Its [GetUs implementation](https://github.com/electro-smith/libDaisy/blob/f715e4875b2d28445d0c11a0a17f064a248f69d0/src/per/tim.cpp#L197-L220) divides each absolute count by the number of ticks per microsecond. At 240 MHz the counter wraps every 17.896 s. At 200 MHz it wraps every 21.475 s. The scaled timestamps restart at zero well before a 32-bit microsecond counter would wrap.

C44 subtracts the scaled timestamps. A callback starting 500 µs before rollover and finishing 500 µs after it takes 1 ms. The old subtraction reports over 4,000 seconds. This crosses the 2,400 µs deadline, latches the fault, silences the block and withdraws the relay request and heartbeat. A wrap is only a problem if it happens **between** the two reads. Whether this occurs on a particular board depends on phase and callback load.

C49 subtracts the two **raw unsigned tick counts** first. The [clock helper](CallbackClock.h) converts that difference to µs, rounding up. At 240 MHz, 576,000 ticks are within budget and 576,001 are late. The timer rate is read once at startup. The two clock plans of the pinned [system code](https://github.com/electro-smith/libDaisy/blob/f715e4875b2d28445d0c11a0a17f064a248f69d0/src/sys/system.cpp) are accepted. Other reported rates inhibit startup. No change was made to sample rate, 128-frame blocks, stereo gain, limiter, control mapping, cold hold or permission logic.

## Reproduction

The [host regression](test.cpp) checks all starting offsets around a deadline-length wrap, a one-tick overrun, the full unsigned range endpoint and invalid clock configurations. It also synthesises a 1 ms callback at 375 blocks per second for 12 hours per clock, beginning at tick zero.

| Timer | Blocks | C44 false flags | C49 false flags |
| --- | ---: | ---: | ---: |
| 200 MHz | 16,200,000 | 754 | 0 |
| 240 MHz | 16,200,000 | 904 | 0 |

These are counts on a synthetic time series that keeps running after every flag. One actual latched fault would already interrupt processing. The test does not predict a field failure rate.

From a full checkout at `hardware/firmware/full_engine`, use ARM GCC 14.2.1 and a built libDaisy at `f715e4875b2d28445d0c11a0a17f064a248f69d0`. Set `LIBDAISY_DIR` to its absolute path. Use empty, separate build directories.

```sh
models=../../models/afx-1000c
g++ -std=c++20 -Wall -Wextra -Werror -O2 "$models/c49/firmware/test.cpp" -o /tmp/c49-clock
/tmp/c49-clock
make PROFILE=c44 LIBDAISY_DIR="$LIBDAISY_DIR"
make PROFILE=c49 LIBDAISY_DIR="$LIBDAISY_DIR"
python3 "$models/c49/firmware/check_image.py" build-c44/afx_1000c_c44.elf build-c49/afx_1000c_c49.elf
```

The [image check](check_image.py) compares ELF sections with the packed images, validates the vector, CRC and [reference hash](build-check.json), checks the timer calls in the disassembly and compares all 308,612 packed bytes from offset 0x80000. The C49 link uses 411,008 of 491,520 bytes of application SRAM and 63,193,476 of 67,108,864 bytes of SDRAM. The packed image is 832,900 bytes. Review the inherited RWX segment and newlib syscall warnings, bootloader placement and actual stack and heap headroom. The ordinary board verifier runs the host regression, stereo input and permission tests. It records the ARM reference separately and does not cross-compile.

## Bench evidence still required

- On a separately cleared prototype, verify the actual TIM2 frequency, increasing count, zero prescaler, 0xffffffff reload and stable clock during audio. A single elapsed measurement must be shorter than one full counter cycle. The independent hardware watchdog remains necessary.
- Record raw tick pairs around multiple natural wraps under the heaviest DSP and display load. Include both range positions. Compare against independent timing, the deadline counter, D13 heartbeat, D26 request, D28 permission, K1 contacts and both audio channels. Check the complete audio interrupt including work outside the timed DSP region.
- With outputs isolated on a qualified fixture, verify a real overrun still latches the fault and the physical dry path returns. Check manual bypass, slow startup, loss of power and restart independently. A timing arithmetic test cannot establish any of these behaviours.
