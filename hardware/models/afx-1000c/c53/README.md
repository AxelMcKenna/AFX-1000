# AFX-1000C · C53 Home review

**Hold fabrication, orders, flashing and powered use.** The digital checks cover one matched combination. No physical unit has passed qualification.

[Offline assembly map](assembly.html) · [Hand assembly](non-smt.csv) · [One-unit estimate](estimate.csv) · [Stack checks](kit.json) · [Load sweep](overlap.csv)

Download the HTML and open it locally. Choose a board and search by reference, value or order code. The eight shortcuts jump to the parts most likely to be confused between revisions. Coordinates in the map are measured from the upper left of the displayed face. Flipping to the back mirrors X. The CSVs use the board's placement origin, with positive Y upwards. A uses the upper left. P and W use the lower left. Compare pad numbers and nets before comparing coordinates.

## What changed for NZ$2.95

C53 adds a startup circuit to the 94 × 58 mm two-layer power board. U18 keeps the regulator off until the input has charged, then R45 provides positive feedback so a small dip need not restart it. U11 retains its independent shutdown path. The six new parts sit on the component side. All previous placement origins, connectors, mounting holes, audio circuitry, controls, cables, case and firmware stay in place.

[Power project](power/power.kicad_pro) · [Board](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [Enable study](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c52/startup/gate/README.md)

| Check | Result | What remains open |
| --- | --- | --- |
| Startup at the faster ramp with selected R43 and ±10 mV extra reference error | 4.061–4.286 V in the imposed-ramp fixture | The reference is already settled. Check startup with RUN closed and residual charge after a dip. |
| Threshold shift from copper in 192 DC load cases | At most 1.22 mV in the model | Measure ripple, reference coupling, leakage and ground bounce during startup and shutdown. |
| Simultaneous current limits with 350 mA display load | 2.193 A input, about 59 mA below the provisional trip point | The boost supply has only 14.2 mV above the modeled 4.45 V minimum. Verify cable and supply droop. |
| Cold controller load | The earlier model stalled in 384 of 11,520 cases per threshold | A delay cannot help if the controller alone stalls the input. Measure current versus voltage before selecting the final circuit. |

The [copper model](copper.json) uses two grid resolutions. It adds 100 µA at U18 and a 150 µA allowance at R16 with the return assigned to R44. The DC check refers the differential voltage at U10, R44, U18 and R16 to U4. It excludes R16's own voltage drop, which the separate ramp simulation models. Neither check demonstrates startup of a complete unit. A disturbed reference can affect both startup and overload protection.

## Inspect the new parts

1. **Select R43 before assembly.** Its installed range is 128.05–130.00 kΩ, including drift and measurement uncertainty. With a total ±0.65 kΩ allowance, accept readings of 128.70–129.35 kΩ. Keep the selected resistor separate from R10. An arbitrary 130 kΩ 1% part missed the simulated upper limit at the adverse corner. If no part qualifies, revisit sourcing.
2. Check U18 pin 1 at the lower right in the top view. It joins REG_EN with U11.4 and U4.6. Pin 3 goes to START_SENSE, a 6.51 mm top-layer network without vias. Pin 4 connects to REF25. Check C39 from pin 5 to ground. Verify the TLV9021 open-drain order code.
3. Verify R44 is 499 kΩ to ground. The two 309 kΩ parts have different functions. R45 joins REG_EN to START_SENSE and R46 joins REG_EN to ground. Verify R30 still separates VANA and REG_EN. Inspect for residue and bridges before considering any electrical test.

## One matched assembly

| Assembly | Identify it by | Verify |
| --- | --- | --- |
| W · Power | C53 POWER S2 silk, U18 next to C39 | W.R42 is 6.19 kΩ, W.R41 is 12.6 kΩ and W.R38 is 100 kΩ. All three are 0.1%. U14 is TPS3808G18DBVR. |
| W · Timer | LTC6994CS6-1#TRMPBF | Check the distributor label. LTFCV alone cannot identify the grade. Timing is specified at 0–70 °C at U5. The -2 delays both edges and is unsuitable. |
| A · Audio | C47B silk. Label the assembly C49 | A.C500 uses 47 µF 35 V, positive pad 1. A.C51 and A.C54 keep 100 µF 35 V. K1 requires the H1 winding. |
| P · Controller | C48B on both faces | C26 is on the back, positive to the J4.3 net. Keep it off the cable. Fit the XH4 header on P only. |
| Software | Full engine with `PROFILE=c49` | Verify the image against the C49 hash in the stack checks. C44 is only a comparison build. Keep the calibration sectors reserved. |

**Use the matched ZIP together.** It includes all three KiCad 9 projects and schematic PDFs in `audio/`, `power/` and `controller/`. The historic C47B insert source still has 100 µF at C500. The original C52 export inherited an industrial U5 label. Both differences are resolved in the matched ZIP. No board routing changed for either correction.

## Unpowered review sequence

1. Verify the extracted files against `SHA256SUMS`. Compare the three labels above before sorting parts. There are 163 factory positions on P, 125 DIY surface-mount positions on A, 106 on W, 47 hand operations across all boards and eight copper electrodes. Keep the electrodes clear of parts and paste. The DIY price assumes the owner can assemble and inspect fine-pitch packages.
2. Start the fit review with `fit/print.csv`. Its trial and additional columns give distinct quantities. Reuse the indicated trial parts. The 37 meshes include gauges and substitutes for occupied space. Check the switch, key, rotary and lever fits on samples before committing to full panels. Check the actual component heights, springs, knob clearance and screw lengths against `fit/mounts.csv`.
3. Compare `wiring.html` and `harness.html` with the connector drawings. The schedule assumes four 170 mm, 22 AWG XHP-4 leads for direct connection to W.J4 in pin order. Keep them uncut pending the fit trial. Check the tray anchor. Test both returns separately. Keep W.J24 pin 2 empty. Pins 1 and 3 go to A.J24 pins 1 and 2 respectively. The 21 conductors cover the six inter-board harnesses. The four rear RCA connections are separate in the hand assembly sheet.
4. Use soft cord for `fit/bundle.svg`. Its staggered lengths differ from the schedule. The [129k lid trial](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c53/cord/README.md) tests a separate route. Confirm the chosen route with sample wires and the lid closed. The sampled bundle positions leave as little as 0.239 mm in the geometry model. This needs a physical trial. Check the lever returns without rubbing. The mesh predicts nearly 438 counts of travel. The firmware returns to zero at 16 counts and engages at 20. The legacy 6.57-count threshold in the comparison is obsolete.
5. Review the C52 insert measurement template in the ZIP and [protection study](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c52/README.md) before any prototype decision. The earlier C52 model leaves just 1.80 mA of recharge margin. [Early U4 startup](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c52/startup/README.md), supply interruptions, simultaneous loads, thermal behaviour and residual fault dissipation remain open. A 51 Ω fault still dissipated about 424 mW at 150 ms in the C52 simulation. Repeat that study with the new power circuit and measured loads.

## Cost for one delivered DIY unit

**NZ$800.74** includes 15% GST, NZ$179.48 of freight allowances and paid filament with free printer access. Allow another NZ$29.90 if the element14 order loses free delivery. Prices, inventory and freight still need confirmation. Tools, labour, rework and qualification are excluded.

The change from C52 is **NZ$2.95**. The second TLV9021 increases that line from NZ$2.96 to NZ$5.91. The five passives fit the existing order quantities if one resistor meets the selection below. W needs new artwork and paste apertures. The estimate assumes the same lot and stencil prices for a fresh build. It excludes replacing boards already purchased.

The NZ$236.23 jump was from C10 to the industrial C48B estimate. Power and shipping contributed NZ$218.92 of it. C10 set aside just NZ$24 for the power input, filtering, protection and switching. The later itemised list covered monitoring and supplier minimums as well. The C48B industrial timer alone came to NZ$66.27. C53 uses a NZ$12.56 commercial timer with a 0–70 °C rating. Its price also assumes free element14 shipping. The controller, lever and case account for none of the increase.

| NZ$ including GST | C10 | C48B | C53 Home | C53 less C10 |
| --- | ---: | ---: | ---: | ---: |
| Power | 53.64 | 180.63 | 131.90 | +78.26 |
| Delivery allowances | 117.45 | 209.38 | 179.48 | +62.03 |
| Audio, bypass and shared purchases | 73.18 | 103.30 | 108.82 | +35.64 |
| PCB lots and stencil | 87.56 | 74.75 | 74.75 | −12.81 |
| Processor, controls, case, panel assembly and supplies | 305.79 | 305.79 | 305.79 | 0.00 |
| **One complete DIY unit** | **637.62** | **873.85** | **800.74** | **+163.12** |

The C53 freight estimate retains the original NZ$117.45 general allowance and adds NZ$32.03 for TI and NZ$30 for Mouser. Replace those allowances with actual freight once per parcel. The [industrial cost review](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c48/README.md) details the original comparison.

## What has been checked

The kit verifier reads the staged KiCad projects, checks netlists, connectivity, BOMs, marked pads, placement origins and rotations, and compares harness endpoints with their PCB nets. It checks the 26 PCB mounts and eight case screws against the printed geometry. Those checks cannot establish print accuracy, spring forces, audio quality, acceptable temperatures or real startup behaviour.

The `source/` tree contains the application source and build inputs. The SDK and compiler are external. The comparison uses Arm GNU 14.2.1 and the libDaisy revision specified in `source/hardware/firmware/dependencies.json`. Both images must match their saved section maps and hashes. The build still emits warnings about indentation, bare-metal system call stubs and a writable executable ELF segment. Review the actual startup, memory protection and error paths on the target. No flash image or manufacturing plots are supplied.

From the repository model directory with the repository root on PYTHONPATH, run `python3 verify_c53.py` for electrical and placement checks. For the full build add `--meshes PATH_TO_C49_REVIEW_ZIP --sdk PATH_TO_BUILT_LIBDAISY --archive NEW_OUTPUT_ZIP` with the Arm toolchain on PATH. Only the 37 verified STL files come from that earlier ZIP. Add `--mesh --spice` to re-extract the power copper and rerun the behavioral enable fixtures. The bench work still includes dry bypass and dropout recovery, left and right audio level, clipping, noise, distortion, latency and clicks with LEDs and all controls active.
