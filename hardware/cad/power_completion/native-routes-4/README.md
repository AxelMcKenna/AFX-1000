# Power and protection board — 4 open connections

[Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · Both viewed from above

[KiCad 10 project](power_protection.kicad_pro) · [PCB](power_protection.kicad_pcb) · [Previous layout](../native-routes-5/README.md) · [Open connections by pad group](connectivity.json)

**Engineering review only. Do not fabricate or power this revision.** KiCad reports 4 opens across 2 nets. This pass closed one connection. The sixteen passes have closed 189 connections from the [193-open layout](../native-routes-193/README.md).

## Changes

V5_REG_OV_OK now connects M_U4 pin 1 to M_U10 pin 10. The upper arm uses In3.Cu. Around M_U10 two signal vias moved to clear the lead from pin 10. [NBIAS_L_OV_OK](nbias-l-ov-ok-via.json) moved to (201.12, 35.79) mm and [NBIAS_R_UV_OK](nbias-r-uv-ok-via.json) to (200.94, 37.47) mm. Both retain the 0.60 mm land, 0.30 mm drill and original trace widths. No components moved.

At (32.96, 39.16) mm the route leaves In3.Cu for In4.Cu before the narrow DC input passage near X 25 mm. The [digital undervoltage via](5v-dig-uv-ok-via.json) moved from (33.75, 39.05) to (33.99, 39.16) mm. It retains its 0.60 mm land, 0.30 mm drill and 0.20 mm connections on B.Cu and In4.Cu. Check coupling with the adjacent sense and reference traces in this corner. Two discarded layouts passed ordinary DRC apart from the four opens but split the DC input pour on In3.Cu. A third layout kept In3.Cu continuous but interrupted the same supply on In2.Cu. P12_UV_OK now passes east of the monitor via at (25.49, 43.02) mm to preserve the In2.Cu passage. Keep the layer-specific [plane test](planes.json) in the review.

In the upper arm, 0.00 mm of the In3.Cu centerline coincides in XY with the digital 5 V undervoltage monitor on In2.Cu. The [proximity check](overlap.json) measures 6.71 mm within one trace width and 12.05 mm within three widths. Check broadside coupling and possible false trips during simultaneous transitions with the actual stackup, source impedances and logic thresholds.

The monitor via at (45.25, 114.44) mm leaves the In4.Cu PWR_V5_REG_SRC pour connected between the via lands at (46.14, 118.62) and (47.96, 117.45) mm. The parent and candidate retain contact with a 0.275 mm inward offset and lose contact at 0.300 mm. This checks the local constriction only.

The long path, layer changes and interruptions in ground coverage need review. Check rise and fall times, crosstalk with the divider traces, ground bounce and the propagation of monitor faults to the disconnect logic. Verify the margin of the input planes around the new via clearances and the ±12 V copper under load. The [previous layout](../native-routes-5/README.md) documents the digital undervoltage branch.

## Timing capacitor placement

The [thermal projection](thermal.json) rotates the standalone P03 U20 contact rectangle with P_U20. The resulting bounds are X 173.50–181.50 mm and Y 131.50–141.50 mm. N_C95 clears this area by 0.28 mm. Four inherited back courtyards overlap the projection, including P_C204, P_R114, P_R202 and P_R203. Reconcile the contact footprint and pad thickness with the enclosure before accepting these placements.

## New traces and return paths

| Net | Length (mm) | Vias | Screened (mm) | Over ground gaps (mm) |
|---|---:|---:|---:|---:|
| V5_REG_OV_OK | 395.08 | 21 | 119.11 | 27.82 |

The [ground survey](reference.json) excludes ground traces and samples added tracks adjacent to In1.Cu or In6.Cu at intervals of 0.10 mm or less. Of 119.11 mm screened, 27.82 mm lack ground immediately above or below. Another 275.97 mm on In3 and In4 are outside this screen. Replacement traces cross 19.08 mm of gaps. Previously routed copper lost 0.50 mm of sampled ground coverage on PWR_P12. Check the reference distribution, switching noise, delay and coupling on the long runs.

The [11-open ground survey](../native-routes-11/reference.json) found 68.55 mm of E28_FAULT_ANY over gaps in the adjacent reference plane. Review that fault path and check the +19 V distribution on In4.Cu, which lost 35.03 mm² in that pass.

## Remaining connections

| Circuit | Nets | Opens |
|---|---:|---:|
| Shared across sheets | 2 | 4 |

Each dot separates physically disconnected groups on the same net. Commas group pads that already share copper. Large groups show representative pads. See the [full pad lists](connectivity.json) before choosing tie points.

| Net | Opens | Disconnected pad groups |
|---|---:|---|
| PWR_5V_DIG_SRC | 2 | P_J23.1, P_J3.1 · F_C302.1 (+30 more) · P_L20.2, E_J11.1 (+30 more) |
| PWR_V5_REG_SRC | 2 | P_J24.1 · P_U22.10 (+5 more) · E_J10.1 (+12 more) |

The remaining connections are all on the 5 V distribution paths. The [DRC report](drc.json) identifies the endpoints and their board coordinates.

## Supply copper

The [rail margin comparison](rails.json) checks pairs of common via and pad centers on PWR_P19, PWR_N12_SOURCE and PWR_N19_SOURCE. No pair separated on the actual fills. All probe pairs connected in the parent at the tested offsets remained connected at those offsets. Offsets shrink the fill equally on both sides.  Measure voltage drop and temperature rise under load at the affected branches.

The [fill comparison](contacts.json) checked 624 common contacts across 45 non-ground net and layer pairs. No checked contact disappeared or separated from its original group. The B.Cu digital output fill between E_J4 and E_C24 retains a path at 0.20 mm inward offset and separates at 0.25 mm in both layouts. The [input and digital source probes](planes.json) retained every previously connected pair at each tested offset. Both layouts retained the In3.Cu input path at a 0.30 mm offset. The input fills lost 8.64 mm² on In2.Cu and 126.41 mm² on In3.Cu. Recheck resistance, current crowding and rail temperature at the minimum production copper thickness. These are geometric checks. Verify voltage drop and thermal limits under load.

The [power ports](ports.json) retain all 22 LT3090 assignments. Finish both regulator-to-stud feeds. Resolve the physical feed and return, including the effect of connector and wire resistances, before bridging the fan group. Reconcile the external links from P_J23 to E_J11 and P_J24 to E_J10 with the consolidated schematic. The [P03 requirements](../../../electronics/power_distribution/p03/README.md) limit each local feed to 1 mΩ and each installed link to 2 mΩ. The J2 and J3 5 V pins are for probing. The monitor dividers, interlocks, disconnect logic, fan watchdog timing, switch loop, thermal interfaces and enclosure fit also require work.

### Ground returns and fan supply

[TBP18](../../../fabrication/WORKLOG.md#u20-local-placementrouting-and-internal-port-retirement--tbp18) retired P_J20, P_J21 and P_J106. The [fan sheet](F_fan_power_health.kicad_sch) still names the retired J21 in its RAW5 operating note. The [return check](returns.json) verifies common ground between F_J201 pin 2, both source output capacitor returns P_C206 and P_C254, and studs E_J7 and E_J8. It also checks that the two fan switches and the NF supply switch share the input from F_J201 pin 1. The XY distance from P_J23 to that pin is 192.57 mm. This distance alone does not define a cable assembly. Confirm input voltage during startup and simultaneous loads, measure return drop and ground offsets, and update the harness and mechanical drawings. No return-bar or harness qualification is implied.

### Installed links

| Studs | Wire | Center separation | Maximum wire length | Length above straight span |
|---|---|---:|---:|---:|
| P_J23 to E_J11 | Alpha 3080, AWG 12 | 83.00 mm | 110 mm | 27.00 mm |
| P_J24 to E_J10 | Alpha 3081, AWG 10 | 148.57 mm | 190 mm | 41.43 mm |

The center separation is a lower bound. Confirm bends, termination space, insulation and strain relief against the enclosure. Measure each installed link using four wires, including solder joints, bolted joints, crimps and wire in the measured path.

### Existing digital feed

P_L20 pin 2 already reaches E_J11 through a front trace, two vias near X 176 mm, the In4.Cu fill and two vias near X 128 mm. P_J23 remains separate with the P_J3 probe. The [digital path check](digital.json) estimates **1.456 mΩ for the In4.Cu section alone** at 20 °C with 70 µm copper. Square grid pitches of 0.150, 0.100 and 0.075 mm give 1.466, 1.456 and 1.456 mΩ. The model uses ideal via terminals, excludes the outer traces and barrels, and leaves the branch loads open. Assess current division before fitting a parallel link.

For scale, straight 85 µm copper strips spanning the actual center distances would need widths of 6.14 mm from P_L20 pin 2 to P_J23 and 5.78 mm from P_U22 pin 10 to P_J24 to reach 1 mΩ at 20 °C. These are separate local feed calculations. They omit necks, vias, spreading resistance, heating and manufacturing tolerances. P_U22 pin 10, P_J24 and E_J10 still belong to three separate groups.

### Space for local feeds

The [clearance survey](corridors.json) estimates the widest constant-width path between the facing X limits of the pads in each local window. Values are in mm. Zero indicates no detected span at this resolution.

| Feed | F | In2 | In3 | In4 | In5 | B |
|---|---:|---:|---:|---:|---:|---:|
| Digital | 0.10 | 0.56 | 0.00 | 0.00 | 0.00 | 0.25 |
| Analog | 0.00 | 0.27 | 0.00 | 0.00 | 0.00 | 0.00 |

The digital window spans X 173–211, Y 109–125.5 mm. The analog window spans X 198–236, Y 130–149 mm. The test keeps a 0.20 mm margin around other copper and track keepouts and excludes both reference layers. It allows free choice of Y at both ends and ignores same-net holes and terminal access. These widths are far below those for the straight uniform strips above. Evaluate broader pours on several layers, via arrays, or changes to regulator and stud placement. The screen cannot establish the resistance of a variable-width or parallel path.

## Board spacing

The [two-board check](pair.json) compares both KiCad profiles and the placed component courtyards in shared XY coordinates. The nearest board edges are 1.60 mm apart at the step near X = 288 mm. The closest front courtyards are M_C17 and A_C122 at 3.91 mm. The closest back courtyards are P_D103 and A_H4 at 5.85 mm. This excludes the missing A_U201 package, Z heights, harnesses, standoffs, tolerances and enclosure. Repeat after placing the codec.

## Verification

KiCad 10.0.8 [DRC after refill](drc.json) and [DRC after reload](reload.json) agree on the 4 disconnected pad-group pairs. Both report zero other violations, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the isolated GND1 warnings at N_U19 and N_U24 pin 4.

The board retains 605 zones, 1,101 footprints with 1,101 unchanged placements and 3,481 assigned pads. The physical group count fell from 739 to 738 with zero splits. The [replacement record](detours.json) covers 35 changes preserving widths, nets and layers. The comparison checks both ends of each replacement, including the terminals that follow all three moved vias. The [route coordinates](routes.json) identify each branch by net, layer and width. The layout adds 160 further segments and 21 through vias.

All 3,423 [exported drill hits](drill-export.json) match the PCB. None of the 3,217 through-via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The smallest drill-to-opening gap is 0.105 mm. Confirm drill and mask registration with the fabricator.

Run the following from this folder with KiCad 10, its Python bindings, Shapely 2, NumPy and SciPy. The comparison scripts use the saved board and reports. For a new revision, save fresh zone fills, regenerate both DRC reports and repeat the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md).

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-5 .
python ../check_reference.py ../native-routes-5 .
python ../check_supply_planes.py ../native-routes-5 .
python ../check_fill_contacts.py ../native-routes-5 .
python ../check_rail_margins.py ../native-routes-5 .
python ../check_timing_clearance.py .
python ../check_power_ports.py .
python ../check_feed_corridors.py .
python ../check_consolidated_returns.py .
python ../check_digital_path.py .
python ../check_monitor_overlap.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-136/signal_main.kicad_pcb
~~~
