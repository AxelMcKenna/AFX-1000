# Power and protection board — 53 open connections

[Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · Both viewed from above

[KiCad 10 project](power_protection.kicad_pro) · [PCB](power_protection.kicad_pcb) · [Previous layout](../native-routes-73/README.md) · [Open connections by pad group](connectivity.json)

**Engineering review only. Do not fabricate or power this revision.** KiCad reports 53 opens across 43 nets. This pass closed 20 connections across 17 nets. The four passes have closed 140 connections from the [193-open layout](../native-routes-193/README.md).

## Changes

- The −12 V feed now joins E_Q7 pin 3, E_J1 pin 5 and the N_C41 capacitor bank on PWR_N12_POST_NF. The 0.38 mm branches share their first via.
- Three 0.20 mm branches join M_U2, the M_U6 group and E_R129 to PWR_V5_REG. Treat these as low-current monitor connections. The upstream 5 V feeds still require separate high-current paths.
- HEARTBEAT_FAST now connects F_U4 pin 6 to F_U16 pin 4 over 42.58 mm with 3 vias. The [3.3 V supply via](fan-via.json) moved 0.55 mm. Two 0.40 mm front traces meet the new via center. A 0.40 mm back trace connects it to the original three branches. Check fan watchdog timing and its FAULT_CLK neighbor.
- RAW_CLEAR_N connects F_U10 pin 2 to the F_R10 and F_U9 group. The 79.43 mm route uses four vias. The 1.20 mm fan supply detour adds 0.031 mm of length. Review pickup on FAN_R_TACH and E28_OUT_VALID_ACTIVE after the local changes. Of 59.33 mm of screened RAW_CLEAR_N trace, 29.79 mm cross gaps in the adjacent ground fill.
- The startup, monitor and disconnect changes include both ramp signals, N19_COMPLETE_CLK, P12_ALLOW and E28_DIG_SRC_SENSE. PWR_PROTECT_REF still needs N_R46 pin 1. Two trial paths for E28_FAULT_ANY isolated ground copper on In4.Cu and were discarded.

## Remaining connections

| Circuit | Nets | Opens |
|---|---:|---:|
| Negative startup and protection | 19 | 21 |
| Rail monitors | 9 | 12 |
| Rail disconnect | 9 | 9 |
| Shared across sheets | 5 | 8 |
| Power supply | 1 | 3 |

The largest remaining group is negative startup and protection. Prioritize the N19_WDO branches, timing capacitor placement at the supervisors, and pad access at N_U3 and N_U47. The rail disconnect stage still needs the three Schmitt trigger outputs at E_U24. Preserve the two reference layers during routing. The [DRC report](drc.json) identifies the endpoints and their board coordinates.

## Electrical review

The [−12 V trace calculation](negative.json) uses the project’s 151 mA load as an example on one branch at a time. It assumes uniform copper and conductor temperature. Confirm the actual eight-layer stackup and current split. These figures exclude via barrels, lands, existing tracks and return paths.

| From E_Q7 pin 3 | New trace length | Vias on path | Drop at 20 °C, 35 µm | Drop at 20 °C, 70 µm |
|---|---:|---:|---:|---:|
| E_J1 pin 5 | 91.97 mm | 6 | 18.0 mV | 9.0 mV |
| N_C41 pin 2 | 119.56 mm | 7 | 23.4 mV | 11.7 mV |

Review the long control and sense runs for noise, coupling, edge timing and return current. N19_NOT_PERMIT runs 316.64 mm, N19_COMPLETE runs 289.74 mm and E28_DIG_SRC_SENSE runs 256.14 mm. The [ground survey](reference.json) samples at intervals of 0.10 mm or less. Of 1370.28 mm of added non-ground trace on layers next to In1 or In6, 240.18 mm lack ground directly below or above. The other 793.67 mm on In3 and In4 have no adjacent layer in this screen. The replacement paths have 9.60 mm over gaps. Unchanged tracks lost 1.06 mm of sampled coverage on V3V3. Review the fan supply via clearance in the adjacent ground planes. E28_DIG_SRC_SENSE alone runs over 74.38 mm of gaps.

The [fill comparison](contacts.json) checked 616 common contacts across 45 non-ground net and layer pairs. No checked contact disappeared or separated from its original group. The B.Cu digital output fill between E_J4 and E_C24 retains a path at 0.20 mm inward offset and separates at 0.25 mm in both layouts. The [input and digital source probes](planes.json) also retain their previous results. These are geometric checks. Verify voltage drop and thermal limits under load.

The [power ports](ports.json) retain all 22 LT3090 assignments. Finish both regulator-to-stud feeds and the digital fan branch. Reconcile the external links from P_J23 to E_J11 and P_J24 to E_J10 with the consolidated schematic. The [P03 requirements](../../../electronics/power_distribution/p03/README.md) limit each local feed to 1 mΩ and each installed link to 2 mΩ. The J2 and J3 5 V pins are for probing. The monitor dividers, interlocks, disconnect logic, fan watchdog timing, switch loop, thermal interfaces and enclosure fit also require work.

The physical groups show an existing connection from P_L20 pin 2 to E_J11, while P_J23 is separate with P_J3 pin 1. Identify the current carried by that existing path before adding the installed link. On the analog side P_U22 pin 10, P_J24 and E_J10 are three separate groups. A narrow sense trace cannot qualify either supply path.

## Board spacing

The [two-board check](pair.json) compares both KiCad profiles and the placed component courtyards in shared XY coordinates. The nearest board edges are 1.60 mm apart at the step near X = 288 mm. The closest front courtyards are M_C17 and A_C122 at 3.91 mm. The closest back courtyards are P_D103 and A_H4 at 5.85 mm. This excludes the missing A_U201 package, Z heights, harnesses, standoffs, tolerances and enclosure. Repeat after placing the codec.

## Verification

KiCad 10.0.8 [DRC after refill](drc.json) and [DRC after reload](reload.json) agree on the 53 disconnected pad-group pairs. Both report zero other violations, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the isolated GND1 warnings at N_U19 and N_U24 pin 4.

The board retains 605 zones, 1,101 placements and 3,481 assigned pads. The physical group count fell from 807 to 787 with zero splits. The [replacement record](detours.json) covers 36 changes preserving endpoints, widths, nets and layers. The layout adds 881 further segments and 116 through vias.

All 3,061 [exported drill hits](drill-export.json) match the PCB. None of the 2,855 through-via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The smallest drill-to-opening gap is 0.105 mm. Confirm drill and mask registration with the fabricator.

Run the following from this folder with KiCad 10, its Python bindings, Shapely 2 and NumPy. The comparison scripts use the saved board and reports. For a new revision, save fresh zone fills, regenerate both DRC reports and repeat the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md).

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-73 .
python ../check_reference.py ../native-routes-73 .
python ../check_supply_planes.py ../native-routes-73 .
python ../check_fill_contacts.py ../native-routes-73 .
python ../check_negative_feed.py ../native-routes-73 .
python ../check_power_ports.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-136/signal_main.kicad_pcb
~~~
