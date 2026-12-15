# C49 · Audio timing and knob scan recovery

**Engineering hold.** Use `PROFILE=c49` for C49 review builds. C44 is a historical reference. No flashing, power or manufacturing release is implied by these results.

## Why a healthy set could switch to dry

The pinned libDaisy version reads a 32-bit TIM2 counter. Its [GetUs implementation](https://github.com/electro-smith/libDaisy/blob/f715e4875b2d28445d0c11a0a17f064a248f69d0/src/per/tim.cpp#L197-L220) divides each absolute count by the number of ticks per microsecond. At 240 MHz the counter wraps every 17.896 s. At 200 MHz it wraps every 21.475 s. The scaled timestamps restart at zero well before a 32-bit microsecond counter would wrap.

C44 subtracts the scaled timestamps. A callback starting 500 µs before rollover and finishing 500 µs after it takes 1 ms. The old subtraction reports over 4,000 seconds. This crosses the 2,400 µs deadline, latches the fault, silences the block and withdraws the relay request and heartbeat. A wrap is only a problem if it happens **between** the two reads. Whether this occurs on a particular board depends on phase and callback load.

C49 subtracts the two **raw unsigned tick counts** first. The [clock helper](CallbackClock.h) converts that difference to µs, rounding up. At 240 MHz, 576,000 ticks are within budget and 576,001 are late. The timer rate is read once at startup. The two clock plans of the pinned [system code](https://github.com/electro-smith/libDaisy/blob/f715e4875b2d28445d0c11a0a17f064a248f69d0/src/sys/system.cpp) are accepted. Other reported rates inhibit startup. No change was made to sample rate, 128-frame blocks, stereo gain, limiter, control mapping, cold hold or permission logic.

## Stopped knob scan

A stationary knob and an ADC reading left in memory after a stalled transfer can have the same value. C49 watches the transfer independently of the readings. In the [pinned ADC driver](https://github.com/electro-smith/libDaisy/blob/f715e4875b2d28445d0c11a0a17f064a248f69d0/src/per/adc.cpp), ADC1 scans D15 through D24 using circular DMA. The application replaces the HAL half-transfer callback. It advances one lock-free count per half-transfer notification with no reported ADC error. The library retains the full-transfer, IRQ and error handlers.

The [two observers](KnobScan.h) track progress independently in the foreground and the audio callback. Each requires two new half-transfer marks before accepting the scan at startup and after a timeout. Successive marks are a full ten-channel scan apart. A gap strictly greater than 20 ms since the last observed change invalidates the scan even when a new count first arrives at that poll. This is a sampled timeout. Allow for polling intervals and interrupt latency when checking the physical response.

An expired scan prevents normal control dispatch and processing permission. The existing priority reset clears held gestures, sequence recording, scene engagement and band settings. Recovery reads the knobs again and blocks held buttons, the strip and lever until released. The relay request still requires at least 550 ms of continuous eligibility. A stuck individual analogue input, reference drift or a stale memory buffer with functioning interrupts can escape this check. Repeated ADC errors can leave the unit dry until restart.

The [scan test](scan_test.cpp) covers 480 gaps across millisecond and count rollover, plus six recovery scenarios with a stall before or during an audio block, delayed reset acknowledgement, held controls and the rearm boundary. These are host simulations. They do not measure transfer rates or relay motion.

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
g++ -std=c++20 -Wall -Wextra -Werror -O2 -DAFX_C08 -I.. -I. "$models/c49/firmware/scan_test.cpp" -o /tmp/c49-scan
/tmp/c49-scan
make PROFILE=c44 LIBDAISY_DIR="$LIBDAISY_DIR"
make PROFILE=c49 LIBDAISY_DIR="$LIBDAISY_DIR"
python3 "$models/c49/firmware/check_image.py" build-c44/afx_1000c_c44.elf build-c49/afx_1000c_c49.elf
```

The [image check](check_image.py) compares ELF sections with the packed images, validates the vector, CRC and [reference hash](build-check.json), checks the timer calls and linked ADC half-transfer handler in the disassembly and compares all 308,612 packed bytes from offset 0x80000. The C49 link uses 411,296 of 491,520 bytes of application SRAM and 63,193,476 of 67,108,864 bytes of SDRAM. The packed image is 832,900 bytes. Review the inherited RWX segment and newlib syscall warnings, bootloader placement and actual stack and heap headroom. The ordinary board verifier runs the timing, knob scan, stereo input and permission tests. It records the ARM reference separately and does not cross-compile.

The extracted review package also supports the scan test on its own. From the archive root run `g++ -std=c++20 -O2 -DAFX_C08 -Ireview/controls c49/firmware/scan_test.cpp -o /tmp/c49-scan` and then `/tmp/c49-scan`. The full repository is needed for the ARM build.

## Bench evidence still required

- Verify ADC1 transfer progress and interrupt overhead with all ten knobs at rest and while moving. On a separately cleared fixture, pause the scan with a held control. Record the last progress count, reset, D26 withdrawal and dry contact closure. Resume the scan, check all ten channels and confirm that held controls cannot retrigger. Check the entire 550 ms rearm interval.

- On a separately cleared prototype, verify the actual TIM2 frequency, increasing count, zero prescaler, 0xffffffff reload and stable clock during audio. A single elapsed measurement must be shorter than one full counter cycle. The independent hardware watchdog remains necessary.
- Record raw tick pairs around multiple natural wraps under the heaviest DSP and display load. Include both range positions. Compare against independent timing, the deadline counter, D13 heartbeat, D26 request, D28 permission, K1 contacts and both audio channels. Check the complete audio interrupt including work outside the timed DSP region.
- With outputs isolated on a qualified fixture, verify a real overrun still latches the fault and the physical dry path returns. Check manual bypass, slow startup, loss of power and restart independently. A timing arithmetic test cannot establish any of these behaviours.
