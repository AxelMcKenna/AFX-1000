# Power and protection board — 9 open connections

[Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · Both viewed from above

[KiCad 10 project](power_protection.kicad_pro) · [PCB](power_protection.kicad_pcb) · [Previous layout](../native-routes-11/README.md) · [Open connections by pad group](connectivity.json)

**Engineering review only. Do not fabricate or power this revision.** KiCad reports 9 opens across 7 nets. This pass closed 2 connections across 2 nets. The eleven passes have closed 184 connections from the [193-open layout](../native-routes-193/README.md).

## Changes

- N19_CLAMPS_RELEASE_HCS connects N_U32 pin 1 to N_U38 pin 8. The two front pads now reach a common copper path through the inner and back layers. Review the ground path from N_U32 pin 2 and the local bypass routing. Check the clamp release timing under the specified startup and shutdown conditions.
- N12_OV_REF connects M_R49 pin 2 to M_U2 pin 11. The [positive undervoltage sense via](p12-uv-sense-via.json) moved 0.200 mm. Both 0.21 mm traces meet the relocated 0.65 mm land with its original 0.30 mm drill. M_R48 pin 2 and M_C16 pin 1 remain separate from the comparator input. Check coupling to the other sense lines and the 2.5 V reference.

No components moved. The [previous pass](../native-routes-11/README.md) documents the −12 V transient sensing pair, the long overvoltage monitor branch and two changes to zone outlines.

## Timing capacitor placement

The [thermal projection](thermal.json) rotates the standalone P03 U20 contact rectangle with P_U20. The resulting bounds are X 173.50–181.50 mm and Y 131.50–141.50 mm. N_C95 clears this area by 0.28 mm. Four inherited back courtyards overlap the projection, including P_C204, P_R114, P_R202 and P_R203. Reconcile the contact footprint and pad thickness with the enclosure before accepting these placements.

## New traces and return paths

| Net | Length (mm) | Vias | Screened (mm) | Over ground gaps (mm) |
|---|---:|---:|---:|---:|
| N12_OV_REF | 45.40 | 4 | 31.69 | 4.77 |
| N19_CLAMPS_RELEASE_HCS | 57.94 | 6 | 32.98 | 5.09 |

The [ground survey](reference.json) samples added tracks adjacent to In1.Cu or In6.Cu at intervals of 0.10 mm or less. Of 64.67 mm screened, 9.86 mm lack ground immediately above or below. Another 38.67 mm on In3 and In4 are outside this screen. Replacement traces cross 9.91 mm of gaps. No sampled points on unchanged tracks lost coverage. Check the reference distribution, switching noise, delay and coupling on the long runs.

The previous [ground survey](../native-routes-11/reference.json) found 68.55 mm of E28_FAULT_ANY over gaps in the adjacent reference plane. Review that fault path and check the +19 V distribution on In4.Cu, which lost 35.03 mm² in the previous pass.

## Remaining connections

| Circuit | Nets | Opens |
|---|---:|---:|
| Rail monitors | 5 | 5 |
| Shared across sheets | 2 | 4 |

Each dot separates physically disconnected groups on the same net. Commas group pads that already share copper. Large groups show representative pads. See the [full pad lists](connectivity.json) before choosing tie points.

| Net | Opens | Disconnected pad groups |
|---|---:|---|
| 5V_DIG_OV_OK | 1 | M_R100.1, M_U10.13 · M_R101.2, M_U4.13 |
| 5V_DIG_UV_OK | 1 | M_U10.12 · M_R93.1, M_R94.2, M_U4.14 |
| N12_OV_REF | 1 | M_C16.1, M_R48.2 · M_R49.2, M_U2.11 |
| V5_REG_OV_OK | 1 | M_U10.10 · M_R86.1, M_R87.2, M_U4.1 |
| V5_REG_UV_SENSE | 1 | M_C25.1, M_R75.1 · M_R74.2, M_R78.2, M_U4.5 |
| PWR_5V_DIG_SRC | 2 | P_J23.1, P_J3.1 · F_C302.1 (+30 more) · P_L20.2, E_J11.1 (+30 more) |
| PWR_V5_REG_SRC | 2 | P_J24.1 · P_U22.10 (+5 more) · E_J10.1 (+12 more) |

The remaining connections are in the 5 V distribution paths and rail monitors. The [DRC report](drc.json) identifies the endpoints and their board coordinates.

## Supply copper

The [rail margin comparison](rails.json) checks pairs of common via and pad centers on PWR_P19, PWR_N12_SOURCE and PWR_N19_SOURCE. No pair separated on the actual fills. All probe pairs connected in the parent at the tested offsets remained connected at those offsets. Offsets shrink the fill equally on both sides.  Measure voltage drop and temperature rise under load at the affected branches.

The [fill comparison](contacts.json) checked 624 common contacts across 45 non-ground net and layer pairs. No checked contact disappeared or separated from its original group. The B.Cu digital output fill between E_J4 and E_C24 retains a path at 0.20 mm inward offset and separates at 0.25 mm in both layouts. The [input and digital source probes](planes.json) also retain their previous results. These are geometric checks. Verify voltage drop and thermal limits under load.

The [power ports](ports.json) retain all 22 LT3090 assignments. Finish both regulator-to-stud feeds and the digital fan branch. Reconcile the external links from P_J23 to E_J11 and P_J24 to E_J10 with the consolidated schematic. The [P03 requirements](../../../electronics/power_distribution/p03/README.md) limit each local feed to 1 mΩ and each installed link to 2 mΩ. The J2 and J3 5 V pins are for probing. The monitor dividers, interlocks, disconnect logic, fan watchdog timing, switch loop, thermal interfaces and enclosure fit also require work.

### Installed links

| Studs | Wire | Center separation | Maximum wire length | Length above straight span |
|---|---|---:|---:|---:|
| P_J23 to E_J11 | Alpha 3080, AWG 12 | 83.00 mm | 110 mm | 27.00 mm |
| P_J24 to E_J10 | Alpha 3081, AWG 10 | 148.57 mm | 190 mm | 41.43 mm |

The center separation is a lower bound. Confirm bends, termination space, insulation and strain relief against the enclosure. Measure each installed link using four wires, including solder joints, bolted joints, crimps and wire in the measured path.

### Existing digital feed

P_L20 pin 2 already reaches E_J11 through a front trace, two vias near X 176 mm, the In4.Cu fill and two vias near X 128 mm. P_J23 remains separate with the P_J3 probe. The [digital path check](digital.json) estimates **1.456 mΩ for the In4.Cu section alone** at 20 °C with 70 µm copper. Square grid pitches of 0.150, 0.100 and 0.075 mm give 1.466, 1.456 and 1.456 mΩ. The model uses ideal via terminals, excludes the outer traces and barrels, and leaves the branch loads open. Assess current division before fitting a parallel link.

For scale, straight 85 µm copper strips spanning the actual center distances would need widths of 6.14 mm from P_L20 pin 2 to P_J23 and 5.78 mm from P_U22 pin 10 to P_J24 to reach 1 mΩ at 20 °C. These are separate local feed calculations. They omit necks, vias, spreading resistance, heating and manufacturing tolerances. P_U22 pin 10, P_J24 and E_J10 still belong to three separate groups.

## Board spacing

The [two-board check](pair.json) compares both KiCad profiles and the placed component courtyards in shared XY coordinates. The nearest board edges are 1.60 mm apart at the step near X = 288 mm. The closest front courtyards are M_C17 and A_C122 at 3.91 mm. The closest back courtyards are P_D103 and A_H4 at 5.85 mm. This excludes the missing A_U201 package, Z heights, harnesses, standoffs, tolerances and enclosure. Repeat after placing the codec.

## Verification

KiCad 10.0.8 [DRC after refill](drc.json) and [DRC after reload](reload.json) agree on the 9 disconnected pad-group pairs. Both report zero other violations, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the isolated GND1 warnings at N_U19 and N_U24 pin 4.

The board retains 605 zones, 1,101 footprints with 1,101 unchanged placements and 3,481 assigned pads. The physical group count fell from 745 to 743 with zero splits. The [replacement record](detours.json) covers 25 changes preserving widths, nets and layers. The comparison checks both ends of each replacement. It also checks the trace ends at the moved via. The [route coordinates](routes.json) identify each branch by net, layer and width. The layout adds 52 further segments and 10 through vias.

All 3,348 [exported drill hits](drill-export.json) match the PCB. None of the 3,142 through-via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The smallest drill-to-opening gap is 0.105 mm. Confirm drill and mask registration with the fabricator.

Run the following from this folder with KiCad 10, its Python bindings, Shapely 2, NumPy and SciPy. The comparison scripts use the saved board and reports. For a new revision, save fresh zone fills, regenerate both DRC reports and repeat the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md).

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-11 .
python ../check_reference.py ../native-routes-11 .
python ../check_supply_planes.py ../native-routes-11 .
python ../check_fill_contacts.py ../native-routes-11 .
python ../check_rail_margins.py ../native-routes-11 .
python ../check_timing_clearance.py .
python ../check_power_ports.py .
python ../check_digital_path.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-136/signal_main.kicad_pcb
~~~
