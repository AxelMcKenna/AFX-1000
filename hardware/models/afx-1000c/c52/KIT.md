# AFX-1000C · C52 Home review

**Hold fabrication, orders, flashing and powered use.** The digital checks cover one matched combination. No physical unit has passed qualification.

[Offline assembly map](assembly.html) · [Hand assembly](non-smt.csv) · [One-unit estimate](estimate.csv) · [Stack checks](kit.json) · [Power checks](checks.json)

Download the HTML and open it locally. Choose a board and search by reference, value or order code. The six shortcuts jump to the parts most likely to be confused between revisions. Coordinates in the map are measured from the upper left of the displayed face. Flipping to the back mirrors X. The CSVs use the board's placement origin, with positive Y upwards. A uses the upper left. P and W use the lower left. Compare pad numbers and nets before comparing coordinates.

## One matched assembly

| Assembly | Identify it by | Verify |
| --- | --- | --- |
| W · Power | C51 POWER S2 silk. Label the assembly C52 Home | W.R42 is 6.19 kΩ, W.R41 is 12.6 kΩ and W.R38 is 100 kΩ. All three are 0.1%. U14 is TPS3808G18DBVR. |
| W · Timer | LTC6994CS6-1#TRMPBF | Check the distributor label. LTFCV alone cannot identify the grade. Timing is specified at 0–70 °C at U5. The -2 delays both edges and is unsuitable. |
| A · Audio | C47B silk. Label the assembly C49 | A.C500 uses 47 µF 35 V, positive pad 1. A.C51 and A.C54 keep 100 µF 35 V. K1 requires the H1 winding. |
| P · Controller | C48B on both faces | C26 is on the back, positive to the J4.3 net. Keep it off the cable. Fit the XH4 header on P only. |
| Software | Full engine with `PROFILE=c49` | Verify the image against the C49 hash in the stack checks. C44 is only a comparison build. Keep the calibration sectors reserved. |

**Use the matched ZIP together.** It includes all three KiCad 9 projects and schematic PDFs in `audio/`, `power/` and `controller/`. The historic C47B insert source still has 100 µF at C500. The original C52 export inherited an industrial U5 label. Both differences are resolved in the matched ZIP. No board routing changed for either correction.

## Unpowered review sequence

1. Verify the extracted files against `SHA256SUMS`. Compare the three labels above before sorting parts. There are 163 factory positions on P, 125 DIY surface-mount positions on A, 100 on W, 47 hand operations across all boards and eight copper electrodes. Keep the electrodes clear of parts and paste. The DIY price assumes the owner can assemble and inspect fine-pitch packages.
2. Start the fit review with `fit/print.csv`. Its trial and additional columns give distinct quantities. Reuse the indicated trial parts. The 37 meshes include gauges and substitutes for occupied space. Check the switch, key, rotary and lever fits on samples before committing to full panels. Check the actual component heights, springs, knob clearance and screw lengths against `fit/mounts.csv`.
3. Compare `wiring.html` and `harness.html` with the connector drawings. The four 170 mm, 22 AWG XHP-4 leads go directly into W.J4 in pin order. Anchor them to the tray. Test both returns separately. Keep W.J24 pin 2 empty. Pins 1 and 3 go to A.J24 pins 1 and 2 respectively. The 21 conductors cover the six inter-board harnesses. The four rear RCA connections are separate in the hand assembly sheet.
4. Check the cable route against `fit/bundle.svg` and repeat with actual wires and the lid closed. The sampled bundle positions leave as little as 0.239 mm in the geometry model. This needs a physical trial. Check the lever returns without rubbing. The mesh predicts nearly 438 counts of travel. The firmware returns to zero at 16 counts and engages at 20. The legacy 6.57-count threshold in the comparison is obsolete.
5. Review the [power measurements](screen.csv) and [protection study](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c52/README.md) before any prototype decision. The model leaves just 1.80 mA of recharge margin. [Early U4 startup](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c52/startup/README.md), supply interruptions, simultaneous loads, thermal behaviour and residual fault dissipation remain open. A 51 Ω fault still dissipated about 424 mW at 150 ms in the simulation.

## Cost for one delivered DIY unit

**NZ$797.79** includes 15% GST, NZ$179.48 of freight allowances and paid filament with free printer access. Allow another NZ$29.90 if the element14 order loses free delivery. Prices, inventory and freight still need confirmation. Tools, labour, rework and qualification are excluded.

The earlier industrial option reached NZ$873.85, up NZ$236.23 from C10. The current home estimate is NZ$76.06 below that peak. The biggest remaining increases are power parts and freight.

| Change since C10 | NZ$ including GST |
| --- | ---: |
| C10 estimate | 637.62 |
| Power | +75.31 |
| Delivery | +62.03 |
| Audio and shared parts | +35.64 |
| PCB lots and stencil | −12.81 |
| **C52 Home estimate** | **797.79** |

## What has been checked

The kit verifier reads the staged KiCad projects, checks netlists, connectivity, BOMs, marked pads, placement origins and rotations, and compares harness endpoints with their PCB nets. It checks the 26 PCB mounts and eight case screws against the printed geometry. Those checks cannot establish print accuracy, spring forces, audio quality, acceptable temperatures or real startup behaviour.

The `source/` tree contains the application source and build inputs. The SDK and compiler are external. The comparison uses Arm GNU 14.2.1 and the libDaisy revision specified in `source/hardware/firmware/dependencies.json`. Both images must match their saved section maps and hashes. The build still emits warnings about indentation, bare-metal system call stubs and a writable executable ELF segment. Review the actual startup, memory protection and error paths on the target. No flash image or manufacturing plots are supplied.

From the repository model directory with the repository root on PYTHONPATH, run `python3 verify_c52_kit.py` for electrical and placement checks. For the full build add `--meshes PATH_TO_C49_REVIEW_ZIP --sdk PATH_TO_BUILT_LIBDAISY --archive NEW_OUTPUT_ZIP` with the Arm toolchain on PATH. Only the 37 verified STL files come from that earlier ZIP. Run `python3 verify_c52.py --spice` separately to regenerate the power sweep. The bench work still includes dry bypass and dropout recovery, left and right audio level, clipping, noise, distortion, latency and clicks with LEDs and all controls active.
