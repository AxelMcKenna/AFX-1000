# C48B display power review

**Keep C26 on the controller. Hold fabrication, orders, flashing and powered use.** The model supports removing both cable splices. With the same 170 mm leads and matched component assumptions, the AC current through the plug fell by at least 26% and local LED rail ripple fell by at least 3% across the cases sampled. The current drawn from the power board sometimes **increased**. The audio outputs still need a noise test.

[Adapter and startup](SUPPLY.md) · [One-page comparison](power.svg) · [Eight display states](../c46/scan.csv) · [Reference results](scan-reference.csv) · [Largest readings](scan-max.csv) · [Largest paired ratios](scan-pairs.csv) · [Assembly guide](README.md)

## Which patterns to try

The [C44 encoder study](../c46/SCAN.md) identified eight useful frames. At 71 BPM in the basic state, 20 input and 11 output bars light 2, 9, 16, 14, 3 and 2 sinks in successive rows. With 15 mA per sink, 8 µs on and 0.5 µs blank, the LEDs draw 108.24 mA on average. The first scan harmonic is 75.33 mA RMS. The controller draws other current too. Keep the 350 mA display budget.

| Calculated at 71 BPM, basic, 20 / 11 | Earlier inline | C48B | C48B with shorter trial leads |
| --- | ---: | ---: | ---: |
| J4 current at 19.61 kHz, mA RMS | 73.46 | 36.22 | 36.97 |
| Local VLED ripple at 19.61 kHz, mV RMS | 15.66 | 13.32 | 13.30 |
| Supply lead AC current through 1 MHz, mA RMS | 49.89 | 37.05 | 37.81 |
| Reservoir AC current through 1 MHz, mA RMS | 42.71 | 45.92 | 45.54 |

These are the reference parameters below. On C21 the supply wire feeds a split beside the plug. The current in that wire differs from the current through the contacts. On C48B the wire and contacts carry the same supply current to the split on the board.

- Also check **88 BPM active, 20 / 20**. This has the highest sampled mean, 181.18 mA. With 600 nH of lead inductance, 564 µF, low assumed ESR and the other parameters in the [paired table](scan-pairs.csv), the AC current in the supply wire rose from 10.47 to 11.95 mA RMS on C48B. That is the largest relative increase, 14.1%, for equal lengths. The largest absolute C48B value across all sampled states was 59.61 mA RMS.
- Check **211 BPM active, 20 / 11** for the highest sampled C48B VLED ripple through 1 MHz, 17.96 mV RMS. This is the driver supply. The 5 mV peak silent-output criterion applies at the audio outputs.
- The [cord trial](README.md#first-trial-with-no-electronics) shortens the display wires to 152 and 143 mm. Its highest supply current ratio is 1.163. The model changes wire resistance and sweeps the same inductance range for each layout. Keep all real leads uncut.

![Calculated connector current and local driver rail drop at 71 BPM](power.svg)

## Ramp and retained charge

At start, the capacitor also charges through J4. For an assumed linear ramp from zero to 5.1 V in 21 ms, C26 alone needs **114 mA**, or **120 mA** including nominal P.C1, C2 and C5. At 5.355 V in 10 ms with 564 µF the panel capacitors need **315 mA**. This is charging current alone, before display activity, Seed, converter and other loads. The [27 ramp examples](ramp.csv) use I = C ΔV / Δt. Measure the slope at the capacitor. The [8.2 nF slew setting and 58.46 ms slow example](../c33/protection.md) give context. None of the example slopes bounds actual inrush. Do not connect J4 live.

After source removal, a charged controller can feed STAR5. In the [180 decay examples](coast.csv), the 470 µF part, 24 µF of panel ceramics and 26.1 µF on W total 520.1 µF nominal. The two fitted divider paths are 103.1 kΩ and 168.1 kΩ in parallel. With that capacitance and 50 mA of additional constant load, falling from 5.1 V to the W.U7 nominal 4.176 V threshold takes **9.60 ms**. At 350 mA it takes **1.37 ms**. With the dividers alone it takes **6.64 s**. These are alternative loads, not bounds or a service delay.

The model integrates C dV/dt = −I − V/R, assuming one common voltage, an isolated input and no external drive. The second threshold is 4.073 V. The extra 100 µF cases illustrate unmodelled storage. Actual loads, converter operation, USB paths, rail isolation and supervisor behaviour change during dropout. An unplugged panel loses the divider paths altogether. **Disconnect both USB leads and verify discharge at C26 and the other rails before service.** RUN does not isolate power.

## Measurements for a separately approved prototype

1. With all connections made cold, record the initial conditions and instrument uncertainty. Capture input current, W.STAR5, W.READY, C26 voltage and J4.3 current during startup, interrupted ramps and restart. Check inrush, current limiting, rail overshoot, reset and any reverse current. Include the full assembly. Keep the [insert startup limits](../c33/protection.md) separate from the panel charge estimate.
2. Compare the blanked display with all eight frames at fixed gain and load. Use a fixture to set the bars without overdriving the inputs. Measure the J4.3 conductor separately, the voltage across C26 and the local VLED supply relative to local ground. Avoid creating another return through the instruments. Retain raw edge captures and synchronous spectra. Correlate with both [stereo recordings](../c46/SCAN.md) and the [shared return checks](../c37/TEST.md). Investigate any unexplained peaks, clicks or supply dips.
3. On source loss record actual source disconnection, W.U7 sense crossing, insert FUSED5 and local +5 V thresholds, relay gate and both contacts on a common timebase. The STAR5 calculation cannot time the [insert supervisors](../c46/README.md#what-the-timings-mean). For isolated loss of the insert feed with 3.3 V maintained, use the [paired trace checker](LOSS.md). Apply the [fault test](../c37/TEST.md#wet-to-dry-fault-recording) from the applicable measured fault threshold. Require both poles settled dry and Q1 gate ≤0.40 V within 5 ms including uncertainty. Report source removal to dry separately. Check the 5 mV peak silent-output limit, contact bounce, unintended reclosure and hot restart.

## Reproduce the calculation

Run `python3 c48_power.py` in the model directory or the extracted review root with NumPy installed. Run `python3 c48_spice.py` there with ngspice for an independent time-domain calculation. Neither uses hardware.

The [frequency model](../c48_power.py) uses a stiff source at W.J4, a dedicated display pair and one lumped ceramic branch at the driver. It reduces the [C21](../c21/copper.json) and [C48B](copper.json) copper matrices to loop resistances. For each grid, reference the supply to J4.3 and ground to J4.4. Sum the two matrices for the C26 and U1.16 / U1.41 loops. Their mutual resistance is the common branch. Subtract it from each diagonal for the remaining branches. The finer C48B grid gives 0.957 mΩ common, 8.899 mΩ to C26 and 142.160 mΩ to U1. Use 60 mΩ per metre of wire and 4 mΩ per conductor for terminations. The earlier inline tap is ideal, with zero splice loss.

| Parameter | Reference | Values sampled |
| --- | ---: | --- |
| Copper grid | 1 | 1 finer, 0 coarser |
| Each mated contact, mΩ | 20 | 10, 20 |
| Lead loop inductance, nH | 300 | 100, 300, 600 |
| Reservoir, µF | 470 | 376, 470, 564 |
| Effective series resistance, mΩ | 56 | 20, 56, 120 |
| Reservoir branch inductance, nH | 10 | 10, 30 |
| Local ceramics, µF | 12 | 6, 12, 24 at 10 mΩ and 2 nH |
| Route to driver, nH | 60 | 20, 60, 120 |

The [Rubycon specification](https://datasheet.lcsc.com/datasheet/pdf/50f3a841f85dfb5d88741d8067095ef9.pdf) lists **impedance** of at most 56 mΩ at 100 kHz and 20 °C. Using that number as an illustrative series resistance does not establish ESR at 19.61 kHz. The 945 mA rating at 100 kHz and 105 °C needs frequency and temperature review. The highest calculated C48B capacitor current here was 77.74 mA RMS from display harmonics alone. Include converter ripple and actual temperature in qualification.

For each of 15,552 cases per layout, sum squared RMS amplitudes over 51 harmonics of the 51 µs frame. Exclude DC. Each paired ratio uses the same frame and assumptions on both sides. These are sensitivities. They omit parallel ground paths, driver overhead, edge content above 1 MHz, distributed capacitance, source impedance, converter interaction and audio coupling. Parasitics can change when relocating the capacitor. Keep the [full DC return calculation](current.csv) for steady loads.

The [ngspice check](../c48_spice.py) drives six independent current pulses with 8 ns edges and samples the last of 20 frames. It checks all six metrics at 71 BPM on three layouts and the two worst paired feed increases at 88 BPM against the frequency model. A relative mismatch of 0.1% fails the check. Agreement tests the equations and implementation under shared assumptions. No physical captures are included.
