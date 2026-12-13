# Power and protection board — 74 open connections

[KiCad project](power_protection.kicad_pro) · [Board](power_protection.kicad_pcb) · [Previous layout](../native-routes-103/README.md) · [Open connections](drc.json)

**Engineering review only. Do not fabricate or power this revision.** KiCad reports 74 open connections on 58 nets. The [connectivity report](connectivity.json) lists the separate pad groups, new trace lengths, widths, layers and via counts by net.

## Routing changes

The latest pass closes 29 connections across 25 nets, bringing the total to 119 since the [193-open layout](../native-routes-193/README.md). It adds 1,423 joining segments and 161 through vias. To make space and restore an input plane, 51 [recorded detours](detours.json) replace 59 existing segments with 256. Each detour retains its net, layer, width and endpoints. All existing vias, 1,101 footprint placements and 3,481 assigned pad identities are unchanged.

- The positive 12 V source connects P_J2 pin 4 to the E_Q5 group. The new 0.48 mm run spans 167.04 mm with six vias. The negative 19 V post-protection rail connects the E_Q3 group, N_J2 pin 2 and the N_Q1 group over 339.85 mm of 0.48 and 0.65 mm copper with 15 vias. Check drop, fault current and heating along the entire paths, including the existing escapes.
- On the negative 12 V rail, N_Q2 now reaches N_C47, N_C48 and the N_J4 group via 0.38 and 0.40 mm copper. E_J1 pin 5 and the E_Q7 group still require connections. The analog 5 V eFuse outputs now reach E_J3 pin 6 and E_C20. Three PWR_V5_REG connections remain open.
- The new 0.20 mm digital 5 V branch supplies the F_U9 supervisor from the fan circuit. Keep fan load current off this branch. The main feed remains incomplete.
- New control connections include N12_READY and E28_OUT_VALID_ACTIVE. The P12_UV_OK monitor signal runs 314.91 mm with 15 vias. Review pickup, return paths and comparator margins on this and other long sense and control routes.

## Supply and ground planes

The [supply survey](planes.json) compares saved fills between the same existing via centers on each layout. Adjusting the 5 V digital monitor trace near the inside corner added 2.67 mm to the roughly 537 mm branch and restored a continuous DC input path on In3.Cu. On In2.Cu the path narrowed. The table shows the largest tested inward offset of each fill boundary that still leaves both selected via centers connected within that fill.

| Supply | Layer | Previous | Current |
|---|---|---:|---:|
| DC input | In2.Cu | 0.25 mm | 0.20 mm |
| DC input | In3.Cu | Disconnected | 0.25 mm |
| Digital 5 V source, local pair | In4.Cu | 0.30 mm | 0.30 mm |

These geometric checks cover only the indicated via pairs. Current capacity, temperature rise, voltage drop and return impedance remain unverified.

The [ground survey](reference.json) samples centerlines at intervals of 0.10 mm or less. It compares F.Cu and In2.Cu to PWR_AGND on In1.Cu, and B.Cu and In5.Cu to PWR_AGND on In6.Cu. About **252.0 mm of 1,403.6 mm** of new joining traces and **13.0 mm of 447.5 mm** of replacement traces lack ground fill at the sampled positions. Unchanged traces lost about 4.92 mm of coverage. The survey excludes In3.Cu and In4.Cu, including 1,633.8 mm of joining traces and 78.0 mm of detours there. It excludes barrels, pads and alternate return conductors.

## Remaining routing and release checks

- Complete the P_L2 to P_U1 and P_C1 switching connection on RAW_N_SW. Review component placement and loop area before routing. Complete the regulator feeds, fan supply, protection reference, negative-rail interlocks, monitor dividers and fan watchdog.
- Follow the [P03 supply requirements](../../../electronics/power_distribution/p03/README.md). Reserve the 5 V probe headers for measurement. Verify the 1 mΩ regulator-to-stud and 2 mΩ installed-link limits separately. Document how the installed links are represented in the consolidated schematic and PCB.
- Review pin access at E_U24, M_U10, N_U3 and N_U47 first. Each still has four pads isolated from the other pads on its net. Recheck reference continuity, interlock operation, thermal contact, enclosure fit and assembly tolerances after the remaining routing. Seven backside courtyards overlapped the thermal allowance in the prior review.

## Verification

KiCad 10.0.8 refilled 605 zones. The physical pad group count fell from 837 to 808 with no splits. The [reload report](reload.json) matches all 74 open pairs by physical group. DRC found zero other violations, zero schematic differences and no ignored checks. [ERC](erc.json) retains two GND1 warnings on pin 4 of N_U19 and N_U24. Review both isolated references before release.

All 2,945 [exported drills](drill-export.json) match the board. None of the 2,739 via drills intersects a [surface-mount land](lands.json) or a [plotted mask or paste opening](openings.json). The minimum plotted drill-to-opening gap is 0.105 mm. The fabricator still needs to confirm registration tolerances.

Run these commands from this directory with KiCad 10, its Python bindings, Shapely 2 and NumPy. The DRC command leaves the project file unchanged. The comparison reads the saved board and included drc.json and reload.json. For a new revision, regenerate both reports by saving the refilled board and rerunning DRC without refill. See the [assembly review tools](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) for the drill and aperture checks.

```sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-103 .
python ../check_reference.py ../native-routes-103 .
python ../check_supply_planes.py ../native-routes-103 .
```
