# AFX-1000C · C31 stereo insert and build guide

**Hold fabrication and powered use.** C31 moves the relay receiver to the latch’s 3.3 V rail. Loss of the 5 V insert feed no longer pushes the receiver through an unspecified 4.35–4.50 V operating interval. Actual contact release, clicks, rail sequencing, protection, thermal performance and fit remain unverified. Allow **NZ$755.96** for the DIY estimate plus any paid assembly and inspection.

[Assembly map](assembly.html) · [Relay probes](relay.svg) · [Wiring](../c29/wiring.html) · [Orders](orders.csv) · [Quote sheet](quote.csv) · [Checks](checks.json) · [Release record](TEST.md)

## Matched build

| Board | Source | Assembly |
| --- | --- | --- |
| A · C31 stereo | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [BOM](audio/bom.csv) | 100 × 100 mm. Fit **TI SN74LVC1G17DBVR** at A.U35. Verify the DBV reel. Pin 1 is isolated, upper left at X 66.8625, Y 63.050 mm from the top left. |
| W · C29 power | [PCB](../c29/power/power.kicad_pcb) · [BOM](../c29/power/bom.csv) · [Service scope](service.md) | 94 × 58 mm. Request 91 shop placements and inspection of U1 and U4. Keep the latch-off suffix at W.U15. **Unplug W.J1 before service. SW1 leaves circuitry live.** |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory list](../c21/controller/assembly-bom.csv) · [Placement](../c21/controller/positions.csv) | 326 × 149 mm. Use 163 factory placements including the touch chip and swing lever sensor. |

Keep all three boards at two layers, 1.6 mm FR-4 and 1 oz copper. Retain the [C20 tray and jack keys](../c20/README.md), [21 connections](../c29/wires.csv), four removable lid plugs, Seed3 65 MB and [C15 timing](../c15/firmware/Timing.h). Use the [C29 supply calculations and limitations](../c29/README.md) for W. C31 supersedes its insert, assembly map, parts order, quote and acceptance instructions.

## Assembly changes

Use the C31 audio PCB and its own placement file together. The outline and non-plated holes match C19. The 134 placements include a new five-pin U35 and relocated C33. The board has 317 vias and 374 plated round holes. Audio traces, the feedback components, CT_LINE, the 5 V traces and the measured lengths of nearby parallel control runs are unchanged. Refilled ground copper and switching currents can still affect noise.

| Part | Fit on C31 | Inspection |
| --- | --- | --- |
| U35 | [TI SN74LVC1G17DBVR](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf), non-inverting Schmitt buffer | Pin 1 open, 2 input, 3 ground, 4 output, 5 supply. Confirm one of C175, C17F, C17J, C17K or C17R against the reel. Do not use the earlier 14-pin device. |
| C33 | 100 nF X7R 25 V, 0805 | Adjacent to pin 5. Check continuity to +3V3 and isolation from +5V before powering. |
| R29 | 10 kΩ, 0603 | Permission pull-down. Use the ARG03BTC1002 lot. |
| R30 | 4.7 kΩ, 0603 | Gate series resistor. Use the 0603WAF4701T5E lot shared with R26. |
| R31 | 47 kΩ, 0603 | Gate pull-down. Use the 0603WAF4702T5E lot. |

U24.9 drives U35.2 and the Seed input via A.J_BP2.3 and P.J6.3. The [firmware](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/firmware/BoardIO.h) reads D28 with a pull-down. D28 reports permission only. Check K1 continuity on both channels. U35 isolates the cable from the relay gate and retains hysteresis. U27, supplied by +5V, can independently clamp Q1 when the 3.3 V rail fails.

## Power loss and restart

**The 5 V fault path still depends on time.** U26 detects loss of +5V and clears U24 via PG_OK, U22 and U23. The [TPS3808](https://www.ti.com/lit/ds/symlink/tps3808.pdf) divider model gives 4.351–4.639 V across falling and rising corners. U35 now operates on 3.3 V from the same rail as U24. Either supply can fall first. Review the following conditions before fabrication.

| Condition | Calculated result and qualification required |
| --- | --- |
| Permission | At 3.0 V supply the TI SCES351Y threshold table gives 0.59 V low and 0.68 V high margin for a 0.20/2.70 V source and 0.10 V error. Measure thresholds at other supplies. With 15 µA assumed total positive leakage, 150 pF and no Seed pull, R29 discharges 3.60 V to 0.40 V in 4.01 µs. |
| Driven gate | At 3.0–3.6 V local supply, ±1.5% resistance and ±11 µA assumed gate-node leakage, settled buffer load is ≤88.77 µA. The 100 µA output limits give gate high ≥2.581 V and low ≤0.139 V before ground differences. Verify ≥2.50 V at Q1 itself. The [DMN3023L](https://www.diodes.com/assets/Datasheets/DMN3023L.pdf) has a 68 mΩ on-resistance limit at 2.5 V under its specified test conditions. Include temperature, source bounce and drain coupling. |
| Clamp or disconnected drivers | At 3.6 V the static clamp load is ≤0.789 mA. U27 specifies ≤0.40 V at 1 mA with VDD ≥1.8 V. Check ground differences and transient discharge current. With **both drivers floating**, 11 µA into R31 could produce **0.525 V**. The 0.40 V screen requires ≤8.38 µA total. Measure combined leakage and backfeed, including the buffer. The individual endpoint specifications do not qualify intermediate rails. |
| Restart | The G33 supervisor corners span 3.024–3.194 V including maximum hysteresis. A 3.20 V source leaves only **6.05 mV** at the upper corner. Check at each monitor with harness losses, regulator tolerance, ripple and transients included. |
| Fast supply loss | At constant 300 mA and 80 µF effective, +5V falls from 4.351 to 1.80 V in **680 µs**. A short can collapse it faster. The 20 µs SENSE delay at 5% overdrive is typical. No maximum assertion time or clean audio follows from this calculation. |

The [Omron G5V-2](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) has a 3 ms release specification under its test conditions. For a sensitivity check, allocate 3 ms to mechanical travel, 20 µs to sensing and 50 µs to logic and gate turn-off. Add idealised coil decay to zero with 45 Ω, 5.25 V held, a 12 V drain plateau and constant inductance. The mechanical allowance may overlap current decay in real operation. The inductances below are scenarios. Measure actual current, contact travel and bounce.

| Assumed inductance | Decay | Time left for bounce and other delay within 5 ms |
| ---: | ---: | ---: |
| 10 mH | 128 µs | 1,802 µs |
| 50 mH | 639 µs | 1,291 µs |
| 100 mH | 1,279 µs | 651 µs |
| 200 mH | 2,557 µs | **627 µs over budget** |

Use the [two-capture procedure](TEST.md#wet-to-dry-fault-recording) to test the 5 ms stable dry and 5 mV zero-input peak limits independently. Neither logic state nor an idealised coil calculation establishes those results.

## Copper and supply loading

The [recomputed copper model](copper.json) uses two resolutions for each calculation. The [system results](checks.json) retain C29's 300 mA total and nominal current split for the harness model. They give 21.47 mV insert margin at 200 mΩ hot F1 and a 5.53 mV shortfall at 290 mΩ. Keep the 200 mΩ inspection limit. Check actual protection, regulator stability and fault heating. In the [C29 stress cases](../c29/transient.csv) a 15 Ω load stayed powered in all eight runs and a 158 mA initial load tripped four of eight starts. Retain the 125 mA and 125 µF charging limits.

A separate insert-only stress test uses 5.25 V, 50 Ω and two 237 Ω windings at −10% resistance, a 0.00393/°C copper coefficient relative to 23 °C and warm board copper. At 23 °C the coils could draw 165.9 mA. At 0 °C they could draw **182.4 mA**, leaving **117.6 mA** for other insert loads. Use 115 mA for the cold electronics screen. The largest incremental coil feed drop across both grids is 6.81 mV. The U28 local change is 0.234 mV and same-channel input-to-output ground shift reaches 0.097 mV. These are DC estimates. Measure audio noise, clicks, gain and distortion on hardware.

## One complete DIY unit

The [purchase list](orders.csv) includes minimum lots, GST, NZ delivery allowances and filament with free printer access. It assumes owner labour and tools. Replacing the NZ$1.01 AHCT purchase with [one DBV at US$0.141](https://www.ti.com/product/SN74LVC1G17/part-details/SN74LVC1G17DBVR) in the TI parcel reduces the estimate by NZ$0.71 to **NZ$755.96**. Check cut tape, exchange rate and W.U5 and W.U15 availability. NZ$370.45 is provisional, including NZ$172.48 freight. A 10% increase in allowances gives NZ$793.01.

Professional assembly and hidden-joint inspection remain unpriced. With a shop-supplied power stencil use **NZ$749.55 plus service and extra freight**. Request the [specified work](service.md) before deciding. NZ$650 remains a flexible target.

## Reproduction

From the repository root use the C21 toolchain. The default checks stored meshes and transient results. Add `--mesh --spice` to recalculate. The two capture self-tests use synthetic data.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c31.py --review /tmp/c31-review
cmp c31/checks.json /tmp/c31-review/checks.json
python3 c31/sequence.py --test
python3 c31/dropout.py --test
python3 c31/quote.py /path/to/completed-quote.csv
```
