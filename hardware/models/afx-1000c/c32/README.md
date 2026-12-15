# AFX-1000C · C32 stereo insert and build guide

**Hold fabrication and powered use.** C32 adds local filtering at both relay drivers and reduces the predicted gate voltage when control is lost. The board has passed routing checks. The 3.3 V supply, switching, audio, thermal protection, fit and assembly still need physical verification. The one-unit DIY estimate is **NZ$757.85** including GST and delivery allowances. Paid assembly and inspection are extra.

[Assembly map](assembly.html) · [Relay probes](relay.svg) · [Gate probes](gates.svg) · [Wiring](../c29/wiring.html) · [Orders](orders.csv) · [Quote sheet](quote.csv) · [Checks](checks.json) · [Release record](TEST.md)

## Matched build

| Board | Source | Assembly |
| --- | --- | --- |
| A · C32 stereo | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [BOM](audio/bom.csv) | 100 × 100 mm. Fit **TI SN74LVC1G17DBVR** at A.U35. Verify the DBV reel. Pin 1 is isolated, upper left at X 66.8625, Y 63.050 mm from the top left. |
| W · C29 power | [PCB](../c29/power/power.kicad_pcb) · [BOM](../c29/power/bom.csv) · [Service scope](service.md) | 94 × 58 mm. Request 91 shop placements and inspection of U1 and U4. Keep the latch-off suffix at W.U15. **Unplug W.J1 before service. SW1 leaves circuitry live.** |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory list](../c21/controller/assembly-bom.csv) · [Placement](../c21/controller/positions.csv) | 326 × 149 mm. Use 163 factory placements including the touch chip and swing lever sensor. |

Keep all three boards at two layers, 1.6 mm FR-4 and 1 oz copper. Retain the [C20 tray and jack keys](../c20/README.md), [21 connections](../c29/wires.csv), four removable lid plugs, Seed3 65 MB and [C15 timing](../c15/firmware/Timing.h). Use the [C29 supply calculations and limitations](../c29/README.md) for W. C32 supersedes its insert, assembly map, parts order, quote and acceptance instructions.

## Assembly changes

Use the C32 audio PCB and its own placement file together. The outline and non-plated holes match C31. There are 136 placements, 319 vias and 376 plated round holes. Only the two gate signals and ground changed routing. Audio traces, the feedback components, CT_LINE, the 5 V traces and the measured lengths of nearby parallel control runs are unchanged. Refilled ground copper and switching currents can still affect noise.

| Part | Fit on C32 | Inspection |
| --- | --- | --- |
| U35 | [TI SN74LVC1G17DBVR](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf), non-inverting Schmitt buffer | Pin 1 open, 2 input, 3 ground, 4 output, 5 supply. Confirm one of C175, C17F, C17J, C17K or C17R against the reel. Do not use the earlier 14-pin device. |
| C33 | 100 nF X7R 25 V, 0805 | Adjacent to pin 5. Check continuity to +3V3 and isolation from +5V before powering. |
| R29 | 10 kΩ, 0603 | Permission pull-down. Use the ARG03BTC1002 lot. |
| Q1 and Q2 | [AOS AO3400A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf), SOT-23 | Gate 1, source 2, drain 3. Verify the reel, orientation and [X0 marking](https://www.aosmd.com/sites/default/files/res/markings/AO3400A.pdf). X0 also marks AO3400AL. |
| R30 | 3.9 kΩ, 0603 | From U35 to Q1. Use 0603WAF3901T5E. |
| R55 | 1.5 kΩ, 0603 | From D14 to Q2. Share ARG03BTC1501 with R70. |
| R31 and R56 | 34 kΩ, 0603 | Gate pull-downs. Share ARG03BTC3402 with R59. |
| C34 and C35 | 10 nF X7R 50 V, 0805 | CL21B103KBANNNC. Fit by Q1 and Q2. Keep C21 at its original precision grade. |

U24.9 drives U35.2 and the Seed input via A.J_BP2.3 and P.J6.3. The [firmware](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/firmware/BoardIO.h) reads D28 with a pull-down. D28 reports permission only. Check K1 continuity on both channels. U35 isolates the cable from the relay gate and retains hysteresis. U27, supplied by +5V, can independently clamp Q1 when the 3.3 V rail fails.

## Power loss and restart

**The 5 V fault path still depends on time.** U26 detects loss of +5V and clears U24 via PG_OK, U22 and U23. The [TPS3808](https://www.ti.com/lit/ds/symlink/tps3808.pdf) divider model gives 4.351–4.639 V across falling and rising corners. U35 now operates on 3.3 V from the same rail as U24. Either supply can fall first. Review the following conditions before fabrication.

| Condition | Calculated result and qualification required |
| --- | --- |
| Permission | At 3.0 V supply the TI SCES351Y threshold table gives 0.59 V low and 0.68 V high margin for a 0.20/2.70 V source and 0.10 V error. Measure thresholds at other supplies. With 15 µA assumed total positive leakage, 150 pF and no Seed pull, R29 discharges 3.60 V to 0.40 V in 4.01 µs. |
| Driven gate | At 3.0–3.6 V local supply, ±1.5% R30, ±0.2% R31 and ±1 µA combined assumed active leakage, the series path draws ≤96.21 µA settled. The buffer’s 100 µA limits give Q1 ≥2.593 V high and ≤0.094 V low before ground and wiring error. Both transistors have a 48 mΩ limit at the 2.50 V gate test point. Verify source bounce and temperature. |
| Independent shutdown | The calculated steady load on U27 is ≤0.939 mA when the buffer drives high. U27 specifies ≤0.40 V at 1 mA above 1.8 V supply. Verify dynamic sinking with the capacitor attached. |
| Floating drivers | At 11 µA total source leakage the calculated gate voltage is **0.375 V**, down from 0.525 V in C31. R31 or R56 alone allows 11.74 µA at 0.40 V. At 12 µA the screen fails. The AO3400A gate leakage limit is 100 nA at ±12 V and zero drain voltage. The buffer’s 10 µA off-state test and U27’s 300 nA released limit cover specific conditions. Check total leakage, cable, contamination and any active backfeed at all partial supplies. |
| Restart | G33 rising can reach 3.194 V. At 3.20 V locally only 6.05 mV remains. Measure the [entire feed](README.md#logic-supply-distribution), including J6 and the socket. |
| Fast supply loss | At constant 300 mA and 80 µF effective, +5V falls from 4.351 to 1.80 V in **680 µs**. A short can collapse it faster. The 20 µs SENSE delay at 5% overdrive is typical. No maximum assertion time or clean audio follows from this calculation. |

The [Omron G5V-2](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) has a 3 ms release specification under its test conditions. For a sensitivity check, allocate 3 ms to mechanical travel, 20 µs to sensing and 250 µs to logic and gate turn-off. Add idealised coil decay to zero with 45 Ω, 5.25 V held, a 12 V drain plateau and constant inductance. The mechanical allowance may overlap current decay in real operation. The inductances below are scenarios. Measure actual current, contact travel and bounce.

| Assumed inductance | Decay | Time left for bounce and other delay within 5 ms |
| ---: | ---: | ---: |
| 10 mH | 128 µs | 1,602 µs |
| 50 mH | 639 µs | 1,091 µs |
| 100 mH | 1,279 µs | 451 µs |
| 200 mH | 2,557 µs | **827 µs over budget** |

Use the [two-capture procedure](TEST.md#wet-to-dry-fault-recording) to test the 5 ms stable dry and 5 mV zero-input peak limits independently. Neither logic state nor an idealised coil calculation establishes those results.

### Gate charge and delay

The added capacitors reduce fast voltage steps but store charge. The [calculation](checks.json) assumes 8–12 nF effective per capacitor plus up to 2 nF equivalent device capacitance for timing. With 100 Ω extra driver resistance, the calculated times from 3.60 V down to 0.40 V are 124 µs for Q1 and 60 µs for Q2. The separate U27 path takes 89 µs assuming a 1 mA sink from assertion. **The 250 µs allocation only covers active turn-off.** With both drivers floating and 11 µA leakage the model takes **2.31 ms** to reach 0.40 V. Check that a powered coil always has an active shutdown path, and test both sources disappearing together.

For Q2 the model assumes the Seed D14 output is ≥2.70 V high and ≤0.20 V low. The initial charging current is ≤2.41 mA and the calculated rise to 2.50 V takes 76 µs. The existing 20 ms dry wait and 30 ms settling delay are unchanged. Check both gain relays settle while K1 is dry. A processor reset can release the gain relays in a different order.

A fast 1.8 nC injection into 8 nF adds 225 mV. The datasheet gives that typical charge at its switching test point. Actual coupling can differ. Predicted peaks are 0.318 V on driven-low Q1, 0.418 V on driven-low Q2 and 0.600 V in the floating case. Twice that charge into the floating gate gives **0.825 V**, above the part’s 0.65 V minimum threshold at its test conditions. Inspect gate and coil current together. A transient above 0.40 V needs review even when settled readings pass. Verify no spurious switching, relay chatter or audio interruption.

## Logic supply distribution

The [3.3 V model](rail.json) follows P.A1.38 through the panel, J6.5 and the insert at two grid resolutions. It uses the largest transfer resistance to each monitored pin among the modelled loads. It allows 20 mΩ for the Seed socket and 43.2 mΩ for the 200 mm 24 AWG J6 conductor including terminations. Returns, ripple, modelling error and instrumentation share a further 30 mV allowance. These assumptions need verification.

| Panel and insert loads | Largest calculated feed loss | Lowest local voltage at 3.260 V source including allowance | Margin to highest G33 restart |
| --- | ---: | ---: | ---: |
| 50 mA + 10 mA | 14.00 mV | 3.216 V | 22.05 mV |
| 100 mA + 20 mA stress | 27.99 mV | 3.202 V | 8.06 mV |

Require ≥3.260 V at the module and verify each G33 locally. A 3.20 V source could fall below the restart threshold after the feed alone. The Seed’s nominal voltage does not guarantee the measured minimum. Use the [restart screen](TEST.md#logic-supply-capture) for the normal-load case. Stop and review the regulator and distribution if the actual load or losses exceed the budget.

## Copper and supply loading

The [recomputed copper model](copper.json) uses two resolutions for each calculation. The [system results](checks.json) retain C29's 300 mA total and nominal current split for the harness model. They give 21.47 mV insert margin at 200 mΩ hot F1 and a 5.53 mV shortfall at 290 mΩ. Keep the 200 mΩ inspection limit. Check actual protection, regulator stability and fault heating. In the [C29 stress cases](../c29/transient.csv) a 15 Ω load stayed powered in all eight runs and a 158 mA initial load tripped four of eight starts. Retain the 125 mA and 125 µF charging limits.

A separate insert-only stress test uses 5.25 V, 50 Ω and two 237 Ω windings at −10% resistance, a 0.00393/°C copper coefficient relative to 23 °C and warm board copper. At 23 °C the coils could draw 165.9 mA. At 0 °C they could draw **182.4 mA**, leaving **117.6 mA** for other insert loads. Use 115 mA for the cold electronics screen. The largest incremental coil feed drop across both grids is 6.81 mV. The U28 local change is 0.234 mV and same-channel input-to-output ground shift reaches 0.097 mV. These are DC estimates. Measure audio noise, clicks, gain and distortion on hardware.

## One complete DIY unit

The [purchase list](orders.csv) includes minimum lots, GST, NZ delivery allowances and filament with free printer access. It assumes owner labour and tools. The [five MOSFETs](https://www.lcsc.com/product-detail/C20917.html), [100 series resistors](https://www.lcsc.com/product-detail/C23018.html) and [50 capacitors](https://www.lcsc.com/product-detail/C1710.html) at the listed minimum tiers add NZ$1.89. The other resistors use existing lots. Retain the full NZ$6.71 legacy semiconductor allowance for the remaining diodes until individually priced. Check stock, exchange rate and W.U5 and W.U15 availability. NZ$370.45 is provisional, including NZ$172.48 freight. A 10% increase in allowances gives NZ$794.90.

Professional assembly and hidden-joint inspection remain unpriced. With a shop-supplied power stencil use **NZ$751.44 plus service and extra freight**. Request the [specified work](service.md) before deciding. NZ$650 remains a flexible target.

## Reproduction

From the repository root use the C21 toolchain. The default checks stored meshes and transient results. Add `--mesh --spice` to recalculate. The capture self-tests use synthetic data.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c32.py --review /tmp/c32-review
cmp c32/checks.json /tmp/c32-review/checks.json
python3 c32/sequence.py --test
python3 c32/dropout.py --test
python3 c32/restart.py --test
python3 c32/quote.py /path/to/completed-quote.csv
```
