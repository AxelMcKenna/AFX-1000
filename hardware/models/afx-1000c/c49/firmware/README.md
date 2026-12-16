# C49 · Audio timing, controls and calibration

**Engineering hold.** Use `PROFILE=c49` for C49 review builds. C44 is a historical reference. No flashing, power or manufacturing release is implied by these results.

**Known startup limitation.** In a forced allocation failure at the first factory drum, the linked C49 image reached `std::terminate()` before its initialization fault handler. The [C53 comparison build](../../c53/firmware/README.md) corrects the linker selection and tests each startup allocation. Keep C49 as the historical reference.

## Why a healthy set could switch to dry

The pinned libDaisy version reads a 32-bit TIM2 counter. Its [GetUs implementation](https://github.com/electro-smith/libDaisy/blob/f715e4875b2d28445d0c11a0a17f064a248f69d0/src/per/tim.cpp#L197-L220) divides each absolute count by the number of ticks per microsecond. At 240 MHz the counter wraps every 17.896 s. At 200 MHz it wraps every 21.475 s. The scaled timestamps restart at zero well before a 32-bit microsecond counter would wrap.

C44 subtracts the scaled timestamps. A callback starting 500 µs before rollover and finishing 500 µs after it takes 1 ms. The old subtraction reports over 4,000 seconds. This crosses the 2,400 µs deadline, latches the fault, silences the block and withdraws the relay request and heartbeat. A wrap is only a problem if it happens **between** the two reads. Whether this occurs on a particular board depends on phase and callback load.

C49 subtracts the two **raw unsigned tick counts** first. The [clock helper](CallbackClock.h) converts that difference to µs, rounding up. At 240 MHz, 576,000 ticks are within budget and 576,001 are late. The timer rate is read once at startup. The two clock plans of the pinned [system code](https://github.com/electro-smith/libDaisy/blob/f715e4875b2d28445d0c11a0a17f064a248f69d0/src/sys/system.cpp) are accepted. Other reported rates inhibit startup. No change was made to sample rate, 128-frame blocks, stereo gain, limiter, button assignments, cold hold or permission logic.

## Stopped knob scan

A stationary knob and an ADC reading left in memory after a stalled transfer can have the same value. C49 watches the transfer independently of the readings. In the [pinned ADC driver](https://github.com/electro-smith/libDaisy/blob/f715e4875b2d28445d0c11a0a17f064a248f69d0/src/per/adc.cpp), ADC1 scans D15 through D24 using circular DMA. The application replaces the HAL half-transfer callback. It advances one lock-free count per half-transfer notification with no reported ADC error. The library retains the full-transfer, IRQ and error handlers.

The [two observers](KnobScan.h) track progress independently in the foreground and the audio callback. Each requires two new half-transfer marks before accepting the scan at startup and after a timeout. Successive marks are a full ten-channel scan apart. A gap strictly greater than 20 ms since the last observed change invalidates the scan even when a new count first arrives at that poll. This is a sampled timeout. Allow for polling intervals and interrupt latency when checking the physical response.

An expired scan prevents normal control dispatch and processing permission. The existing priority reset clears held gestures, sequence recording, scene engagement and band settings. Recovery reads the knobs again and blocks held buttons, the strip and lever until released. The relay request still requires at least 550 ms of continuous eligibility. A stuck individual analogue input, reference drift or a stale memory buffer with functioning interrupts can escape this check. Repeated ADC errors can leave the unit dry until restart.

The [scan test](scan_test.cpp) covers 480 gaps across millisecond and count rollover, plus six recovery scenarios with a stall before or during an audio block, delayed reset acknowledgement, held controls and the rearm boundary. These are host simulations. They do not measure transfer rates or relay motion.

## Release lever calibration

A valid calibration is required for processing. The firmware stores two 20-byte records in separate 4 KiB sectors at QSPI offsets `0x007f0000` and `0x007f1000`. Keep both sectors reserved. The 832,900-byte application ends below these offsets. Confirm the actual flash, bootloader and update procedure preserve this region. A full-chip erase can remove both records.

On a separately qualified fixture, select manual dry bypass. With the lever at its natural home, hold **Bank + Tap** for two seconds. Release both buttons. When the display shows **End**, hold the lever at its mechanical stop and repeat the two-second chord. Do not force the lever. Valid travel is 200–700 encoder counts in either direction, including travel across zero. Release the controls after saving. Confirm home, end, direction and spring return after a restart. Keep the mixer isolated during this procedure.

The right lid and fit coupon meshes predict about **438 counts** of total travel with a centred pivot. Both stops touch the tapered arm near ±19.25°. The 200–700 range is a sanity check only. Investigate large deviations, rubbing, an off-centre magnet or poor spring return before accepting an assembly.

### Why the first millimetre matters

The old home threshold was 1.5% of travel, about 6.57 counts. The [mesh check](../lever.py) slices the actual archived arm, shaft, fit coupon and right lid. It finds stop contact with a centred shaft and at 32 positions on a 0.23 mm radius inside the nominal 0.25 mm radial clearance. Moving between different seats on the same stop changes the calculated angle by up to **12.77 counts** in this sample. A false Release followed by a return can clear active effects or a sampler loop.

The C49 [lever response](LeverGate.h) starts at 20 counts and returns to zero at 16 or fewer. The four-count separation prevents small reversals around a single threshold from repeatedly firing the effect. At the tip centre 25.5 mm from the pivot, the start moves from about 0.27 mm to 0.78 mm of arc. The lower half is rescaled to keep shallow effects accessible. The midpoint, upper half and full endpoint are unchanged. An invalid control frame resets the gate. The existing recovery logic still requires a valid home reading before allowing Release again.

Run `python3 c49/lever.py` from the extracted archive with trimesh and Shapely installed. Compare with `c49/lever.json`. These are rigid contact angles converted to ideal counts. Friction, print error, an eccentric magnet, sensor noise and the spring can change the result. On a qualified fixture record the raw home reading after releases from both light and full strokes, with gentle side loading in each direction. Include cold and warm repeats. Reject a return beyond 16 counts toward the end, an unexpected Release, a missed return, or unwanted changes to running loops. Check light strokes by ear and confirm the full travel still reaches 100%.

### Recovery and storage

**After a magnet or keeper repair**, the old endpoints can reject every new angle and block the normal chord. With manual bypass engaged, hold only **Bank + Tap** through startup until **CAL** appears. Release both, then perform the two fresh holds above. This boot shortcut requires the D26 request withdrawn and D28 low, a valid selector combination and no latched fault. It skips the old travel comparison for calibration only. The sensor must still report a valid magnet. The boot chord alone cannot write flash or enable processing. Restart without the chord to use the existing record if no save was attempted.

C49 checks both SAI1 blocks, DMA request bits and DMA1 streams 0 and 1 after stopping and starting audio. A mixed state fails the check. A failed stop latches a fault and prevents both the write and a second start. The manual dry input must still be active, the software permit withdrawn, D28 low and the fault flag clear immediately before saving. D28 reports electrical permission only. Verify actual contact release independently.

The [pinned flash driver](https://github.com/electro-smith/libDaisy/blob/f715e4875b2d28445d0c11a0a17f064a248f69d0/src/per/qspi.cpp#L301-L435) does not propagate every page error through its bulk write. C49 calls the single-sector erase and single-page write directly on the inactive slot, checks both results, invalidates the cache line and compares all 20 bytes after checking the CRC. A failed save leaves the current in-memory record unchanged and the unit in calibration mode. If a complete write reached flash before an error was reported, the next boot can select that valid new record. A torn record with a bad checksum is ignored. With no valid record the unit stays dry.

The [host test](calibration_test.cpp) uses the production calibration code with a [two-sector flash model](host/daisy.h). It sweeps every accepted span in both directions across zero and checks the repair chord with held buttons. It covers all 64 combinations of the audio enable bits, every erase prefix, 40 incomplete page writes with and without a reported error, single-bit corruption across the record, a valid but mismatched readback, travel limits and sequence wrap. A prefix model does not predict physical brownout behaviour.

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
g++ -std=c++20 -Wall -Wextra -Werror -O2 -DAFX_C49 -I"$models/c49/firmware/host" -I.. -I. "$models/c49/firmware/calibration_test.cpp" -o /tmp/c49-cal
/tmp/c49-cal
make PROFILE=c44 LIBDAISY_DIR="$LIBDAISY_DIR"
make PROFILE=c49 LIBDAISY_DIR="$LIBDAISY_DIR"
python3 "$models/c49/firmware/check_image.py" build-c44/afx_1000c_c44.elf build-c49/afx_1000c_c49.elf
```

The [image check](check_image.py) compares ELF sections with the packed images, validates the vector, CRC and [reference hash](build-check.json), checks the timer, ADC half-transfer and flash calls in the disassembly and compares all 308,612 packed bytes from offset 0x80000. The C49 link uses 410,720 of 491,520 bytes of application SRAM and 63,193,476 of 67,108,864 bytes of SDRAM. The packed image is 832,900 bytes. Review the inherited RWX segment and newlib syscall warnings, bootloader placement and actual stack and heap headroom. The ordinary board verifier runs the timing, knob scan, calibration, stereo input and permission tests. It records the ARM reference separately and does not cross-compile.

The extracted review package also supports the scan test on its own. From the archive root run `g++ -std=c++20 -O2 -DAFX_C08 -Ireview/controls c49/firmware/scan_test.cpp -o /tmp/c49-scan` and then `/tmp/c49-scan`. For the calibration test use `g++ -std=c++20 -O2 -DAFX_C49 -Ic49/firmware/host -Ireview/controls c49/firmware/calibration_test.cpp -o /tmp/c49-cal` and then `/tmp/c49-cal`. The full repository is needed for the ARM build.

## Bench evidence still required

- Confirm that the pinned SAI and DMA mapping matches the actual Seed. Check audio pause and restart, dry contacts and heartbeat during calibration. Test a shifted magnet with an old calibration, verify held boot keys cannot capture home and check both endpoints after a new save. With a recoverable bench sample and a verified flash backup, check interruption during erase and programming. Retain both raw sector dumps and confirm the selected endpoints after each restart.
- Verify ADC1 transfer progress and interrupt overhead with all ten knobs at rest and while moving. On a separately cleared fixture, pause the scan with a held control. Record the last progress count, reset, D26 withdrawal and dry contact closure. Resume the scan, check all ten channels and confirm that held controls cannot retrigger. Check the entire 550 ms rearm interval.

- On a separately cleared prototype, verify the actual TIM2 frequency, increasing count, zero prescaler, 0xffffffff reload and stable clock during audio. A single elapsed measurement must be shorter than one full counter cycle. The independent hardware watchdog remains necessary.
- Record raw tick pairs around multiple natural wraps under the heaviest DSP and display load. Include both range positions. Compare against independent timing, the deadline counter, D13 heartbeat, D26 request, D28 permission, K1 contacts and both audio channels. Check the complete audio interrupt including work outside the timed DSP region.
- With outputs isolated on a qualified fixture, verify a real overrun still latches the fault and the physical dry path returns. Check manual bypass, slow startup, loss of power and restart independently. A timing arithmetic test cannot establish any of these behaviours.
