# C49 · Display current and audio checks

**Keep the 350 mA display allocation and existing brightness.** At a steady supply the highest modelled J4 display feed bound is **309.42 mA**. This leaves 40.58 mA inside the display allowance. That margin cannot be counted again as breaker headroom. Keep the [supply and restart checks](README.md#what-improves) on engineering hold. No bench captures are available.

## Firmware and current

The C49 profile retains the C44 display configuration. It uses the LP5866RKPR in mode 3. Six rows each have 16 enabled current sinks. The nominal maximum is 15 mA per sink, or 240 mA in an active row. The first frame is black. The boot hold applies after initialization. A controller that stays alive during a short power interruption can retain a lit display.

The host protocol test starts with nonzero staging data, checks all 216 PWM bytes at the first commit and injects failures at each of 24 initialization writes and six update positions. Following an interrupted transfer, every row of a replacement frame must be rewritten before VSYNC. The mock detects reported SPI errors. LP5866 MISO is unconnected, so silent device resets or lost writes need a logic analyser and a physical display check. Confirm no unintended light at power-up, during reset or on reconnect.

| Harness | Largest bound at 15 mA per sink | At 16.5 mA per sink | ngspice stress waveform |
| --- | ---: | ---: | ---: |
| Four 170 mm wires | 283.32 mA | 308.65 mA | 308.63 mA |
| Shorter trial wires | 284.02 mA | 309.42 mA | 309.40 mA |

Both columns include 30 mA assumed constant overhead. The +10% sink stress is a sensitivity check. TI lists current errors at selected operating points in [LP5866 §6.5](https://www.ti.com/lit/ds/symlink/lp5866.pdf). Measure actual overhead, current peaks and sink variation at the configured 15 mA setting. The [register guide](https://www.ti.com/lit/ug/snvu786/snvu786.pdf) describes the row, blanking, current and reset settings.

## How the peak is estimated

[Parameter sweep](display-peaks.csv) · [Time-domain comparison](display-spice.csv)

The model covers arbitrary nonnegative LED waveforms up to the stated simultaneous sink current. It includes fractional brightness, changing meters and incomplete patterns within that envelope. The [earlier ripple study](../c48/POWER.md) reports RMS values for specific patterns. An RMS reading alone cannot establish peak demand.

1. Combine each of two extracted controller copper models with both harness lengths. Sweep two contact resistances, three lead inductances, three C26 capacitances, three ESRs, two ESLs, three local capacitances, three board inductances and 0, 100 or 150 mΩ additional source resistance. The 11,664 combinations are sampled cases. The additional resistance tests damping sensitivity.
2. For the small-signal network let W be the wire and source impedance, B the reservoir branch, T the trace and L the local ceramic branch. The ratio of incremental wire current to LED current is B×L divided by ((L+T)×(W+B)+W×B). Check unity DC gain and stable poles. With zero added source resistance, compare all 51 spectral lines to the earlier frequency-domain solver.
3. For any observation time, the largest feed occurs if the load was at maximum wherever the time-reversed impulse response is positive and zero elsewhere. Integrate the positive part plus instantaneous feedthrough. Add an interpolation allowance from the integrated absolute second derivative and a tail estimate from pole decay. The integration allowance column gives the largest allowance in each group, in units of gain.
4. For each of six worst cases, drive an independent ngspice circuit with this artificial history for 1 ms and 4 ns edges. Calculated upper estimates exceed simulated peaks by 0.019–0.256 mA. These adversarial patterns may be impossible to display.

The analysis assumes settled initial charge, fixed source voltage, linear components and a single return loop. It excludes changing source voltage, shared ground transients, regulator control loops, adapter dynamics and residual charge after interruption. Capture J4.3 current, W.J1, boost input and local VLED simultaneously on an independently cleared fixture. Check connector bounce and recharge separately. Retain the 14 mV boost margin as a static result only.

## Check for noise near the scan frequency

Nominal row timing is 8 µs on plus 0.5 µs blank. Six rows give 19.608 kHz. The LP5866 timing table in §6.6 permits ±3% oscillator error. This is wider than the ±2% described in the PWM text. The search covers **18.90–20.30 kHz**, including at least 100 Hz beyond either clock extreme. Verify the actual scan rate with an independent probe. Confirm recorder response through 20.3 kHz.

For one serial, capture quiet display, active display, then quiet display again. Use the same 48 kHz stereo clock, gain, cabling, temperature and controller settings throughout. Record both chirps without resampling. Include 71 BPM basic with 20/11 segments and 88 BPM active with 20/20, then repeat for both gain ranges and bypass. Use fixture control to set the patterns. Preserve safe analog input levels. Use the following commands from the review archive root.

```sh
python3 c12/bench.py --generate stimulus.wav
python3 c46/scan.py --compare quiet.wav active.wav --repeat quiet-again.wav
python3 c37/tones.py --compare quiet.wav active.wav
```

The scan checker compares each channel in both silent periods against both references. A reference drift over 3 dB average or 6 dB peak above −140 dBr in either direction needs investigation. A 1 kHz mismatch over 0.25 dB also flags the run. Repeat unstable measurements. Exit 0 means no relative flags, 1 means review and 2 means invalid input. Check absolute noise, distortion, clicks and other frequencies separately. A common tone can cancel in the comparison.
