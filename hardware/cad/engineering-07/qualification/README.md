# AFX-1000 · S07 and P06 fabrication review

**13 December 2026 · Hold fabrication, assembly and power-up.** This review covers the [S07 signal board](../signal/signal_main.kicad_pro) and the [P06 rear contact trial](../../p06_contact_trial/power/power_protection.kicad_pro). The design files remain unchanged. The stackups are proposals for a fabricator to evaluate. No assembled hardware measurements are available.

[See the P06-T4 analog feed and cooling trial](../cooling/t4/README.md) for the additional capped via, revised ceramic bases and measured-fit worksheet. Keep its board, via schedule and mechanical files together.

## Package and assembly

The [ESS product page](https://www.esstech.com/products-overview/codecs/) still lists [ES9292PRO v0.1](https://www.esstech.com/wp-content/uploads/2026/08/ES9292_DS_v0.1.pdf). The retrieved SHA-256 matches the [package study](../../ess9292_trial/README.md). Page 183 identifies a 7 × 7 mm QFN. Page 15 refers to a separate sizing drawing for pad 49. No dimensioned ES9292QPRO drawing or approved stencil was located. Obtain the drawing number, revision, pin 1 view, terminal tolerances, pitch, pad 49 size and offset, seating height, land pattern, mask, stencil and via treatment. Compare all 49 assignments and dimensions against the trial before updating the library, board, BOM or placement output.

A_U201 still uses an ES9291Q proxy. Its 5.30 mm square exposed pad has sixteen nominal 1 mm square paste windows, about 57% area. Nine 0.30 mm drills lie within the front mask opening. The [plotted check](production.json) finds 0.104558 mm minimum nominal separation from front paste. Paste separation cannot prevent wicking through exposed bores. The board setup does not request via filling or capping. Agree on filled, planarized, copper-capped vias and stencil transfer with the assembler, including void limits and X-ray inspection. Keep placement and assembly outputs on hold. Correct the inherited SIGNAL S06 legend before release.

## Fabricator review

KiCad 10.0.8 passed DRC, schematic parity and connectivity on both saved boards and after independent zone refills in temporary copies. No checks were ignored. The two P06 ERC warnings are N_U19 and N_U24 pin 4, GND1. Confirm isolated negative-domain returns and use suitable isolated instrumentation before energizing.

| [Export and rule checks](production.json) | S07 | P06 trial |
| --- | ---: | ---: |
| Board size, mm | 268 × 63 | 320 × 181.1 |
| Through vias | 1,391 | 3,252 |
| Matched Excellon hits | 1,737 | 3,458 |
| Maximum axis rounding, mm | 0.0005 | 0.0005 |
| Via drills intersecting front / rear mask openings | 9 / 0 | 0 / 0 |
| Via drills intersecting front / rear paste openings | 0 / 0 | 0 / 0 |
| Minimum front / rear paste gap to a via bore, mm | 0.104558 / 0.124715 | 0.110 / 0.105 |
| Pairs below 0.20 mm under a uniform clearance test | 22 | 16 |

The last row comes from replacing only the internal pad exceptions on temporary copies. All flagged gaps are 0.15 mm at A_U101, A_U102, A_U105, A_U106, P_U20 or P_U23. Check the coordinates in each board’s `uniform_020` list against finished etch tolerances. The 21 other signal thermal-land drills are under D_U3001 through D_U3004, outside the mask apertures. Confirm registration and the tenting process separately. Drill locations appear in `contacts` in board XY, in mm. Final copper artwork, panelization, paste release, procurement, assembly orientation and first article inspection still require review.

### Proposed symmetric stacks

Read each list from front to back in µm. Both nominal stacks sum to 1.60 mm excluding mask and finish. They assume flat layers. The saved boards have no agreed dielectric build.

| Board | Copper by layer | Dielectrics between layers |
| --- | --- | --- |
| S07 | 35 × 8 | 110 / 220 / 210 / 240 / 210 / 220 / 110 |
| P06 | 70 / 35 / 35 / 70 / 70 / 70 / 70 / 35 / 35 / 70 | 110 / 120 / 120 / 110 / 120 / 110 / 120 / 120 / 110 |

Request written confirmation of resin fill around heavy copper, dielectric availability and Dk, finished copper minima, thickness and warpage limits, clearance after etch, mask registration, minimum barrel plating, finished bores, annular rings, coupons and cross sections. Confirm the fan connector's maximum board thickness. A 0.60 mm via land with a 0.30 mm finished bore and 40 µm radial plating would need roughly a 0.38 mm tool before allowances, leaving just 0.11 mm radial copper to that tool before drill wander. The shop must confirm tool compensation and whether 40 µm walls are compatible with the outer foil, fine pads and filled-via process. Re-solve with their actual limits.

### Power and digital timing

[Local feed calculations](construction.json) use copper center depths of 0.67 / 0.86 / 1.04 mm for In4 through In6. Both paths use 18 and 20 nΩ·m for trace and barrel resistivity at 20 °C, 0.0041/°C and 0.30 mm finished bores. Trace and barrel variations below hold center depths fixed. These calculations cover selected paths and omit connectors, solder, returns and transients.

| Feed copper / barrel wall, µm | Grid, mm | Analog P_U22.10 to P_J24.1, mΩ at 85 °C | Digital P_L20.2 to P_J23.1, mΩ at 85 °C |
| --- | ---: | ---: | ---: |
| 35 / 25 | 0.075 | 1.661 | 0.898 |
| 70 / 25 | 0.075 | 1.064 | 0.513 |
| 70 / 35 | 0.075 | 0.921 | 0.474 |
| 70 / 40 | 0.075 | 0.877 | 0.462 |
| 70 / 40 | 0.050 | 0.885 | 0.458 |
| 63 / 35 | 0.075 | 0.988 | 0.517 |

The analog path sets the tighter constraint against the 1 mΩ local target. At 63 / 35 the computed margin is only 0.012 mΩ. The highest loaded analog via carries about 56% of the modeled feed current at 70 / 40. Verify current sharing, heating and four-wire voltage drop before accepting this stack.

The [S07 bit clock screen](signal_integrity.json) follows 165.345 mm of 0.20 mm trace with five vias and two inline headers. The 5 µm electrostatic grid estimates B.Cu, In5, In2 and In3 at 49.1, 45.2, 53.5 and 54.8 Ω at Dk 4.2. It assumes continuous planes on In1, In4 and In6, air over the external trace and no neighboring traces. Loss, stops in the return plane, via inductance, package parasitics and the module path are omitted.

The 216 lossless step cases cover Dk 3.8–4.6, driver resistance 10–40 Ω, 1 or 6 pF per header, 5 or 15 pF receiver, 0.5 pF per via and 0.5–2 ns rise times. The 33 Ω group peaked at 104.3% and took up to 9.0 ns to settle within 10%. The 47 Ω group peaked at 100.01% and took up to 10.42 ns. Keep 33 Ω for the initial comparison. The earlier [wider impedance sweep](../../engineering-06/signal/clock-load.json) showed larger excursions. Verify the true driver and receiver limits, setup, hold and repeated threshold crossings on the prototype.

## Installed geometry and cooling

[Surface testing](fit.json) compared 1,553 component and 517 tail boxes against 34 installed STL meshes, then expanded each box by 0.25 mm per face. Only the coarse jack and switch boxes intersected the rear plate. The [split body and travel checks](receiving.json) use the earlier [inlet allocations](../../input_power.py) at the P06 seat. The [PJ-102AH drawing](https://cdn-shop.adafruit.com/datasheets/21mmdcjackDatasheet.pdf) shows a 9 mm wide body. The [JS102011SAQN drawing, page 4](https://www.ckswitches.com/media/1422/js.pdf#page=4) shows a 9 × 3.6 mm body and 2 mm travel. The allocated jack, switch body and actuator sweep first hit the mesh at sampled expansions of 0.35, 0.30 and 0.40 mm respectively. These are discrete tests, not guaranteed tolerances. Check the plug, panel thickness, screw access and recessed actuator physically.

The five inherited box overlaps have nominal KiCad Fab outline gaps of 1.00–2.27 mm. They still require actual part tolerances. The mesh screen detects surface intersections only. It excludes enclosed volumes without surface crossings, board deflection, cable routing and moving lever sweeps. It does not repeat the complete chassis qualification.

![Rear contact alternatives in board coordinates](contacts.svg)

At ±0.15 mm placement error, eight earlier contact options include via bores. The revised rectangles keep at least 0.32 mm to the nearest modeled via drill. Only three keep the device center covered at every offset. P_U22 remains over SET and auxiliary copper. Require electrical insulation and check coupling to SET.

Nine samples per original contact show 5.1 mm from board underside to shell. A straight 3 W/(m·K) filler across this distance at the earlier P_U101 and P_U22 areas would contribute roughly 453 and 324 K/W respectively, even before interface losses. Avoid relying on a thick soft pad alone. The [underbody cooling candidate](../cooling/README.md) uses nine revised rectangles and widens U20 over two ground bores that must be filled, capped and planarized. The P06-T2 ground traces require their own fabrication review. Verify its heat rejection on hardware. Establish gap extremes, compression force, PCB bow and dielectric requirements with actual materials. Repeat fit, isolation and load tests before adopting the coordinates.

## Bench and reproduction

[Prototype capture instructions](PROTOTYPE.md) cover test signals, CSV inputs and hold points. No test signal or simulated result is a hardware measurement.

Run from the repository root with KiCad 10.0.8 and matching pcbnew, Gerbonara, NumPy, SciPy and Shapely 2.1, assertions enabled. Follow the [studio export setup](../../studio/README.md#reproduce) for OpenSCAD and the installed mesh sources. All plots and drill files are temporary.

~~~sh
q=hardware/cad/engineering-07/qualification
work=$(mktemp -d)
python "$q/production.py"
python "$q/construction.py"
python "$q/signal_integrity.py"
python hardware/cad/studio/export.py "$work/mesh"
python "$q/fit.py" "$work/mesh"
python "$q/receiving.py" "$work/mesh"
python "$q/contact_map.py"
python "$q/test_qualification.py"
~~~
