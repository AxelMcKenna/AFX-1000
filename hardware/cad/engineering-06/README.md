# AFX-1000 · Signal S06 and power P06

**Engineering review only. Hold fabrication and power-up.** A_U201 still needs an approved ESS ES9292QPRO land and stencil pattern, placement and routing. Confirm the power-board construction and thermal solution before building a prototype.

[Signal KiCad project](signal/signal_main.kicad_pro) · [Power KiCad project](power/power_protection.kicad_pro) · [Interactive copper review](review.html) · [Etch review CSV](etch-review.csv) · [Component and pin locator](bench.html) · [Qualification plan](qualification.md) · [Previous revision](../engineering-05/README.md)

## Routing changes

| Board | Edits | Nets changed | Summed trace length removed | Acute joints outside pads and vias | Local windows with acute gaps |
|---|---:|---:|---:|---:|---:|
| [Signal](signal/verification.json) | 12 | 7 | 21.70 mm | 12 → 0 | 6 → 1 |
| [Power](power/verification.json) | 63 | 31 | 67.56 mm | 64 → 0 | 48 → 11 |

Lengths sum the affected track segments, including overlapping sections. They do not describe signal propagation distance. The edits preserve schematic connections, components, pad assignments, via geometry and positions, and the physical connectivity groups of assigned pads. The scripts replay changes against S05 and P05 and compare every resulting segment and via with the saved boards. On eight mixed-width edits the wider source width carries through the replacement.

- **Analog 5 V** now goes directly into the via near (81.455, 79.575) mm. The revised 0.60 mm trace replaces three segments spanning 2.517 mm with a 1.176 mm run. The former junction left an acute gap in merged copper. The revised window is clear.
- **LINK_CODEC_RUN** had overlapping tracks beneath the control circuitry. The affected section now uses two segments totaling 0.650 mm, down from 11.973 mm. The control net remains separate from the reserved ESS footprint. COIL_ENABLE also loses a redundant fold.
- **Ground** on In1 near (229.11, 60.84) mm contained a spur extending from one pour into a gap. The removal check verifies the six discarded segments touched no pads, vias or other tracks and reached only one continuous fill. A separate 88.31° gap at the pour boundary remains in both revisions.
- **Power monitoring** now feeds M_R79 from one centered, vertical 0.40 mm branch off the 3.3 V rail. The two original endpoints lay inside the same pad. The edits also shorten the N19_OV_OK, N19_WD_ARMED and MCU_HEALTH routing.
- **Serial paths** retain the same metrics on all 20 screened nets, including audio and SD. The [bit clock](signal/clock.svg) still spans 165.345 mm in plane with five vias and two inline header pads. Keep A_R214 at 33 Ω for now. Compare 47 Ω on a prototype using the [measurement procedure](qualification.md). The [864 scenarios](signal/clock-load.json) use an ideal line and assumed driver and load parameters. The actual receiver waveform is unknown.

## Inspect the copper

The [signal](signal/bends.json) and [power](power/bends.json) centerline checks count joints below 89.99° where exactly two same-net track ends share a point on one layer outside that net's pads and vias. Branches, pad entries, overlapping tracks and zone boundaries need separate inspection.

The [signal copper](signal/copper.json) and [power copper](power/copper.json) reports reconstruct the 76 former locations. Each view spans 4.5 mm. The screen merges the selected net's trace widths, via annuli, pads and saved fills, subtracts drilled holes and marks concave corners with dielectric angles under 89.99° within 0.80 mm of the old joint. The white center dot and dashed radius stay fixed between revisions. Grey copper shows other nets. These are local polygon approximations. They cannot predict etch yield or qualify the whole artwork.

Across the 76 windows, the number with an acute gap fell from 54 to 12. There are 13 remaining tips. Twelve match previous features. On B.Cu near RAW_N22, three previous tips became one in a different position. The tightest angle there increased from 45.83° to 49.82°. Review that change with the board shop. The sharpest remaining feature is an unchanged 14.04° gap in PWR_AGND on In1 at (52.057, 120.716) mm. Check that location against the final plane artwork and the supplier's etch capability.

Choose **Etch review** to sort the remaining windows by tightest gap. The CSV records each flagged tip in board coordinates. A previous match means a gap on the same net and layer within 5 µm and 0.1° in that window. Overlapping windows can show the same feature. The **Trace edits** view shows the ordered segment changes. Neighboring edits can share a track. The KiCad projects contain the final geometry.

## Power, assembly and remaining decisions

- **Construction.** The [analog feed](power/analog-stack.json) from P_U22.10 to P_J24.1 has a 1 mΩ local target. At 85 °C on a 0.050 mm mesh the 35/35/25 µm case gives 1.699 mΩ, while 85/70/50 µm gives 0.781 mΩ. Values describe outer copper, each center layer and barrel plating respectively. The heavier case leaves about 0.219 mΩ modeled margin before manufacturing variation. The [digital path](power/local-feed.json) has a separate model. Obtain actual bore, layer depths and guaranteed minimum copper thicknesses. Confirm spacing at those weights. Verify both paths, the installed links and returns under load.
- **Supply pours.** The [power](power/pours.json) and [signal](signal/pours.json) comparisons check via pairs remaining in a single fill at equal inward offsets of 0, 0.10, 0.20 and 0.30 mm. No previously connected pair was lost in those screens. This establishes geometric continuity only.
- **Assembly.** [Board clearance](pair.json) is 1.60 mm in shared XY coordinates. [Mount checks](mounts.json) use 4.50 mm maximum washer diameter plus 0.15 mm radial offset. Review D_H2 and D_H5 separately with the sensor assembly. The [housing capture](power/mechanical-freshness.json) differs at 338 power and 33 signal component poses. These differences predate the trace edits. Repeat the mechanical checks with current placement and part heights. The [OpenSCAD study](power/fit-review.scad) and [rear contact options](power/contact-options.svg) still need fit, compression, insulation and temperature verification.
- **Stencil and drilling.** The [signal](signal/openings.json) and [power](power/openings.json) plotted mask and paste checks show no openings intersected by a via drill. The [21 thermal land intersections](signal/lands.json) at the four LED drivers require an agreed via treatment, paste and inspection process.
- **KiCad 10.0.8.** After zone refill and reload, both projects have zero geometric violations and zero open connections among placed parts. The [signal parity check](signal/reload.json) retains the missing A_U201 footprint. [Signal ERC](signal/erc.json) is clean. [Power parity](power/reload.json) is clean with two [schematic warnings](power/erc.json). Pin 4 of N_U19 references PWR_N19_SOURCE and pin 4 of N_U24 references PWR_N12_SOURCE. Both pin 5 connections reference PWR_AGND. Verify the domain voltages and startup with isolated instrumentation. A grounded probe clip on pin 4 could short a negative supply.

## Recheck the work

Extract the package in full. From this directory, run the following checks on the [frozen files](manifest.json) with Python 3.10 or later. The model tests need NumPy and the polygon controls need Shapely 2.1 or later.

~~~sh
python test_engineering.py
python test_copper.py
python test_clock_load.py
~~~

The full repository, KiCad 10 Python bindings, Shapely, NumPy and SciPy are needed for geometry and solver work. The commands below print fresh reports for comparison. Update saved JSON only after review. The last two commands rebuild the offline pages and coordinate register from saved reports.

~~~sh
for board in signal power
do
    python check.py "$board"
    python bends.py "$board"
    python copper.py "$board"
    python pour_check.py "$board"
done
python analog_stack.py
python clock.py
python clock_load.py
python review.py
python bench.py
~~~
