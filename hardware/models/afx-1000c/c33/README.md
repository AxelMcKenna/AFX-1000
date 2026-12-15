# AFX-1000C · C33 build guide

**Hold fabrication and powered use.** The power board now uses a stocked divider pair and a specified industrial timer. The [C33 firmware](firmware/README.md) rejects stale relay permission and blocks a retry when feedback bounces. The audio PCB, control surface and case are unchanged. The physical protection tests, supplier review, assembly trial, audio measurements and independent sign-off are outstanding.

[Release checklist](TEST.md) · [Offline locator](assembly.html) · [21-wire checklist](wiring.html) · [Harness test](harness.html) · [All references](manifest.csv) · [Order lots](orders.csv) · [Quote request](service.md)

## Matched build

| Board | Source | Assembly |
| --- | --- | --- |
| A · C32 stereo | [PCB](../c32/audio/insert.kicad_pcb) · [Schematic](../c32/audio/insert.kicad_sch) · [BOM](../c32/audio/bom.csv) | 100 × 100 mm. Fit **TI SN74LVC1G17DBVR** at A.U35. Verify the DBV reel. Pin 1 is isolated, upper left at X 66.8625, Y 63.050 mm from the top left. |
| W · C33 power | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [BOM](power/bom.csv) · [Service scope](service.md) | 94 × 58 mm. Request 91 shop placements and inspection of U1 and U4. Keep the latch-off suffix at W.U15. **Unplug W.J1 before service. SW1 leaves circuitry live.** |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory list](../c21/controller/assembly-bom.csv) · [Placement](../c21/controller/positions.csv) | 326 × 149 mm. Use 163 factory placements including the touch chip and swing lever sensor. |

Keep all three boards at two layers, 1.6 mm FR-4 and 1 oz copper. Retain the [C20 tray and jack keys](../c20/README.md), [21 connections](wires.csv), four removable lid plugs, Seed3 65 MB and the [C15 cold hold](../c15/firmware/Timing.h). Select **PROFILE=c33** for the controller. Verify the [application checksum](firmware/build-check.json) and inspect both relay channels independently.

### Assembly and sourcing

1. Open the locator locally, select the board and search by reference. The [manifest](manifest.csv) joins all 427 board references to the [order](orders.csv). A, W and P distinguish repeated names. The eight P electrodes are copper. Count shared A/W lots once and keep the two-panel factory buy separate.
2. Have the shop review [91 front placements](service.csv), USB shell tabs and hidden-joint inspection on W. Obtain a second price for the skilled insert work. Leave W.A1, C7, C8, J3, J4, J24 and SW1 for final assembly. Use direct 22 AWG tails at W.J4 despite the connector footprint. Verify the nine A tail interfaces against the wiring and jack drawings. C2337 covers five 40-position strips including stock for the Seed and tails.
3. Check [loose harnesses](TEST.md#loose-harness-acceptance) against the [wiring table](wires.csv) before soldering. Check orientation from the specified side. The [supply](probes.svg), [protection](protection.svg), [relay](../c32/relay.svg) and [gate](../c32/gates.svg) maps identify measurement points. **SW1 leaves parts of W live. Unplug W.J1 to isolate.**
4. The [distributor snapshot](sourcing.csv) covers 106 loose lots and 240 references. Checks match all 163 factory references to the panel assembly BOM and compare 168 resistor and capacitor placements with package or radial dimensions, values and specified electrical requirements. Confirm component drawings and biased capacitance independently. A.C22–27 require 0603 X7R. A.C502 is a Panasonic KS candidate subject to leakage testing. Order estimates include ten 47 µF parts for selection. Two must meet the 0.30 µA output limit. Yield remains unknown.

## One DIY unit delivered to New Zealand

**NZ$805.61** includes 15% GST, minimum buys, five of each PCB, two factory-populated panels, filament and NZ$149.48 delivery allowances. Printing access is free. The NZ$650 target is flexible. The [calculation](cost-check.json) uses NZ$1.856944 per US dollar. NZ$324.43 is provisional, including freight. A 10% rise in allowances gives NZ$838.05. Owner tools and labour are assumed. Paid W and A assembly and X-ray are extra. If service includes the W stencil, start at NZ$799.20 plus service and any additional delivery.

| Change from C32 | NZ$ incl GST |
| --- | ---: |
| C32 planning total | 757.85 |
| Audio and shared lots including screening spares | +11.70 |
| Power parts including the available timer | +59.06 |
| Remove separate timer parcel | −23.00 |
| **C33 estimate** | **805.61** |

W.U5 alone costs NZ$66.27 in the model. Seek a traceable quote for the same [ADI rising-edge timer](https://www.analog.com/media/en/technical-documentation/data-sheets/699412fb.pdf). The listing showed eight pieces, W.R7 six pieces and the 36.5 kΩ lot exactly one minimum buy. No stock is reserved. Confirm A.D24 STPS2L40AF, W.R6 CRCW25128R20FKEGHP, W.R14 93.1 kΩ precision, the remaining reservoir capacitors, leads, factory stock and all freight before relying on the figure. Complete a copy of the [quote sheet](quote.csv) with evidence. Keep W.U15 TPS2553DBVR-1 separate from W.U2 TPS2553DBVR.

## Protection window

Only W.R22, W.R23 and W.U5 values and the revision legend changed on W. All eight copper, mask, paste, edge and drill files match C29 after removing timestamps. The existing copper extraction remains applicable. The [system checks](checks.json) use the C32 audio copper, new divider ratio and conservative 300 µA sense allocation. At 5.50 V the divider draws at most 231 µA within the resistance budget.

W.R22 is 12.6 kΩ and W.R23 is 11.3 kΩ, both 0.1% initial and 0.2% total. The predicted trip range is 5.247–5.329 V against 5.170 V maximum steady regulation. At 12 pF the nominal sense time constant rises from 56.7 to 71.5 ns. Include that delay in the 1 µs limit. The independent energy estimate reaches **5.466 V**, only 34 mV below 5.50 V. It fails at 2 µs or with only 30 µF effective. Confirm actual switch cessation, temperature and local capacitance on a separately protected fixture.

[All 288 behavioural trials](transient.csv) include 56 expected healthy cases and 184 expected shutdowns. All 240 met expectations. The other 48 probe limitations. **None of eight running 15 Ω cases tripped.** At 5 V that load can dissipate about 1.7 W. The [R38 calculation](protection.md#why-changing-r38-cannot-cover-a-running-15-ω-fault) rules out a resistor-only fix while retaining startup and full load. Review up to 2.358 W of local heating, supply margins and load limits before release. See [power calculations and assumptions](protection.md) for the circuit and negative controls.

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

The added capacitors reduce fast voltage steps but store charge. The [calculation](../c32/checks.json) assumes 8–12 nF effective per capacitor plus up to 2 nF equivalent device capacitance for timing. With 100 Ω extra driver resistance, the calculated times from 3.60 V down to 0.40 V are 124 µs for Q1 and 60 µs for Q2. The separate U27 path takes 89 µs assuming a 1 mA sink from assertion. **The 250 µs allocation only covers active turn-off.** With both drivers floating and 11 µA leakage the model takes **2.31 ms** to reach 0.40 V. Check that a powered coil always has an active shutdown path, and test both sources disappearing together.

For Q2 the model assumes the Seed D14 output is ≥2.70 V high and ≤0.20 V low. The initial charging current is ≤2.41 mA and the calculated rise to 2.50 V takes 76 µs. The existing 20 ms dry wait and 30 ms settling delay are unchanged. Check both gain relays settle while K1 is dry. A processor reset can release the gain relays in a different order.

A fast 1.8 nC injection into 8 nF adds 225 mV. The datasheet gives that typical charge at its switching test point. Actual coupling can differ. Predicted peaks are 0.318 V on driven-low Q1, 0.418 V on driven-low Q2 and 0.600 V in the floating case. Twice that charge into the floating gate gives **0.825 V**, above the part’s 0.65 V minimum threshold at its test conditions. Inspect gate and coil current together. A transient above 0.40 V needs review even when settled readings pass. Verify no spurious switching, relay chatter or audio interruption.

## Logic supply distribution

The [3.3 V model](../c32/rail.json) follows P.A1.38 through the panel, J6.5 and the insert at two grid resolutions. It uses the largest transfer resistance to each monitored pin among the modelled loads. It allows 20 mΩ for the Seed socket and 43.2 mΩ for the 200 mm 24 AWG J6 conductor including terminations. Returns, ripple, modelling error and instrumentation share a further 30 mV allowance. These assumptions need verification.

| Panel and insert loads | Largest calculated feed loss | Lowest local voltage at 3.260 V source including allowance | Margin to highest G33 restart |
| --- | ---: | ---: | ---: |
| 50 mA + 10 mA | 14.00 mV | 3.216 V | 22.05 mV |
| 100 mA + 20 mA stress | 27.99 mV | 3.202 V | 8.06 mV |

Require ≥3.260 V at the module and verify each G33 locally. A 3.20 V source could fall below the restart threshold after the feed alone. The Seed’s nominal voltage does not guarantee the measured minimum. Use the [restart screen](TEST.md#logic-supply-capture) for the normal-load case. Stop and review the regulator and distribution if the actual load or losses exceed the budget.

## Copper and supply loading

The [recomputed copper model](../c32/copper.json) uses two resolutions for each calculation. The [system results](checks.json) retain C29's 300 mA total and nominal current split for the harness model. They give 21.47 mV insert margin at 200 mΩ hot F1 and a 5.53 mV shortfall at 290 mΩ. Keep the 200 mΩ inspection limit. Check actual protection, regulator stability and fault heating. In the [C33 stress cases](transient.csv) a 15 Ω load stayed powered in all eight runs and a 158 mA initial load tripped four of eight starts. Retain the 125 mA and 125 µF charging limits.

A separate insert-only stress test uses 5.25 V, 50 Ω and two 237 Ω windings at −10% resistance, a 0.00393/°C copper coefficient relative to 23 °C and warm board copper. At 23 °C the coils could draw 165.9 mA. At 0 °C they could draw **182.4 mA**, leaving **117.6 mA** for other insert loads. Use 115 mA for the cold electronics screen. The largest incremental coil feed drop across both grids is 6.81 mV. The U28 local change is 0.234 mV and same-channel input-to-output ground shift reaches 0.097 mV. These are DC estimates. Measure audio noise, clicks, gain and distortion on hardware.

## Reproduce the review

Run from the model directory with the repository on PYTHONPATH, KiCad 9 and its system Python bindings. Keep assertions enabled. The default run tests the C33 relay guard and verifies stored simulations and copper models. The [ARM image check](firmware/README.md#reproduction) runs separately. Add `--spice` and `--mesh` to regenerate numerical checks with the corresponding dependencies.

```sh
python3 c33/harness.py --test
python3 c33/branch.py
python3 c33_sourcing_test.py
python3 verify_c33.py --review /tmp/c33-review
cmp c33/checks.json /tmp/c33-review/checks.json
python3 c33/quote.py /path/to/completed-quote.csv
```

The generated plots support review only. The [release checklist](TEST.md) governs physical acceptance.
