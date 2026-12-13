# AFX-1000 · Engineering review S03 and P03

[Signal project](signal/signal_main.kicad_pro) · [Power project](power/power_protection.kicad_pro) · [Offline component locator](bench.html) · [Prior S02 and P02](../service-review/README.md)

**Hold fabrication and power-up.** These projects are editable in KiCad 10. The signal board still requires an approved ES9292QPRO package drawing for A_U201, including its exposed pad and stencil details. Power P03 here means the combined protection board revision. The standalone P03 supply is a separate design.

## Signal S03

![Audio bit clock route](signal/clock.svg)

The [clock walk](signal/clock.json) traces one chain of segments through both header pads. The two pads are inline in the saved layout. Installed headers, leads and the processor module can add loading and stubs. The 32.01 mm In2 section still runs around the LED routing. The revision removes two small jogs on In5 and two more on In2. It makes little difference to total length. Shorter direct alternatives conflicted with the LED fanout.

| Net | S02 planar mm | S03 planar mm | Change |
|---|---:|---:|---|
| LINK_BCLK | 165.401 | 165.345 | 53 segments reduced to 45 |
| SDMMC_D3 | 71.872 | 71.076 | Removed a fold at the via and regularized the front escape |
| SDMMC_CLK | 68.041 | 67.279 | Chamfered the final turn |
| SDMMC_CMD | 67.067 | 66.540 | Chamfered the final turn |

The spread across CLK, CMD and D0 through D3 falls from 7.740 to 6.943 mm. These are planar centerline lengths of the named nets, excluding resistors, separate source nets, vertical travel and module internals. They cannot establish delay or skew. The [comparison](signal/verification.json) checks unchanged via positions and distances to ground returns, and no increase in centerline outside projected adjacent ground. The digital 5 V pour gained 0.024 mm² around the In2 clock changes. Its rear fill is unchanged.

The SD clock via remains 3.14 mm from the nearest drilled ground return. Check edge rates, stack dimensions, source damping, receiver timing and clock quality with the actual header population. Confirm codec noise performance with the LED drivers and SD card active. Repeat after placing A_U201.

## Power P03

[Placement and copper changes](power/changes.json) · [Electrical comparison](power/verification.json) · [Rear contact study](power/contact-options.svg) · [OpenSCAD fit review](power/fit-review.scad)

P_C101 moved 0.62 mm toward the top edge in board coordinates. Its input and return traces now measure 0.60 and 0.65 mm wide. P_C241 and P_R241 moved 1.10 mm down, with the resistor also moving 0.65 mm right. Check input transients, LT3045 SET noise and local temperature on hardware. The Kelvin sense path to P_C254 and the three components' electrical assignments are retained.

The [contact screen](power/contact-options.json) now finds candidate patches in all ten projected regions, up from eight. The other eight patch areas are unchanged. The screen uses complete 0.10 mm grid cells, room for a 1.50 mm square, at least 0.30 mm clearance and inherited package and lead envelopes.

| Region | Original window | Usable area in P02 | Usable area in P03 | Minimum gap | Contains center |
|---|---:|---:|---:|---:|---|
| P_U22 | 16 mm² | 0 | 6.40 mm² | 0.32 mm | Yes |
| P_U101 | 25 mm² | 0 | 7.68 mm² | 0.32 mm | No |

Six full windows still [intersect 30 rear courtyards](power/thermal-regions.json). The smaller patches can overlie live copper. No thermal or isolation credit is assumed. Check insulation, compressed thickness, force, registration, heat spreading and junction temperature. The [envelope comparison](power/envelopes.json) flags three component pairs for dimensional review, including M_R82 and M_C40 with only 0.12 mm of courtyard clearance. It records 338 power and 33 signal footprint poses changed since the housing capture.

The ISO7721FDR warnings remain visible. N_U19 pin 4 is PWR_N19_SOURCE and N_U24 pin 4 is PWR_N12_SOURCE. Each pin 5 is PWR_AGND. Review isolation, domain voltages and partial-power operation. A grounded scope clip on pin 4 could short a negative supply.

## Construction sensitivity

The [local analog model](power/analog-stack.json) solves P_U22.10 to P_J24.1 on the saved F.Cu, In4 and In5 pours. It models the two inner layers separately at assumed depths of 0.70 and 0.90 mm. Assumptions include a finished bore of 0.30 mm, trace and barrel resistivities of 18 and 20 nΩ·m at 20 °C and a temperature coefficient of 0.0041 per °C. The local target is 1 mΩ.

| F.Cu / each center layer / barrel wall, µm | 0.100 mm mesh | 0.075 mm mesh | 0.050 mm mesh |
|---|---:|---:|---:|
| 35 / 35 / 25 | 1.750 | 1.683 | 1.699 |
| 70 / 70 / 25 | 1.118 | 1.084 | 1.093 |
| 70 / 70 / 35 | 0.969 | 0.936 | 0.944 |
| 70 / 70 / 50 | 0.857 | 0.824 | 0.832 |
| 85 / 70 / 25 | 1.063 | 1.035 | 1.041 |
| 85 / 70 / 35 | 0.915 | 0.887 | 0.893 |
| 85 / 70 / 50 | 0.803 | 0.775 | 0.781 |

Values are milliohms at 85 °C. Mesh pitch changes numerical resolution. Marginal cases need additional margin for real manufacturing variation. The model omits joints, external links, return paths and self-heating. Obtain the fabricator's guaranteed minima, actual bore and layer depths. Rerun and verify with four-wire measurements before accepting a construction.

The [earlier analog method applied to P03](power/resistance.json) combines the common area of both center layers into one sheet and uses different material assumptions. The heavy-copper examples on the finest grids give 0.754 mΩ for analog and [0.408 mΩ for digital](power/local-feed.json). These separate studies are estimates, with no supplier guarantee.

## Verification and limits

KiCad 10.0.8 reports no ignored checks, geometry violations or unconnected items among placed parts after refill and reload. The signal parity warning identifies the missing A_U201. Power parity is clean. Both projects retain the previous schematics, rule files, libraries and drill counts.

| Board | Placement and connectivity | Native reports | Plotted layers |
|---|---|---|---|
| Signal | 477 footprints, 1,631 assigned pads, 425 physical groups | [DRC](signal/drc.json) · [Reload](signal/reload.json) · [ERC](signal/erc.json) · [1,670 drills](signal/drill-export.json) | [Front](signal/F.svg) · [Rear](signal/B.svg) · [Mask and paste](signal/openings.json) |
| Power | 1,101 footprints, 3,481 assigned pads, 734 physical groups | [DRC](power/drc.json) · [Reload](power/reload.json) · [ERC](power/erc.json) · [3,458 drills](power/drill-export.json) | [Front](power/F.svg) · [Rear](power/B.svg) · [Mask and paste](power/openings.json) |

No drills intersect the four plotted mask or paste layers. Confirm treatment of the [21 signal thermal land contacts](signal/lands.json) with the assembler. Review tenting, solder loss and voids. Confirm minimum finished copper and plating, drill registration, 0.15 mm local pad clearances, 0.20 mm general spacing and maximum finished thickness against the connectors. See the [S03 and P03 qualification checklist](qualification.md) for the via locations by part and the fabrication questions.

The [profile gap](pair.json) is 1.60 mm. The [22 main washer locations](mounts.json) pass the nominal screen but N_H102 retains just 0.01151 mm beyond the 2.40 mm envelope. Confirm actual hardware, registration, D_H2 and D_H5 sensor mounts and harness access. The [housing capture](power/mechanical-freshness.json) is out of date. Component and tail envelopes in the fit study use inherited heights. Repeat the assembly checks after revising the housing model.

Open bench.html locally to search a net, reference or value. The rear view is mirrored. The locator uses simplified pads. Use the PCB files for fabrication geometry. The service text is static and must be checked after any component moves.

## Rechecking a revision

Use Python 3.10 or newer for the frozen report tests. Native geometry and mesh work requires the repository, KiCad 10 Python bindings, NumPy, SciPy and Shapely 2. Compare regenerated reports before updating the manifest. Use a separate copy for edits. Refill and save the boards first, then refresh the assembly, drill and aperture reports for those exact saved files.

~~~sh
python test_engineering.py
python check.py signal
python check.py power
python analog_stack.py
python clock.py
python bench.py
for board in signal/*.kicad_pcb power/*.kicad_pcb
do
  kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity "$board"
  kicad-cli sch erc --severity-all "${board%.kicad_pcb}.kicad_sch"
done
~~~
