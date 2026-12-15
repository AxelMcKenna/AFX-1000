# Regulator and insert startup review

**Engineering hold. This is an unrouted option for W.** Keep the C49 PCB and purchase list unchanged. The proposed [pin changes](proposal.csv) replace U4 and add two supervisors. The controller, insert PCB, cable count, lever and audio circuit stay the same. The option requires a new power layout and stencil.

## Decision

The earlier [passive delay](../README.md) can retain enough charge through a short interruption to skip its delay. Here a supervisor actively resets the insert timer when the regulator enable falls. Moving the delay to a separate timer also keeps a pulse on the converter's power-good output from resetting U15's fault latch.

**The effective current limit determines whether this works.** With too little available current, REG5 sags when the insert connects. With too much, startup can trip W.U1. The data sheet does not guarantee either of the two successful test currents at this operating point.

| Assumed U4 input ceiling | Cases flagged out of 9,216 timed starts | Highest modeled input demand | Largest REG5 sag |
| ---: | ---: | ---: | ---: |
| 410 mA | 1,968 | 1.647 A | 790 mV |
| 630 mA | 0 | 1.867 A | 0 mV |
| 900 mA | 0 | 2.137 A | 0 mV |
| 1,268 mA | 3,912 | 2.505 A | 0 mV |
| 1,950 mA | 6,504 | 3.189 A | 0 mV |

Zero sag means the ideal source met the average charging demand. Expect real ripple and transient loss. The [full results](results.csv) include direct enable and a slower ramp as controls. At 630 mA the direct configuration showed 540 possible switch dropouts. At 900 mA it showed 360. The delayed cases cleared the insert threshold within 108.473 ms against a 116 ms screen. These are deterministic stress cases with different initial states and group sizes. Their proportions do not predict field failures.

**A charged restart is only covered if the timer resets and the other loads are quiet.** With STAR5 settled, the display lit and boost drawing its limit, only 485 mA remains for U4 against the provisional 2.252 A input reference. A new 630 mA surge could exceed that budget. The existing READY delay blocks a cold boost start. It cannot be assumed to block every short dip. Keep the [simultaneous load test](../../README.md#what-improves).

## Circuit review

- The [TPS63050RMWR](https://www.ti.com/lit/ds/symlink/tps63050.pdf) has a different package and pin order from the TPS63000. Use the adjustable RMW version for analysis. Pin 10 low selects the reduced current setting. Pin 6 high forces PWM. Pin 8 is diagnostic only. Section 8.3.1 says PG can fall during current limiting. Do not drive U15 from PG. Table 4 supports 2.2 µH and a 90 µF nominal bank between its 66 and 100 µF examples. Recheck actual biased inductance, saturation, capacitance, stability and switch-loop layout. In particular, requalify the noise floor and beat products at the new typical 2.5 MHz switching frequency.
- R17 and R43 form the upper feedback arm at 36.5 + 8.45 kΩ. R18 is 8.45 kΩ. C18 is 10 pF from FB5 to ground per Figure 9. Using ±0.2% per resistor, ±1.1% regulation, ±100 nA bias and ±10 mV additional error gives 4.969–5.143 V. Check this assumed error allowance including the lower resistance than the data sheet example. Retain the independent overvoltage comparator. Review shorts and opens on both upper resistors.
- [U18](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) monitors VANA near C17. The **V** pinout places RESET on 1, VDD on 2 and ground on 3. Its output and the existing U11 shutdown sink share QUAL. R30 now uses the 60.4 kΩ **0805** from R3. U4 requires EN at or below 0.30 V for a guaranteed low. R44 and R45 divide QUAL at the U4 pin to leave margin when U18 clamps at 0.30 V. Keep EN4 short and free of added probe capacitance.
- [U19](https://www.ti.com/lit/ds/symlink/tps3808.pdf) is the G18 version used at A.U26. PROTECTED powers it independently of the switched rails. It monitors QUAL and holds U15.3 low through a fresh delay after a recognized low. The 680 pF timing capacitor on pin 4 gives about 4.39 ms nominal by equation 1. R46 pulls INSERT_EN up to REG5. Keep U15.1 on REG5. Brownout of REG5 can still reset U15 internally. Verify the timer cannot repeatedly clear a real fault, including a bouncing KILL or a weak supply.
- With 4.08–5.50 V at R30, ±13 µA QUAL leakage, ±0.5 µA EN4 leakage and the modeled divider tolerances, minimum released QUAL is 1.797 V and minimum EN4 is 1.592 V. The U19 rising threshold estimate is 1.737 V at the upper corner. Worst calculated EN4 low is 0.272 V rounded up. Check the assumed leakage and VANA loss, the 100 µA U11 sink condition and U18 operation during partial power. Clocked noise can use up these small margins.

## Limits and reproducibility

Run `python3 c49/sequence/regulator/check.py` from the model directory or extracted archive with Python 3.10+, g++ with C++20 support and ngspice. It rebuilds [the solver](ramp.cpp), compares its output with the committed table, checks the [estimate and logic levels](report.json) and runs the [shutdown fixture](shutdown.cir). The main verifier reruns the detailed simulation with `--spice`.

1. The solver integrates charge on a 50 or 108 µF regulator bank and a 65.12 µF insert with 25.53 mA preload. A forward-only 135 mΩ path limits current to 230 or 305 mA. The source supplies the lesser of demand and an assumed input-current ramp converted at 70% or 90% efficiency. Below the input voltage, constrain the output current to efficiency times available input current. This approximation omits loop dynamics, switching ripple, thermal limits, reverse current, off-state leakage and UVLO retries. Flag a possible dropout and give no credit for recovery.
2. The startup section describes a typical 1 µA soft-start source, while the electrical table gives 3.2 µA for TPS63050. Test both with 1.3 V full scale and a linear current ramp. The 410 and 1,268 mA examples approximate 65% of the tabulated 630 and 1,950 mA limits at a different voltage. Figure 3 is for the fixed 3.3 V part. No selected resistor guarantees a particular ceiling. The 900 mA case is an intermediate sensitivity point.
3. Test the [cold-start supply ramps](../../COLD.md) with 4.116 V earliest release for current and the slow supervisor assumptions for timing, plus 100 µs typical converter delay. Compare 8.2 nF with 680 pF at ±5%. Direct starts check 2.35 and 2.45 V switch thresholds and 0 or 3 ms delay. The timed option sweeps 2.35 and 6.60 ms of effective additional hold from switching start and assumes 2.45 V UVLO. These hold times include assumed timer variation, release skew and stray capacitance. Verify them with actual components.
4. The 680 pF trials start the soft-start ramp at 0%, 50% or 100%. REG5 starts at 0, 0.20 or 2.34 V, with 5.17 V also tested under timer hold. The insert begins empty. The long-ramp reference starts discharged. For all 84,480 cases, check charge conservation each step and count a flag seen at either 1 µs or 0.25 µs. The table reports finer-step peaks and disagreement counts. Check sag above 200 mV, UVLO, 3 ms continuous switch limiting, 10 ms rail lag, 110 and 116 ms deadlines, incomplete charging and input demand. The model does not demonstrate safe short-circuit handling.
5. The shutdown fixture uses a 40 Ω sink to a 94 mV reference, 25 pF on QUAL and a separate circuit for each EN4 load. The modeled EN4 fall through 0.30 V takes about 99, 196 and 489 ns at 5, 10 and 25 pF. This excludes comparator and latch propagation, U11 propagation, actual U4 shutoff and inductor discharge. Verify the entire [overvoltage response](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c33/protection.md#what-happens-if-the-insert-regulator-fails) against the 1 µs budget. A larger part, a longer trace or a probe can change it.

Before committing to a layout, obtain a guaranteed or independently qualified input-current range at the real rails and temperature. Review an isolated fixture for a 2 ms interruption and shorter pulses. The TPS3808 SENSE timing specifies a 20 µs pulse under stated conditions. Verify actual QUAL low duration, CT discharge, U4 soft-start residual, U15 enable and latching, all rail waveforms, simultaneous loads, connector temperature and relay dropout. The 2 ms passive-delay counterexample is still relevant whenever a timer reset is missed.

## One-unit cost sensitivity

The conditional total is **NZ$797.26**, up **NZ$5.23** from C49, with the same parcels, PCB and stencil allowances, owner assembly and GST assumptions. The calculation removes U4, R18 and C18 packs worth NZ$3.84. R17 is also used on A. Other changed resistors and the extra bypass fit existing pack counts.

| New or enlarged order line | Basis on 16 December 2026 NZDT | Added NZ$ incl GST |
| --- | --- | ---: |
| [TPS63050RMWR](https://www.ti.com/product/TPS63050/part-details/TPS63050RMWR) | TI 1–99, US$2.081 | 4.44 |
| [TLV803EB42VDBZR](https://www.ti.com/product/TLV803E/part-details/TLV803EB42VDBZR) | TI 1–99, US$0.631 | 1.35 |
| [TPS3808G18DBVR](https://www.lcsc.com/product-detail/C129330.html) | Existing order grows from three to four | 0.98 |
| [10 pF C0G](https://nz.element14.com/yageo/cc0805jrnpo9bn100/cap-10pf-50v-mlcc-0805/dp/3369276) | Ten at NZ$0.086 ex GST | 0.99 |
| [680 pF C0G](https://nz.element14.com/yageo/cc0805jrnpo9bn681/cap-680pf-50v-5-c0g-np0-0805/dp/718543) | Ten at NZ$0.114 ex GST | 1.31 |

The element14 basket becomes NZ$69.67 before GST if all other lines remain eligible. Confirm live stock, combined shipping, cut tape, stencil and assembly quotes. No parts have been ordered.
