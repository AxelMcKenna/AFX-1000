# Power and protection board — 11 open connections

[Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · Both viewed from above

[KiCad 10 project](power_protection.kicad_pro) · [PCB](power_protection.kicad_pcb) · [Previous layout](../native-routes-17/README.md) · [Open connections by pad group](connectivity.json)

**Engineering review only. Do not fabricate or power this revision.** KiCad reports 11 opens across 8 nets. This pass closed 6 connections across 5 nets. The ten passes have closed 182 connections from the [193-open layout](../native-routes-193/README.md).

## Changes

- P03_SOURCES_READY now connects pin 3 of P_U20, P_U23 and P_U26 with P_R246 pin 2. The [mode via](p03-d-mode-via.json) moved 0.047 mm. The feedback trace still meets the center of P_R201. Review coupling from the switch node into the mode, feedback and source-ready traces.
- NF_VALID_LOGIC connects E_U25 pin 5 to E_U35 pin 2. The [timeout via](e28-timeout-raw-via.json) moved 0.057 mm.
- E28_FAULT_ANY connects E_U25 pin 10 to E_U23 pin 11. The [positive output ready via](pos-output-ready-via.json) moved 0.695 mm.
- N12_OV_OK joins M_U9 pin 13 to the M_U2 pin 13 and M_R49 pin 1 group. The [positive overvoltage via](p12-ov-ok-via.json) moved 0.202 mm. The 0.21 mm front trace and the 0.20 mm and 0.21 mm back traces meet at the new center. The new monitor branch follows the C-shaped board for 436.6 mm with 30 vias. Check the pull-up, capacitive loading, switching threshold and noise margin at M_U9. Check the spacing to the adjacent monitor and supply runs near X 29–33 mm and Y 32 mm.

Each relocated via retains its identity, net, 0.60 mm land and 0.30 mm drill. The mode and rail disconnect vias each carry two 0.20 mm traces. The [MCAP lead changes](mcap.json) account for five removed segments and the three new runs below.

## −12 V transient sensing

E_C15 is now on the back at (116.02, 131.00) mm beside E_U4. E_R31 is on the back at (118.91, 129.00) mm. Both use the original 0805 packages. The 15 kΩ resistor and 10 pF capacitor previously had a 56 mm gap between their unconnected pads. They now share a 2.89 mm trace on B.Cu. The capacitor reaches pin 6 of E_U4 through one via and 3.36 mm of trace. The resistor connects to the −12 V drain copper at E_Q8 through two vias and 7.08 mm of trace.

Check the transient response of both MCAP paths, including parasitic capacitance, current limiting and the effect of switching edges on REF_2V5, N12_OV_SENSE and the gate drive. The other MCAP branch retains its existing component locations. The E_C15 courtyard is 0.145 mm from the E_U4 copper keepout in projection. Verify the backside clearance to the enclosure and heat sources.

## Copper fills

The +19 V front pour extends across the constriction beside the relocated POS_OUTPUT_READY via. Its outline grew by 2.67 mm² near (49, 155) mm. The In5.Cu ground pour near (16, 52) mm now reaches the through-hole ground pad at M_J3 pin 1 (15, 52.5) mm. Its outline shrank from 5.10 to 3.63 mm² to avoid isolated copper beside the −12 V monitor run. The number of zones is unchanged.

## Timing capacitor placement

The [thermal projection](thermal.json) rotates the standalone P03 U20 contact rectangle with P_U20. The resulting bounds are X 173.50–181.50 mm and Y 131.50–141.50 mm. N_C95 clears this area by 0.28 mm. Four inherited back courtyards overlap the projection, including P_C204, P_R114, P_R202 and P_R203. Reconcile the contact footprint and pad thickness with the enclosure before accepting these placements.

## New traces and return paths

| Net | Length (mm) | Vias | Screened (mm) | Over ground gaps (mm) |
|---|---:|---:|---:|---:|
| E28_FAULT_ANY | 147.09 | 10 | 99.94 | 68.55 |
| N12_MCAP2 | 3.36 | 1 | 3.36 | 0.99 |
| N12_MCAP2_LIMIT | 2.89 | 0 | 2.89 | 0.00 |
| NF_VALID_LOGIC | 157.88 | 6 | 70.50 | 25.01 |
| N12_OV_OK | 436.62 | 30 | 290.25 | 26.17 |
| P03_SOURCES_READY | 232.45 | 11 | 128.63 | 20.07 |
| PWR_N12 | 7.08 | 2 | 7.08 | 1.96 |

The [ground survey](reference.json) samples added tracks adjacent to In1.Cu or In6.Cu at intervals of 0.10 mm or less. Of 602.66 mm screened, 142.75 mm lack ground immediately above or below. Another 384.71 mm on In3 and In4 are outside this screen. Replacement traces cross 23.16 mm of gaps. Previously routed copper lost 0.10 mm of sampled ground coverage on E28_RUN_AND_SOURCE. Check the reference distribution, switching noise, delay and coupling on the long runs.

E28_FAULT_ANY crosses the most ground gaps. Its screened sections have 68.55 mm over gaps out of 99.94 mm. Check this fault path and the reference for E28_RUN_AND_SOURCE on B.Cu near (70.59, 158.21) mm. The latter lost about 0.10 mm of coverage. Prioritize the +19 V distribution on In4.Cu, which lost 35.03 mm² of fill. The front layer gained 0.72 mm², but this does not establish equivalent current capacity.

The new P03_SOURCES_READY branches span the three converters. Review the path back to the source at every layer change, especially where the route crosses ground gaps. The survey covers only this pass. See the [earlier branch](../native-routes-17/README.md) for the P_U23 to P_U26 section.

## Remaining connections

| Circuit | Nets | Opens |
|---|---:|---:|
| Rail monitors | 5 | 6 |
| Shared across sheets | 2 | 4 |
| Negative startup and protection | 1 | 1 |

Each dot separates physically disconnected groups on the same net. Commas group pads that already share copper. Large groups show representative pads. See the [full pad lists](connectivity.json) before choosing tie points.

| Net | Opens | Disconnected pad groups |
|---|---:|---|
| 5V_DIG_OV_OK | 1 | M_R100.1, M_U10.13 · M_R101.2, M_U4.13 |
| 5V_DIG_UV_OK | 1 | M_U10.12 · M_R93.1, M_R94.2, M_U4.14 |
| N12_OV_REF | 2 | M_R49.2 · M_U2.11 · M_C16.1, M_R48.2 |
| V5_REG_OV_OK | 1 | M_U10.10 · M_R86.1, M_R87.2, M_U4.1 |
| V5_REG_UV_SENSE | 1 | M_C25.1, M_R75.1 · M_R74.2, M_R78.2, M_U4.5 |
| N19_CLAMPS_RELEASE_HCS | 1 | N_U32.1 · N_U38.8 |
| PWR_5V_DIG_SRC | 2 | P_J23.1, P_J3.1 · F_C302.1 (+30 more) · P_L20.2, E_J11.1 (+30 more) |
| PWR_V5_REG_SRC | 2 | P_J24.1 · P_U22.10 (+5 more) · E_J10.1 (+12 more) |

Remaining work includes rail monitoring and the −19 V clamp release. The [DRC report](drc.json) identifies the endpoints and their board coordinates.

## Supply copper

The [rail margin comparison](rails.json) checks pairs of common via and pad centers on PWR_P19, PWR_N12_SOURCE and PWR_N19_SOURCE. No pair separated on the actual fills. All probe pairs connected in the parent at the tested offsets remained connected at those offsets. Offsets shrink the fill equally on both sides. PWR_P19 on In3.Cu lost 1.54 mm². PWR_P19 on In4.Cu lost 35.03 mm². PWR_P19 on In5.Cu lost 8.08 mm². Measure voltage drop and temperature rise under load at the affected branches.

The [fill comparison](contacts.json) checked 624 common contacts across 45 non-ground net and layer pairs. No checked contact disappeared or separated from its original group. The B.Cu digital output fill between E_J4 and E_C24 retains a path at 0.20 mm inward offset and separates at 0.25 mm in both layouts. The [input and digital source probes](planes.json) also retain their previous results. These are geometric checks. Verify voltage drop and thermal limits under load.

The [power ports](ports.json) retain all 22 LT3090 assignments. Finish both regulator-to-stud feeds and the digital fan branch. Reconcile the external links from P_J23 to E_J11 and P_J24 to E_J10 with the consolidated schematic. The [P03 requirements](../../../electronics/power_distribution/p03/README.md) limit each local feed to 1 mΩ and each installed link to 2 mΩ. The J2 and J3 5 V pins are for probing. The monitor dividers, interlocks, disconnect logic, fan watchdog timing, switch loop, thermal interfaces and enclosure fit also require work.

### Installed links

| Studs | Wire | Center separation | Maximum wire length | Length above straight span |
|---|---|---:|---:|---:|
| P_J23 to E_J11 | Alpha 3080, AWG 12 | 83.00 mm | 110 mm | 27.00 mm |
| P_J24 to E_J10 | Alpha 3081, AWG 10 | 148.57 mm | 190 mm | 41.43 mm |

The center separation is a lower bound. Confirm bends, termination space, insulation and strain relief against the enclosure. Measure each installed link using four wires, including solder joints, bolted joints, crimps and wire in the measured path.

### Existing digital feed

P_L20 pin 2 already reaches E_J11 through a front trace, two vias near X 176 mm, the In4.Cu fill and two vias near X 128 mm. P_J23 remains separate with the P_J3 probe. The [digital path check](digital.json) estimates **1.457 mΩ for the In4.Cu section alone** at 20 °C with 70 µm copper. Square grid pitches of 0.150, 0.100 and 0.075 mm give 1.466, 1.458 and 1.457 mΩ. The model uses ideal via terminals, excludes the outer traces and barrels, and leaves the branch loads open. Assess current division before fitting a parallel link.

For scale, straight 85 µm copper strips spanning the actual center distances would need widths of 6.14 mm from P_L20 pin 2 to P_J23 and 5.78 mm from P_U22 pin 10 to P_J24 to reach 1 mΩ at 20 °C. These are separate local feed calculations. They omit necks, vias, spreading resistance, heating and manufacturing tolerances. P_U22 pin 10, P_J24 and E_J10 still belong to three separate groups.

## Board spacing

The [two-board check](pair.json) compares both KiCad profiles and the placed component courtyards in shared XY coordinates. The nearest board edges are 1.60 mm apart at the step near X = 288 mm. The closest front courtyards are M_C17 and A_C122 at 3.91 mm. The closest back courtyards are P_D103 and A_H4 at 5.85 mm. This excludes the missing A_U201 package, Z heights, harnesses, standoffs, tolerances and enclosure. Repeat after placing the codec.

## Verification

KiCad 10.0.8 [DRC after refill](drc.json) and [DRC after reload](reload.json) agree on the 11 disconnected pad-group pairs. Both report zero other violations, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the isolated GND1 warnings at N_U19 and N_U24 pin 4.

The board retains 605 zones, 1,101 footprints with 1,099 unchanged placements and 3,481 assigned pads. The physical group count fell from 751 to 745 with zero splits. The [replacement record](detours.json) covers 50 changes preserving widths, nets and layers. The comparison checks both ends of each replacement and the 9 trace ends at the relocated vias. The [route coordinates](routes.json) identify each branch by net, layer and width. The layout adds 458 further segments and 60 through vias.

All 3,338 [exported drill hits](drill-export.json) match the PCB. None of the 3,132 through-via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The smallest drill-to-opening gap is 0.105 mm. Confirm drill and mask registration with the fabricator.

Run the following from this folder with KiCad 10, its Python bindings, Shapely 2, NumPy and SciPy. The comparison scripts use the saved board and reports. For a new revision, save fresh zone fills, regenerate both DRC reports and repeat the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md).

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-17 .
python ../check_reference.py ../native-routes-17 .
python ../check_supply_planes.py ../native-routes-17 .
python ../check_fill_contacts.py ../native-routes-17 .
python ../check_rail_margins.py ../native-routes-17 .
python ../check_timing_clearance.py .
python ../check_power_ports.py .
python ../check_digital_path.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-136/signal_main.kicad_pcb
~~~
