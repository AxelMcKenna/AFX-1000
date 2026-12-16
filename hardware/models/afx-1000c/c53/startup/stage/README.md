# C53 Home 129k · Delaying the processor supply

**Test the shared enable first. Keep the existing PCB on hold.** The proposed change puts a soft-start switch in the Seed feed on the power board. The existing regulator enable signal would start both devices. The display capacitor can charge first, and the input protection keeps its present setting. The proposed switch is absent from the [129k board and order](../../precision/README.md). This is a circuit study with no hardware measurements.

![Two matching examples comparing the existing and proposed connections](handoff.svg)

The left example assumes 40% of the provisional current limit below 1.90 V. The direct connection stalls. The right assumes 60%, enough to get past that point. With the direct connection the processor input reaches 4 V and falls back to **3.583 V** as the regulator starts. With the shared enable it crosses 4 V later, after the dip. The [Seed3 data sheet](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf) gives a 4–17 V supply range. A second crossing is a warning. It does not establish whether the processor reset.

## Which signal should turn the switch on?

[Full comparison](summary.csv) · [Step sensitivity](sensitivity.csv) · [Thresholds, retained charge and shutdown](results.json) · [64 ngspice tests](enable.csv)

| Seed feed | Cold cases at 1 µs | Stalled below 1.90 V | Fell back under 4 V | Lowest VANA after U4 enabled |
| --- | ---: | ---: | ---: | ---: |
| Present direct connection | 1,536 | 384 | 405 | 3.640 V |
| Switch sensing STAR5 | 6,144 | 0 | 1,308 | 3.641 V |
| Switch sensing REG5 | 6,144 | 0 | 0 | 4.050 V |
| **Switch sharing REG_EN** | **6,144** | **0** | **0** | **3.668 V** |

The 2 µs repeat changed 27 dip classifications, all in the first two rows. No failures appeared in the last two rows at either step. The extra cases test switch timing and component variation. The counts are engineering comparisons, with no probability attached.

**REG5 gives the best cold-start margin on VANA.** But REG5 is backed by nine capacitors. A divider could leave the switch enabled on a quick restart. With 108 µF initially at 5.17 V and only the nominal passive dividers connected, the [discharge calculation](residual.py) takes 457 ms to get below the highest rising threshold and 804 ms to get below the lowest falling threshold. With a 25.53 mA load until 2.45 V, those times fall to 7.8 and 53.8 ms. Neither is a prescribed waiting time. Real loads, reverse drive and partial discharge need measurement.

**REG_EN avoids relying on REG5 discharge.** W.U18 monitors the filtered input, and W.U11 can pull this node low on a fault. It also avoids two divider resistors. The tradeoff is less regulator input margin during the handoff and added loading on a sensitive shutdown signal. A retained high REG_EN, late bias or a partially powered controller can still defeat sequencing.

## Proposed change on W only

Use the [TPS22953 data sheet](https://www.ti.com/lit/ds/symlink/tps22953.pdf), sections 6, 7, 9 and 11–12. The candidate is **TPS22953DQCR**, a 10-pin WSON with a soldered ground pad. The similar TPS22954 discharges its output when disabled. That behaviour is outside this study.

| Proposed placement | Connection to review |
| --- | --- |
| W.U19 | Pins 1 and 2 to STAR5. Pin 3 to PROTECTED. Pin 4 to REG_EN. Pin 5 and exposed pad to GND. Pin 6 to C41. Pin 7 PG unused. Tie pin 8 SNS to OUT at pins 9 and 10. Feed only W.J4 pin 1 from OUT. |
| W.C40 | 1 µF ceramic, STAR5 to GND at IN. The existing W.C5 stock is a candidate. |
| W.C41 | 1 nF ceramic, rated at least 25 V, CT to GND. Verify tolerance and effective value. |
| W.C42 | 100 nF local bypass from PROTECTED to GND at BIAS. Check placement, input capacitance and source transients. |

Leave J4 pin 3 on STAR5 for display and C26. Preserve both returns, relay interlocks, W.R15 and the original harness pin order. No software command is needed. There are four extra surface-mount placements and a thermal pad. The [NZ$774.51 estimate](../../purchasing/README.md) excludes this option. Check availability, stencil, routing and assembly cost before adopting it.

- With shared enable the largest modeled request before 1.90 V falls from 1.242 A to 0.385 A. The largest Seed feed during the subsequent ramp is 0.917 A. Latest 4 V crossing is 101.23 ms from RUN, including the assumed 42.02 ms launch allowance. REG5 and the insert cross 4.356 V by 97.68 and 101.53 ms respectively.
- With 40 mΩ additional resistance at 851.36 mA, the extra drop is 34.1 mV and steady dissipation is about 29 mW. This would leave about 4.444 V at the [cord study's lowest DC result](../../cord/results.json) with all other losses unchanged. Re-extract the revised copper. The existing 14 mV boost headroom is small.
- The [gate calculation](gate.py) adds ±0.1 µA of enable leakage. At 512 static corners, REG_EN stays above 2.065 V at reset. The switch needs at most 0.750 V to assert. The independent override holds below 98 mV in the transient fixtures, below the switch's minimum 0.560 V falling threshold. Total enable capacitance is assumed to be 10 or 100 pF. Confirm it with U19 and its routing present.
- At the original assumed upper bounds of 4.57 V on START_SENSE and 5.10 V on REG_EN, only 66 nA remains in one current inequality. This is sensitive to the chosen bounds. A second static check permits 4.70 and 5.25 V and stresses leakage by 1 µA instead of 0.1 µA. Both nodes still move inward at those upper limits, with calculated resistive override current at most **99.28 µA against 100 µA**. This excludes capacitive pickup and switching overshoot. The looser bound without the two node constraints exceeds 100 µA. Keep U11 shutdown as a bench acceptance item.

## What could invalidate this choice?

1. Check the actual Seed load and eFuse current first. [The original stress case](../LIMITS.md) deliberately applies a large running allowance at low voltage. A consistently light cold load may allow the present board to stay simpler.
2. Check the relationship of BIAS, IN, EN and OUT during slow adapter connection, a short RUN interruption, a latched fault, residual charge and device removal. TI section 9.3.11 warns of uncontrolled slew if EN precedes both supplies. The switch can restart on a falling SNS after a valid high and can recover from thermal shutdown. Its reverse blocking operates when disabled. Do not rely on it as an independent fault latch.
3. Check unpowered Seed audio pin voltages with source audio present, the insert and display interfaces for backfeed, relay bypass, regulator stability, current peaks, temperature, noise and audible clicks. Verify fault shutdown with the controller absent as well. These tests need separately reviewed hardware. No plots, fabrication or powered use are released by this study.

## Reproduce

From the model directory with the repository root on PYTHONPATH, run `python3 -m c53.startup.stage.verify --spice`. Omit `--spice` for the recorded enable transients. Use Python 3.12, NumPy 2, g++ with C++17 and ngspice 44.2. The [solver](../sequence.cpp) shares the [U4 and U15 equations](../../../c52/startup/converter.hpp) with the [original coupled model](../../../c52/startup/README.md). For a single trace compile the solver with assertions enabled and pass the time step in µs and the row ID. The chart uses 1 µs cases 86, 94, 14162 and 14194.

- Two STAR5 targets (4.55 and 5.355 V), three slopes (10, 21 and 58.46 ms to target), 40% or 60% of 2.252 A before 1.90 V, and 4.05 or 4.30 V filtered enable. Separate Seed storage of 10.1 or 12.12 µF pairs with 408 or 624.12 µF on STAR5, plus 0.8 or 1.2 µF for switched cases. Seed demand rises linearly to 851.36 mA at 1.7 or 3.3 V. Other demand reaches 50.15 mA, plus 0.25 mA in switched cases. The harness and board are reduced to a 60 or 100 mΩ path, plus 14 or 40 mΩ when switched.
- REG5 has 50 or 108 µF. U4 pairs 1.6 A with 90% or 2 A with 70% conversion. U15 starts at 2.45 V with zero or 3 ms additional delay and a 305 mA limit. The insert uses 65.12 µF and 25.53 mA. The solver checks charge on all three networks. It excludes the later boost start and assumes a dark display.
- TI equation 4 gives about 0.370 ms/V for 1 nF. The shared switch tests 0.185 and 0.740 ms/V independently of zero or 0.9 ms delay. The two divider comparisons pair those rates with 0.1 and 0.9 ms delay respectively and use 33 kΩ over 10 kΩ. These timing points are assumptions. The switch model caps the forward drive with a linear ramp, ignores reverse input current and treats shared enable as simultaneous with U4. It does not model protection silicon, actual edge skew, switch restart dynamics or a source with finite response.
- The solver stops on a failed condition, completion or 80 ms from the start of slew. The early current column gives demand before limiting. Completed-case loss integrates pass current against the target minus STAR5. The switched path integral includes wire loss. Neither predicts junction temperature. The gate fixtures independently impose the ramp and a settled reference. A complete physical restart remains unverified.
