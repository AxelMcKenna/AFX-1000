# C49 startup circuit alternatives

**Keep the existing C49 design on hold.** These are circuit studies. Neither the PCB nor its order sheet contains the changes below. The most promising option adds a 4.2 V supervisor and three passives on W. It avoids a long control trace from the main switch to the regulator. No change to the controller, audio path, wiring or display is needed for this comparison.

The [regulator and timer follow-up](regulator/README.md) tests a different circuit for retained charge, sag and peak current. Its estimate includes a change of U4, two supervisors and their support parts.

## Decision

The main switch W.U1 charges STAR5. W.U4 then has to charge its REG5 reservoir and W.U15 connects a second reservoir in the insert. Starting each job separately reduces peak demand. Starting too late can also leave the insert unpowered when protection arms.

| Option | Requests above 2.252 A in 864 cases | Worst request with 1–10 ms ramps | Added W placements |
| --- | ---: | ---: | ---: |
| C49 early start (`current`) | 228 | 4.174 A | 0 |
| Delay U15 only (`rc`) | 152 | 3.036 A | 3 |
| Wait for U1 power good (`pg`) | 3 | 2.304 A | 3 |
| Power good and delayed U15 (`split`) | 0 | 1.851 A | 6 |
| Local voltage supervisor and delayed U15 (`sense`) | 0 | 2.123 A | 4 |

The [timing comparison](timing.csv) changes the ranking. Waiting for power good exceeds the 10 ms STAR5 to REG5 limit in six of 30 cases. The local supervisor stays within it in all 30, with **8.695 ms** worst lag and INSERT5 crossing 4.356 V by **112.238 ms** against the 116 ms limit. Voltage sensing lets U4 start near the end of the STAR5 ramp. U1 may still be actively limiting at that point. Its power-good output only releases after gate overdrive, when a new overload could instead trip the breaker.

The [demand table](demand.csv) shows why the supervisor is still a study. For a **0.5 ms** REG5 rise, 108 of 216 requests exceed the reference, peaking at **3.118 A**. A precharged enable node can also defeat the delay. Keep the current limits, local bank and shutdown path intact. Resolve both cases before routing this option.

## Circuit definitions

All designators refer to W. The [passives](parts.csv) come from existing C49 pack quantities. Population alternatives are mutually exclusive.

- **Insert delay** used by `rc`, `split` and `sense`. U15.1 stays on REG5. U15.3 moves from REG5 to INSERT_EN. R46 feeds this node from REG5 through 124 kΩ. R47 (100 kΩ) and C39 (100 nF) return to ground. R47 provides a discharge path even if the feed opens. Retain R38 and the shunt monitor. An open R47, missing capacitor, power dip or charged restart needs its own check.
- **Local supervisor** used only by `sense`. W.U18 is [TLV803EB42VDBZR](https://www.ti.com/product/TLV803E/part-details/TLV803EB42VDBZR). The **V pinout** is pin 1 open-drain RESET to REG_EN, 2 VDD to VANA by C17 and 3 GND. This differs from the existing U14 pin order. Retain the R30 pull-up and independent U11 shutdown sink. U1.3 stays unused and U1.4 grounded. Do not load REG_EN with the insert delay capacitor. Check the local bypass and interference with U4 feedback and VANA before layout.
- **Power good** used only by `pg` and `split`. U1.4 moves from ground to the R43/R44 divider on STAR5 (22.1 kΩ over 10 kΩ). U1.3 is the additional open-drain sink on REG_EN. R45 adds 68.1 kΩ to ground at REG_EN to keep PG within its 5 V operating range. With ±1.5% resistors, 4.30–5.50 V VANA and ±15 µA total leakage the released node calculates to 1.607–3.302 V. The PG threshold calculates to 3.765–3.959 V rising and 3.422–3.614 V falling using ±0.2% divider parts and ±1 µA leakage. Confirm the 0.4 V low limit at U4 under partial supply and verify low-level drive. The deasserted PG specification at low input can reach 1 V. Never rely on PG alone to force a shutdown.

Using [TI's quantity 1–99 price](https://www.ti.com/product/TLV803E/part-details/TLV803EB42VDBZR) of US$0.631 on 16 December 2026 NZDT, the local supervisor adds about **NZ$1.35** at NZ$1.856944 per US dollar and 15% GST. One unit would be **NZ$793.38** if combined into the existing TI shipment at the same freight and assembly costs. Confirm cut tape, stock and actual checkout. This estimate excludes any layout or stencil price change. The C49 order remains NZ$792.03 under its [delivery assumptions](../README.md#delivered-cost).

## How to reproduce the comparison

Run `python3 c49_sequence.py` from the model directory in a full checkout with ngspice and the C49 verification dependencies. The extracted review archive also supports `ngspice -b c49/sequence/enable.cir` and `ngspice -b c49/sequence/sense.cir` independently. These are imposed waveforms and ideal switch models. They do not simulate the converter loop, eFuse, actual comparator propagation or thermal behaviour.

1. Use the [earlier cold-start loads](../COLD.md#what-to-test-first) and their 1.9 V start group for the reference. Each row of 216 cases counts the worse of the two RC timing examples for each original case. Use 1, 2, 5 and 10 ms for the main comparison. Test 0.5 ms separately. Allow 1 mA extra for each proposed circuit as a whole. Include STAR5 charging before PG releases. The counts are sensitivity tests, with no probability assigned.
2. For PG assume STAR5 settles before U4 draws current. For the local [supervisor](https://www.ti.com/lit/ds/symlink/tlv803e.pdf), use 4.116 V for earliest startup demand, taking no credit for hysteresis or delay. For latest timing take 4.2 V +2%, 1.5% hysteresis, 20 mV VANA loss and 100 µs to release REG_EN. Verify all these margins with R30 and the actual input slew. Datasheet delay tests specify overdrive that may be unavailable here. The PG timing example adds 12 µs without extra gate delay. Both options use the 33.16 ms main enable and 8 ms start allowances, 4.927 V final REG5 for timing and 5.17 V for current.
3. Use ±1.5% resistors, 65–120 nF effective C39, ±0.5 µA EN current and 0–0.20 V initial INSERT_EN. Test [U15](https://www.ti.com/lit/ds/symlink/tps2553.pdf) thresholds at 0.66 and 1.10 V. Allow up to 3 ms after both UVLO and EN for turn-on. Verify the input transition rate, actual delay with this load and possible leakage below UVLO. The [24 RC checks](enable.cir) compare the analytical threshold times with ngspice.
4. For an independent upper bound assume linear REG5 from zero and a continuously rising or settled local input. Through 1.9 ms the earliest modeled EN crossing follows the end of the ramp. Bound bank and insert currents separately. For longer ramps add the full 305 mA to bank current at 1.9 ms. During the STAR5 ramp the voltage ratio increases, so extending the ramp to the REG5 endpoint bounds the ratio before STAR5 settles. The sum of the charging term and reciprocal input voltage term is convex in STAR5 slew. Check both endpoints, 0 and 0.5355 V/ms. Once settled, drop STAR5 charging and use the starting voltage as a conservative floor. This gives 2.123 A for the supervisor under these assumptions. A kink, plateau, restart, overshoot or current limit can invalidate this comparison.

## Shutdown and restart

In the [two independent fixtures](sense.cir), the ideal U11 sink took about 12.5 ns to discharge the assumed 100 pF load to 0.4 V. This checks the electrical connection only. The separate U15 fixture gave **1.743 V** on INSERT_EN after 2 ms with REG5 forced to zero. It took **17.51 ms** to fall to 0.20 V. Retaining 1.74 V in the otherwise cold 1 ms example raises demand to **2.607 A**. An actual brief outage can also leave the banks charged, keep the display lit, reset the converter or latch the unit off. The example isolates loss of delay and does not predict the net result of a particular interruption.

The decisive measurements are the actual U4 ramp shape and current, reset timing, residual voltages and true cessation of switching after KILL. Use the [cold trace checker](../COLD.md) for discharged starts only. Preserve separate synchronized records for warm restarts, U18 stuck low or open, U15 partially powered, missing C39, actual contact state, repeated dips and U4 feedback faults. Confirm the original shutdown time, overvoltage and thermal limits and the absence of nuisance trips. Keep fabrication and powered use on hold.
