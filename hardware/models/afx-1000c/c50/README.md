# AFX-1000C · C50 power board review

**Engineering hold.** C50 is a separate population of the C45B S2 board. It changes four parts from C49 to address a switch timing problem and two stock shortages. Keep C49 as the reference. No approval for orders, fabrication, flashing or powered use.

[KiCad project](power/power.kicad_pro) · [Schematic](power/power.kicad_sch) · [Routed board](power/power.kicad_pcb) · [Power SMT list](power-smt.csv) · [Positions](positions.csv) · [Whole-unit estimate](estimate.csv) · [Checks](checks.json)

## What changes during a restart

The power switch sends the same RUN signal to two filters. One enables the main supply at U1. The other starts U14's protection timer. If the main supply shuts off while U14 keeps counting, the next start may have too little time to charge the insert before protection arms. Short interruptions that leave the main supply running are a different case.

![Main enable and supervisor voltages on both designs during a 36 ms interruption](switch.svg)

In this [simulation](switch.cir) RUN rises to 5.35 V, drops at 295 ms and returns at 331 ms. U14 uses 270 ms delay and a falling threshold 2% below nominal. Each design uses its smallest screened C1 and largest C34. The dashed lines show the high U1 falling threshold and low U14 falling threshold.

- **C49** reaches 1.075 V at MAIN_EN while FILTERED_RUN is still 2.927 V. U1 can disable while U14 retains 263 ms. DEADLINE crosses 2.14 V only 6.882 ms after RUN returns.
- **C50** reaches 1.239 V at MAIN_EN. U14 resets and DEADLINE crosses 291.874 ms after RUN returns. At 45 ms off, both main enable signals go below cutoff and both timers reset.
- During a 20 ms interruption both enable pins stay above 1.8 V. C50's timer expires during the interruption. Its negative [crossing time](switch.json) is relative to the return of RUN. No restart is inferred from that timestamp.

The fixture models the control pins. Whether STAR5 actually falls, how much the insert discharges and whether a latch operates require simultaneous rail and logic measurements.

## Four changed placements

| W location | C49 | C50 | Inspection |
| --- | --- | --- | --- |
| U13 | SN74LVC2G14DCKR | [SN74LVC2G14DCKRG4](https://www.ti.com/product/SN74LVC2G14/part-details/SN74LVC2G14DCKRG4) | Same dual Schmitt inverter and six-pin DCK footprint. Check CF5 marking, NiPdAu finish and pin 2 ground. |
| U14 | TLV803EA29DCKR | [TLV803EA30DCKR](https://www.ti.com/product/TLV803E/part-details/TLV803EA30DCKR) | 3.08 V falling threshold, marking 30A, DCK, pin 1 ground, pin 2 open drain. Check moisture level 2 handling. |
| R34 | 6.81 kΩ | [ARG03BTC1002](https://www.lcsc.com/product-detail/C309083.html) | Same 10 kΩ pack as R21. Require ±0.2% including drift. |
| C34 | 10 µF | [C2012X7R1V475KT000E](https://www.lcsc.com/product-detail/C76651.html) | Same 4.7 µF 35 V X7R pack as C2 and C4. Require 4.10–4.90 µF effective. |

Retain C49's W.R38 at 100 kΩ and A.C500 at 47 µF. Retain the C49 firmware, audio insert, controller, wiring and case. The separate regulator and interlock studies are excluded. The [reference design](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c49/README.md) describes the remaining assemblies. Only the power project is in this review package.

**The C45B POWER S2 silk is unchanged.** Identify the assembly by a separate C50 label and the inspection record. Use the C50 placement file and parts list together. Do not mix C49 service files with this population. All 100 SMT locations and their paste apertures are retained. The PCB generator checks byte identity outside the component value fields. KiCad 9.0.2 reported zero ERC and DRC violations, unconnected pads or schematic parity errors.

## Selection and cost

**NZ$798.01 for one DIY unit**, including 15% GST and NZ$179.48 in delivery allowances. Relative to the refreshed C49 estimate of NZ$796.33, the supplier split and two chip changes add NZ$1.91. Reusing R21 stock eliminates a NZ$0.23 resistor lot. C34 uses the fourth of five capacitors. The [sourcing study](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c49/sourcing/README.md) gives the price basis on 16 December 2026 NZDT. Retain both Mouser and TI parcels. Allow another NZ$29.90 if element14 delivery is charged. Prices, minimum lots, one-piece cut tape and stock need confirmation. This assumes free printer access, paid filament and owner assembly. Tools, screening labour, extra lots and rework are excluded.

**Capacitor selection is the main trade-off.** Also screen the unchanged [C1](https://www.lcsc.com/product-detail/C28323.html) for 0.90–1.10 µF. Confirm differential capacitance during both charge and discharge over the full bias, temperature and ageing range, including measurement uncertainty. A room-temperature reading without DC bias cannot establish these limits. The catalogues do not guarantee this window. Qualify lots before accepting them. If selection proves impractical, reconsider the filter or use a supervisor tied directly to the supply state. Retain the hold if either window is unverified.

## Why the two capacitor limits matter

The [calculation](run.py) bounds timing for an arbitrary common RUN waveform from 0 to 5.5 V with stable upstream power, no KILL or DUMP and a discharged start. It assumes the two effective capacitances can vary independently within their screened windows. The time constants for the main path and filter are (R3 parallel R4) × C1 and R34 × C34. Ignore R35 discharge for the maximum possible filter voltage. Allow 8.5 µA total source current including any backfeed, 4.5 µA loss at ON, 0.2 µA across R36 and 2 mV extra pin lag. Require initial FILTERED_RUN ≤0.10 V and ON ≥−0.20 V. Check these assumptions on the actual board, including open switch travel.

Let x and y be the ideal filter and main responses to RUN divided by 5.5 V, both starting at zero and normalized to unit DC gain. For the main path use the minimum divider gain when converting y back to volts. The 0.10 V and 0.20 V offsets cover both initial conditions and the respective steady leakage drops. Let p and q bound the maximum and minimum filter-to-main time constant ratio, with p > 1 > q. At the boundary y = f(x) the two inequalities below prevent the trajectory crossing downwards for input 0 and 1. The derivatives are affine in input for each fixed time constant pair, so the same bound applies between those endpoints.

```
p f(x)/x ≤ f'(x) ≤ q (1−f(x))/(1−x)
a = (p−1)/(p−q)
f(x) = q a (x/a)^p                         for x ≤ a
f(x) = 1 − p (1−a) ((1−x)/(1−a))^q       for x > a
```

The two branches have equal value and slope at a. Each saturates one inequality. For the other, rearrange to f(x) ≤ qx / [p − (p−q)x]. On the left the ratio of the power branch to that upper bound increases to one. On the right the ratio of the complementary branch to the complementary bound increases from one.

At U14's lowest falling threshold the main pin lower bound is **1.374 V** against 1.223 V required to turn on. Even at 10% below that threshold the bound is 1.158 V against the 1.116 V maximum falling threshold. The lower bound can fall at most 0.102 V/ms, leaving at least **407 µs** before it could reach cutoff. The [TPS25947 thresholds](https://www.ti.com/lit/ds/symlink/tps25947.pdf) and [TLV803E timing conditions](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) matter here. The latter lists 50 µs maximum under a specified step, loading and overdrive. Confirm actual slow-ramp cancellation, reset assertion and subsequent full delay. A weak input, dissimilar RUN voltages or loss of latch power invalidates this argument. With the wider capacitor assumptions the calculation provides no guaranteed separation.

## Remaining checks

- The 64 timer corners give 130–386.133 ms to arm and 259 mV minimum modelled margin through a 10 ms tap after settling. Check a sequence of taps before and after arming and near READY. Record RUN, ON, MAIN_EN, STAR5, REG5, INSERT5, FILTERED_RUN, DEADLINE, ARM_N, ARM_KEEP, UV_ARM, RESET_N and KILL. Reject missed shutdowns, unintended restarts or trips in normal operation.
- The [768 load cases](trip.csv) and [64 finer runs](fine.csv) used the revised components. All 128 normal charging and full-load cases avoided shutdown. All 64 cold 15 Ω faults latched by 341.92 ms from the simulation start. A short 15 Ω overload still latched in 32 of 64 normal-preload cases. Remote heating, startup inrush, stable relay pickup and bypass timing remain open. The C49 boost margin of 14 mV still needs measurement. No physical audio, thermal or power results are claimed.
- Run `python3 run.py` from this directory with ngspice. In the repository model directory, with repository root on PYTHONPATH and the C49 tools installed, run `python3 verify_c50.py --spice` for the complete sweep. Use `--archive` with a new filename to export a power review ZIP.
