# C37D S2 · Charging and rapid restarts

**Keep the existing filter for the prototype review.** The 30 ms gap that tripped the earlier stress calculation matters if enough current flows. A normal capacitor recharge cannot supply that entire pulse under the stated limits. Hardware confirmation is still required. See the [release record](TEST.md#current-monitor-qualification) before any powered work.

![Filtered current for two repetitive overloads with and without a charge limit](recharge.svg)

At 456 mA the insert can draw 125.03 mA continuously including the sense network. The remaining 330.97 mA supplies **992.91 µC in 3 ms**. Charging 125 µF from zero to 5.17 V stores **646.25 µC**. At that net current a full recharge takes at most 1.953 ms. Extending it to 3 ms needs another sink, more storage or a violation of the assumed limits.

| At 30 ms between pulses | Peak equivalent current |
| --- | ---: |
| Fixed 3 ms pulse, repeated indefinitely | 176.41 mA |
| Pulse shortened to a full recharge, repeated indefinitely | 159.71 mA |
| Earliest accepted trip | 172.00 mA |

Both curves keep the full running current between pulses and ignore the time and charge needed to discharge the capacitor. The [3,360 calculated cases](recharge.py) also vary voltage, current limit, load, capacitance, residual voltage and filter time constant. At a 30 ms gap none reached 172 mA. At 15 ms seven of 480 reached it and at 10 ms 45 did. These counts describe the tested combinations only. **Do not use a calculated gap as a firmware delay or safety interlock.**

## Two independent limits

**U15 measures switch current.** W.C35 is upstream of the shunt. Allowing 120 nF there plus the 125 µF downstream budget, a 362 mA limit with 125.03 mA load gives 2.730 ms at full limit to 5.17 V. That leaves just **270 µs** to the 3 ms minimum deglitch time. This calculation assumes the specified limit is available throughout charging. It cannot establish latch behaviour during real ramps, interruptions or reverse conduction. Check the [TI TPS2553-1 characteristics and fault sequence](https://www.ti.com/lit/ds/symlink/tps2553.pdf) for the delivered part.

**U16 measures current through R39.** The [netlist](audio/components.json) and [order lots](sourcing.csv) put A.C500 at 120 µF maximum catalogue value. A.C30, C400 and C501 add up to 0.33 µF. This leaves 4.67 µF to the 125 µF qualification limit before accounting for actual tolerances at operating conditions and unmodelled storage. A.C502 charges from the 5 V rail through A.R500, 9.1 kΩ. Include that path in the load allowance. Check injection through U28 and the signal connections during partial power. Measure effective charge over the actual swing.

### Bound for arbitrary pulse timing

Assume a fixed linear filter, no reverse current or other discharge paths, an initial monitor and filter level no higher than the equivalent of 125.03 mA, and a non-capacitive load **always** at or below this value. The [load budget](README.md#running-current) still needs independent verification. A time average alone is insufficient.

Over any interval the integral of current above this baseline, **including negative differences**, cannot exceed the change in stored charge. That change is at most 646.25 µC. The first-order filter weights recent charge most heavily. Its excess output equals a weighted average of these interval integrals divided by the time constant, with earlier history padded at baseline. With 24.67 ms minimum time constant the result is at most 125.03 + 646.25 / 24.67 = **151.23 mA**. A stable unity-gain lag with nonnegative impulse response preserves this bound. Saturation recovery or ringing can invalidate it.

The [reverse-current study](backflow.md) examines the separate shutdown and fault paths. U16 can lose the negative part of a waveform while the capacitor discharges back through the switch. The next charge can then add to the filtered reading. Also investigate any discharge through a different load, precharged C38, unexplained current, injected rails or hot reconnection. Retain the 3 ms stress test.

## Circuit cross-check

[148 ngspice results](recharge.csv) exercise a [forward-only model](recharge_spice.py) with a 5.17 V source behind 333 mΩ, 135 mΩ switch, 120 nF local bypass, 55 mΩ shunt plus copper, and a separate loop. Each case starts cold. After 150 ms the model interrupts the source five times. The capacitor supplies the load during each interruption. The regulator, latch and other interlocks are excluded to isolate recharge. A shutdown elsewhere in the unit could interrupt operation.

- The 144 combinations use 362 or 456 mA, 25 or 125 mA load plus sensing, 80, 120.33 or 125 µF, and 320 or 500 mΩ loop. Outages last 0.2, 2 or 5 ms every 10 ms, or 0.2, 2 or 8 ms every 30 ms. These periods are measured start to start. The graph above uses end to start gaps.
- The highest filtered reading was **133.682 mA**. The longest continuous limit interval was **2.560 ms rounded up**. The test reruns the longest case at a 1 µs maximum step after the 5 µs sweep. Outages can collapse the rail. Passing this monitor check says nothing about uninterrupted audio or relay behaviour.
- With 158 mA and 125 µF, the limit interval was 2.930 ms with 500 mΩ extra loop and 3.040 ms with only 1 mΩ extra. Lower series resistance can keep the switch in current limit longer. The 220 µF and 200 mA controls also exceeded 3 ms. The [whole-system cases](c37d.csv) exercise the latch separately.

## Reviewing scope exports

Use only data from a separately approved setup. The [trace checker](recharge.py) reads CSV files offline. Keep the original capture, probe calibration, synchronisation, serial, lot, temperature, event sequence and software versions with the results.

```csv
time_ms,r39_mA,insert_V,avg_V,trip_V
```

- Use strictly increasing timestamps in ms and gaps ≤10 µs. Supply signed current through W.R39 in mA, positive toward the insert. Measure A.+5V relative to local ground and W.U17 pins 4 and 3 relative to W ground in volts. Use calibrated differential measurement with adequate bandwidth and common-mode rejection. Do not substitute upstream USB current.
- Begin with A.+5V ≤0.20 V, U17.4 ≤0.10 V and the reference settled. Confirm U16 has recovered. Include all repeated starts in **one continuous trace**. Capture ≥190 ms overall and at least 185.8 ms after final recovery to 4.75 V. Inspect U15 current, reference startup and fast switching separately. This file format cannot resolve the fast protection tests.
- Provide positive absolute current and voltage errors and clock scale uncertainty in ppm. Use the largest channel uncertainty for voltage. Include gain, offsets, shunt transfer, drift, deskew and the possible excursions between samples. If these cannot be bounded, keep the measurement inconclusive.
- The checker uses the larger adjacent current, clips negative readings to zero, adds uncertainty and integrates relative to 125.03 mA. It retains the largest positive excess across any interval. It flags reverse current beyond uncertainty, excess over the charge budget, a possible filter trip, implausibly low starting charge, peaks outside the clamp model or ≤12 mV remaining comparator headroom. The reference screen of 1.42–1.47 V is a gross capture check only. Verify the actual thresholds and filter time constants using [screen.csv](screen.csv).

The report gives the upper reverse peak in mA and lower and upper returned charge through R39 in µC over the entire record. Each interval uses both adjacent readings. The lower bound counts only reverse flow supported at both ends after uncertainty. The upper bound includes any possible reverse flow at either end. Both include clock error. Offset uncertainty can accumulate through long idle periods. A lower bound of zero can still hide brief backflow. These bounds assume the stated errors cover the entire interval including between samples. The 10 µs spacing rule alone cannot establish that. Preserve a separate fast capture across U15.

Run from the model directory. Substitute the calibrated values and capture path for the shell variables.

```sh
python3 c37/recharge.py --capture "$TRACE" --error-mA "$DI" --error-V "$DV" --clock-ppm "$PPM"
```

Exit 0 means no trace flags. Exit 1 means investigation is required. Exit 2 means the file, conditions or uncertainty inputs are unsuitable. No result authorises power or fabrication.

### Reproduce the analysis

```sh
python3 c37/recharge.py
python3 c37/recharge_plot.py
python3 c37/recharge_test.py
python3 c37/recharge_spice.py --spice
```

The last command requires ngspice. Omit `--spice` to check the recorded rows only. The [synthetic tests](recharge_test.py) and simulated waveform are software checks. No hardware measurements are recorded.
