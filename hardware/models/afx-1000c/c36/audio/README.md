# C36 stereo level matching

**Engineering review only. Hold fabrication, flashing and powered use.** The offline tools do not access an audio device. A physical test requires separate electrical clearance. Keep the C33 controller profile, its 12.5 second cold hold and the C34 insert. The older C12 analyser supplies the test waveform only. Do not apply the C09 build instructions or write calibration values to the shared C09 header.

## What changes the sound

At the centre detents with effects off, the host engine passed 43,200 settled random stereo frames exactly in each range after a 32-sample delay. This is 0.667 ms inside the engine. The 128-frame callback, transport, codec, analogue filters and relays add timing that the host test cannot measure. Use a series insert. Mixing the direct and delayed copies can cause comb filtering. A gain match cannot guarantee a quiet relay change under signal.

The [electrical model](simulation.json) uses the fitted C34 values, assumes ideal amplifiers, and includes the mixer's source resistance and receiving load. In DRY the mixer drives both the receiving load and the insert input. In FX the mixer drives the insert alone. The two inverting stages restore polarity. A 1 V RMS DAC, 100 Ω DAC source and 20 kΩ ADC input are assumptions. The table gives the predicted MAIN level change at 1 kHz, with the shared firmware's unity multipliers and a 10 kΩ receiver.

| Mixer output impedance | ADC full scale 1 V RMS | ADC full scale 3.6 V peak-to-peak |
| ---: | ---: | ---: |
| 0 Ω | −0.19 dB | −2.28 dB |
| 100 Ω | −0.10 dB | −2.20 dB |
| 600 Ω | +0.31 dB | −1.79 dB |
| 1 kΩ | +0.61 dB | −1.49 dB |

**Use the intended mixer, or reproduce its source impedance.** A change from 100 Ω to 600 Ω alone moves the prediction by about 0.41 dB. Verify the actual pickup, gain and load in both ranges. The nominal 6.61 V RMS MAIN and 3.30 V RMS SEND ceilings are conditional on codec scale and amplifier swing. Check the input buffer, ADC, DAC, line driver and both output loads for clipping independently.

For the synthetic test the two channels had opposite 1% DAC gain errors, swapped in SEND. With a 100 Ω generator and a 3.6 V peak-to-peak ADC the initial drop was 2.11–2.28 dB. A temporary build corrected all four to within 0.001 dB. **No synthetic correction is in the shared firmware.** Positive trim also brings the stereo limiter in sooner. With a 0.85 digital peak in the louder channel the test saw about 1.19 dB of reduction just after the level fell. Both channels tracked together. Check the HI indication, full sweeps, bursts and actual music before accepting a trim. These results exclude real noise, distortion, contact bounce, leaks and component spread.

## Record one unit

[Print the recording sheet](recording-sheet.pdf) · [Copy the four-row meter template](levels.csv)

After independent clearance use the [C36 test record](../TEST.md) and calibrated, shared-clock 48 kHz stereo equipment. Disconnect speakers and headphones. Measure the interface's direct loopback first. Use the intended loads on both channels. Record the instrument, cables, source impedance, load, temperature, firmware identity and raw data. Confirm both K1 poles. D28 verifies permission only.

1. Generate the [12-second stereo signal](../../c12/bench.py) with the command below. Use identical recording start timing in every pass, including the delay from playback start to capture start. Keep both markers and record at least the full file plus the chain delay. Disable normalisation, AGC, resampling and automatic delay compensation. Use signed PCM or float stereo WAV.
2. Set INPUT and OUTPUT to the unity zone. Disable all effects, pads and release. Start below nominal. Set playback separately for MAIN (+4 dBu, 1.228 V RMS) and SEND (−10 dBV, 0.316 V RMS). Keep interface **recording gain fixed across all six files**. Measure both actual dry outputs at the respective 1 kHz intervals. Copy [levels.csv](levels.csv) into the recording directory. Enter the same serial in each row, positive RMS values, absolute meter error in volts and a reference to the reading.
3. Record separate dry, neutral FX with quiet lights and neutral FX with maximum changing lights. Use exactly these names. Copying a recording between tests invalidates the comparison.

| Range | Hardware dry | Neutral FX | Neutral FX, changing lights |
| --- | --- | --- | --- |
| MAIN | master-dry.wav | master-quiet.wav | master-lit.wav |
| SEND | send-dry.wav | send-quiet.wav | send-lit.wav |

Run from the model directory with Python, NumPy and SciPy. Set the shell variables to the recording directory, serial, verified reference BIN and positive combined level uncertainty in dB. Include measurement repeatability and drift. The meter voltage errors are applied separately to the cross-range check.

```sh
python3 c12/bench.py --generate signal.wav
python3 c36/audio/match.py "$READINGS" --serial "$UNIT" --image "$REFERENCE" \
    --uncertainty-db "$ERROR_DB" > baseline.json
```

Review the six waveforms, numerical results and hold reasons. An empty list covers these screens alone. If `stock_gain_within_target` is true and the other checks pass, retain the reference. If gain misses, resolve wiring, range selection, source/load differences and overload first. Preserve all original records.

### Measurement screens

- Match gain against DRY within ±0.25 dB after correction. Reject a required correction over 3 dB. Check each recording at 40 Hz and 15 kHz within ±0.5 dB relative to 1 kHz. Include uncertainty. Check the measured MAIN/SEND ratio against the recorded ratio independently on both channels.
- Investigate any non-positive FX delay, stereo delay difference above one sample, changed delay on retest, repeated new tone or rise above 3 dB in noise, THD+N or silent-channel leakage with lighting or after calibration. Use the [supply comparison](../TEST.md#listen-and-measure-for-new-supply-noise) separately.
- This tool also stops calibration for gross residual above −50 dB or silent-channel leakage plus noise above −40 dB. Those thresholds screen bad captures. Establish audio quality against the measured reference separately. Repeated files are checked by hash. Edited files, mislabelled conditions and drift outside the markers can still escape detection.

## Optional candidate build

Use a full checkout, the [C33 toolchain](../../c33/firmware/README.md#reproduction) and a new output directory outside the source tree. The script re-reads the six files, rebuilds the reference and requires its recorded checksum and section map. It changes only the trim header in a temporary source copy. It checks both packed images against their ELFs and requires the same 308,612 bytes from offset 0x80000 onward. Retain the audit, header, executable, image, logs and all evidence together. These files do not authorise deployment. The linker warnings about RWX SRAM and newlib stubs remain open.

```sh
python3 c36/audio/candidate.py "$READINGS" --serial "$UNIT" --image "$REFERENCE" \
    --uncertainty-db "$ERROR_DB" --libdaisy "$LIBDAISY_DIR" --out "$CANDIDATE"
```

After independent review and a separately approved hardware trial, repeat **all six recordings and four meter readings** in a new folder. Compare against the same unit's audit and candidate BIN. Verify the binary identity on the actual device independently. A hash of a file alone cannot prove what ran.

```sh
python3 c36/audio/match.py "$RETEST" --serial "$UNIT" \
    --image "$CANDIDATE/afx_1000c_c33.bin" --retest "$CANDIDATE/audit.json" \
    --uncertainty-db "$ERROR_DB" > retest.json
```

## Reproduce without hardware

With a full checkout, CMake 3.24+, g++ with C++20, NumPy and SciPy, run from the model directory. The optional file test also requires the exact unmodified reference BIN. No target binary is generated by the host test.

```sh
cmake -S ../../firmware/full_engine -B /tmp/c36-host -DCMAKE_BUILD_TYPE=Release
cmake --build /tmp/c36-host --target rmx_full_core -j4
python3 c36/audio/verify.py --library /tmp/c36-host/librmx_full_core.a
python3 c36/audio/test_match.py "$REFERENCE"
```
