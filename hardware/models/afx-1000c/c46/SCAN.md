# Can the display get into the audio?

**Open test for C46-M1 with C45B S2, the C21 panel and profile c44.** Hold orders, fabrication, flashing and powered use. No line-output recordings exist yet. The [DC study](CURRENT.md) identified a shared return. It cannot predict coupling at the display scan frequency.

## The most useful display patterns

In a host sweep, the **111 BPM, 15 input bars, 11 output bars** pattern produced a larger 19.6 kHz current component than the most heavily lit active pattern. Check partial meters as well as full meters. Use [scan.csv](scan.csv) for the exact six row counts. These are display states for a fixture. Never exceed the [input limits](../c44/README.md#where-the-margin-ends) to light a meter.

| Pattern | BPM | Input / output bars | Mean LED current | First scan harmonic, RMS |
| --- | ---: | ---: | ---: | ---: |
| Basic, idle meters | 120 | 0 / 0 | 40.0 mA | 25.4 mA |
| Basic, moderate levels | 111 | 15 / 11 | 84.7 mA | 52.8 mA |
| Basic, strongest scan component sampled | 71 | 20 / 11 | 108.2 mA | 75.3 mA |
| Active, moderate levels | 111 | 15 / 3 | 96.5 mA | 56.5 mA |
| Active, largest mean sampled | 88 | 20 / 20 | 181.2 mA | 39.3 mA |

The [host diagnostic](scan.cpp) calls the same control feedback and panel encoder as the firmware. Each of two control settings spans 201 tempos from 40 through 240 BPM and 21 positions on each meter, or **177,282 frames**. Both use automatic tempo, quantize and both scene sources. Active adds four recent pad hits, scene at full depth, isolator, overdub, hold, X source and sample source. Moderate restricts the search to 110–140 BPM and at most 15 segments per meter. The code injects synthetic meter levels directly. It does not play sound or test whether the DSP can reach every combination. It omits fractional brightness, display overrides and timing variation during uploads.

The [LP5866 data sheet](https://www.ti.com/lit/ds/symlink/lp5866.pdf) sections on multiplexing and PWM describe the timing. At the firmware settings each of six rows occupies 8 µs plus 0.5 µs blanking. The pattern repeats every 51 µs, or **19,608 Hz** nominally. The calculations use rectangular 15 mA pulses per lit sink and the first Fourier component of the six row currents. Equally loaded rows cancel that component ideally even when every LED is lit. Switching edges, oscillator error, current mismatch, driver overhead, jitter, harmonics and aliases still matter. Keep the 350 mA supply allowance. The table describes LED currents and gives no prediction of output noise in dB.

## Compare two recordings

Use an independently cleared fixture, disconnected speakers and the same stimulated audio path for both takes. Keep power source, grounding, gain, control processing, load, cabling and temperature fixed. Change only display activity, using independent fixture control where available. Verify the stated pattern on the actual panel. If the display cannot be isolated, describe the comparison as a system test. Do not infer the cause of a tone from its frequency alone.

1. From the model or review archive root use Python 3, NumPy and SciPy. Generate the existing 12 s stereo stimulus and retain the original. Record signed PCM or float stereo WAV at 48 kHz with a common sample clock, fixed gain, no resampling, normalisation or automatic gain. Preserve both chirps. Follow the [recording procedure](../c12/TEST.md) for the signal sequence only. Use the [current hardware requirements](README.md#bench-evidence-still-needed) for this revision.
2. Capture a quiet display reference, the verified active pattern and a repeat of the reference. Include settled patterns through both silent intervals. Repeat with changing meters, all transport and control activity, each range and dry bypass. Use the quiet repeat to check test stability. Keep raw files, serial, build hash, input and output calibration, probe setup, panel video and synchronized ground and output traces.
3. Compare like-for-like captures with both tools below. Also review the [broadband checks](../c37/TEST.md#listen-and-measure-for-new-supply-noise), clipping, switch transients, distortion, latency and gain. Check the analogue spectrum above the audio band on suitable equipment.

```sh
python3 c46/scan.py --test
python3 c12/bench.py --generate stimulus.wav
# After the matched recordings are available
python3 c46/scan.py --compare quiet.wav active.wav --repeat quiet-again.wav
python3 c37/tones.py --compare quiet.wav active.wav
```

[scan.py](scan.py) aligns each channel to the chirps and normalises power to the measured 1 kHz tone. It examines 2.10–2.90 and 9.10–9.90 seconds separately. Each interval has 77 overlapping 40 ms Hann windows at 10 ms steps. The 18.90–20.30 kHz band covers the nominal scan rate and at least 100 Hz of guard at each end. LP5866 section 6.6 gives ±3% oscillator variation, wider than the ±2% mentioned in the PWM description. With proportional clock scaling the expected range is 19.020–20.196 kHz. The upper edge includes frequencies above the usual 20 kHz audio limit.

With `--repeat` the checker compares the active take independently against each quiet take and checks for drift in either direction between quiet takes. Omitting it retains the two-take diagnostic. Treat an unstable reference as inconclusive and repeat the test. Confirm the actual frequency on the panel, especially near the recorder’s anti-alias filter.

The report gives the loudest window, centre time relative to stimulus start, dominant 25 Hz bin, and average band power. A gain mismatch over 0.25 dB, a band average rise over 3 dB or a peak rise over 6 dB merits review. Apply the band flags above −140 dBr. These are diagnostic thresholds. Exit 0 means no flags, 1 means review and 2 indicates invalid input. Inspect absolute levels and both reference takes even on exit 0. A tone common to both, one outside the search band or one masked by fixture noise can escape this comparison.

## Reproduce the host sweep

From a full repository checkout use CMake 3.24 or later and a C++20 compiler. The test compares all eight exported patterns with the checked-in CSV. This target is separate from device firmware.

```sh
cmake -S hardware/firmware/full_engine -B /tmp/afx-scan
cmake --build /tmp/afx-scan --target full_c46_scan
ctest --test-dir /tmp/afx-scan -R full_c46_scan --output-on-failure
```
