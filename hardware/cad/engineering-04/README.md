# AFX-1000 · Signal S04 and power P04

[Signal project](signal/signal_main.kicad_pro) · [Power project](power/power_protection.kicad_pro) · [Compare 11 locations](review.html) · [Component and pin locator](bench.html) · [S03 and P03 baseline](../engineering-03/README.md)

**Hold fabrication and power-up.** These KiCad 10 boards improve clearance around the main fasteners and shorten the distance to ground returns at three signal transitions. Neither board changes the schematic, footprints, hole positions for mounting, part placement or net assignments. P04 denotes the combined power and protection board.

## Main mounting points

The [front copper check](mounts.json) uses the same 4.50 mm maximum washer diameter and 0.15 mm radial registration allowance as the baseline. Each value below is the shortest remaining gap in millimetres beyond that 2.40 mm radius. The comparison covers tracks, annuli, pads, copper graphics and filled zones without credit for solder mask.

| Mount | Previous | Current |
|---|---:|---:|
| N_H102 | 0.0115 | 0.1212 |
| N_H101 | 0.0260 | 0.1812 |
| H_NEW1 | 0.0192 | 0.1613 |
| H_NEW3 | 0.0328 | 0.1155 |
| H_NEW4 | 0.0313 | 0.1618 |
| H_NEW5 | 0.0284 | 0.1866 |
| H_NEW8 | 0.0492 | 0.1818 |
| D_H4 on signal | 0.0726 | 0.1445 |

All 22 screened locations clear the envelope. The tightest is now H_NEW3. The comparison test flags any gap below 0.10 mm as an engineering regression. This is a review threshold, with actual hardware tolerances still to be checked. Confirm bearing diameter, post concentricity and assembly float. D_H2 and D_H5 need separate sensor assembly review.

P04 shifts 26 vias by at most 0.288 mm and adjusts 138 trace segments. Each via retains the same drill, annulus diameter and directly connected trace IDs. The [power change log](power/changes.json) preserves the old and new coordinates. Check the existing tight bend on NBIAS_L_INV near (12, 96) during etch review. Its included centerline angle changes from about 67° to 65°.

## Signal returns

Three new 0.60 mm ground vias with 0.30 mm drills connect to the saved In1, In4 and In6 ground fills. Two LED vias moved, one for the clock return and one at D_H4. The [signal comparison](signal/verification.json) measures center distances to the nearest ground via or drilled ground pad.

| Signal transition (mm) | S03 (mm) | S04 (mm) | New ground via (mm) |
|---|---:|---:|---|
| SDMMC_CLK (209.24, 76.65) | 3.141 | 0.830 | 208.410, 76.655 |
| LINK_SDA (251.1, 81.6) | 6.014 | 2.078 | 252.510, 80.074 |
| LINK_SDA (254.1, 84.6) | 6.424 | 2.376 | 253.608, 86.924 |

The [signal changes](signal/changes.json) include short detours in LINK_SCL and POT_RAW_08. LINK_SCL increases from 227.960 to 228.429 mm. The SD and audio routes keep their lengths. No screened serial net gained centerline outside projected adjacent ground. The four digital 5 V pours each differ by less than 0.00001 mm². These geometric checks do not establish loop inductance, timing or immunity to coupling.

The [audio bit clock](signal/clock.svg) still measures 165.345 mm in plane. Its five vias and the header loading need signal integrity review. Keep the A_U201 reservation until ESS supplies the ES9292QPRO package and exposed pad details. Place and route the codec and repeat all checks before seeking release.

## Power and assembly

The [power comparison](power/verification.json) checks pad connectivity, Kelvin sense separation and both ISO7721FDR domains. Two ERC warnings remain visible. Pin 4 of N_U19 and N_U24 returns to PWR_N19_SOURCE and PWR_N12_SOURCE respectively. Pin 5 on both is PWR_AGND. Verify domain voltages and startup with suitable isolated instrumentation. A grounded probe clip on pin 4 could short a negative supply.

The [ten rear contact options](power/contact-options.svg) retain their areas, including the offset patch under P_U101. Check insulation, compression, heat flow and temperature under load. The [OpenSCAD study](power/fit-review.scad) uses inherited heights. The [housing capture](power/mechanical-freshness.json) remains out of date. The [1.60 mm board separation](pair.json) alone cannot qualify installed fit.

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

The [earlier analog method applied to P04](power/resistance.json) combines the common area of both center layers into one sheet and uses different material assumptions. The heavy-copper examples on the finest grids give 0.754 mΩ for analog and [0.408 mΩ for digital](power/local-feed.json). These separate studies are estimates, with no supplier guarantee.

## Verification

| Board | Saved copper | Native checks | Assembly checks |
|---|---|---|---|
| Signal | [Front](signal/plots/signal_main-F_Cu.svg) · [Rear](signal/plots/signal_main-B_Cu.svg) | [Refill](signal/drc.json) · [Reload](signal/reload.json) · [ERC](signal/erc.json) | [1,673 drills](signal/drill-export.json) · [Openings](signal/openings.json) |
| Power | [Front](power/plots/power_protection-F_Cu.svg) · [Rear](power/plots/power_protection-B_Cu.svg) | [Refill](power/drc.json) · [Reload](power/reload.json) · [ERC](power/erc.json) | [3,458 drills](power/drill-export.json) · [Openings](power/openings.json) |

KiCad 10.0.8 found zero geometric violations or opens among placed parts at refill and reload. The missing codec is the signal board's sole parity warning. Power parity is clean. No drill intersects the plotted mask or paste openings. Confirm via treatment for the [21 signal thermal land contacts](signal/lands.json). See the [qualification checklist](qualification.md).

Open review.html locally for the eight changed mounts and three return paths. Open bench.html to find components and pins. Use the native PCB files for geometry. The service text is static and needs rechecking after edits.

Run the saved tests from this directory with Python 3.10 or newer. Geometry and mesh checks require the repository, KiCad 10 bindings, Shapely 2, NumPy and SciPy. Regenerate reports from the same saved, zone-filled boards and review differences before updating the manifest.

~~~sh
python test_engineering.py
python check.py signal
python check.py power
python analog_stack.py
python clock.py
python review.py
python bench.py
~~~
