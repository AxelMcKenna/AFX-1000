# Power and protection board — 103 open connections

[KiCad project](power_protection.kicad_pro) · [Board](power_protection.kicad_pcb) · [Previous layout](../native-routes-193/README.md)

**Engineering checkpoint. Do not fabricate or power this revision.** There are 103 open connections across 80 nets. The native [DRC report](drc.json) gives both endpoints and coordinates for each remaining connection.

## Copper changes

Routing closes 90 connections across 66 nets. The 3,253 new segments and 349 through vias preserve the 14,637 parent tracks and vias and all 1,101 footprint placements. The design retains the previous schematics, stack and rules. The [physical connectivity comparison](connectivity.json) lists the disconnected pad groups and the new copper length, widths, layers and via counts by net.

- E_U16 and E_U17 now reach digital output stud E_J4. Each output has its own 0.60 mm through via with a 0.30 mm drill. The front escapes are 0.36 and 0.60 mm wide, with 1 mm runs to the stud on B.Cu and In5.Cu. A 0.20 mm sense branch now connects M_J1 pin 1 to the digital output group. Its 537 mm run around the cutout needs pickup and threshold checks. Keep load current off the monitor branch. Check the parallel branches for current sharing, startup, heating and fault behavior under the [2.4 A digital load target](../../../electronics/power_distribution/p03/README.md).
- New copper connects the two isolated supply inputs and returns to the module circuit. A 0.65 mm branch now connects the protected input supply to G_U1. The 6 V preregulator output reaches the existing P_U22 input group through a 1.40 mm run. Verify voltage drop through the narrower existing escapes under load. The 12 V and 19 V paths have additional joins, including the negative 19 V output to the bulk capacitor and output header. Positive and negative distribution remains incomplete.
- A 0.50 mm front trace connects I_J3 pin 3 to the nearby AGND via. The new control and sense routes include startup, reset, protection and monitor connections. The C-shaped outline makes several runs long. PWR_POWER_RUN adds 585.23 mm, PWR_SWITCH_SUPPLY adds 546.11 mm across two joins, and 5V_DIG_OV_SENSE adds 438.08 mm with nine vias. Review noise pickup, gate loops, reference continuity and threshold behavior before accepting the placements. The connectivity check does not establish signal integrity or current capacity.

## Ground coverage

The [reference survey](reference.json) samples non-ground track centerlines at intervals of 0.10 mm or less. It checks the saved PWR_AGND fills on In1.Cu for F.Cu and In2.Cu, and on In6.Cu for B.Cu and In5.Cu. Approximately **1,590.2 mm of 4,981.9 mm** of new traces on these four layers lack ground fill at the sampled position. The survey leaves 6,811.3 mm on In3.Cu and In4.Cu unassessed.

Existing tracks lost about 6.81 mm of coverage in total. The largest reductions are N12_OV_SENSE (1.72 mm), N19_PERMIT_D (1.18 mm), NBIAS_L_OV_OK (1.08 mm). The report identifies the affected nets, coordinates and track UUIDs. Review these gaps and the long monitor and startup routes before accepting the layout. This geometric check excludes pads, barrels and other return copper and cannot establish return impedance.

## Remaining work by component

The following components have the most pins still disconnected from every other pad on their net. Check the space for pin escapes and nearby bypass parts here first. The [pad group inventory](connectivity.json) also includes partially joined nets.

| Component | Isolated pads | Pin and net |
|---|---:|---|
| E_U24 | 5 | 2 DIG_SOURCE_OK_SCHMITT, 4 ANA_OUTPUT_OK_SCHMITT, 5 DIG_OUTPUT_OK_SCHMITT, 10 OK_ALL_OV, 12 E28_RUN_AND_SOURCE |
| M_U10 | 5 | 1 NBIAS_L_UV_OK, 5 NBIAS_R_OV_OK, 10 V5_REG_OV_OK, 12 5V_DIG_UV_OK, 13 5V_DIG_OV_OK |
| N_U47 | 5 | 2 N19_NOT_SAFE, 5 N19_WDO, 10 N12_NOT_READY, 11 N12_READY, 12 N12_NOT_WDO |
| E_U25 | 4 | 3 E28_SAFE_STAGE, 5 NF_VALID_LOGIC, 10 E28_FAULT_ANY, 11 E28_OUT_VALID_ACTIVE |
| N_U3 | 4 | 3 N19_WD_ENABLE, 5 N19_NOT_COMPLETE, 6 N19_NOT_PERMIT, 7 N19_WDO |
| N_U38 | 4 | 2 N19_READY, 3 N19_COMPLETE_CLK, 8 N19_CLAMPS_RELEASE_HCS, 9 N19_PCLR0 |
| E_U39 | 3 | 2 DIG_OUTPUT_OK_SCHMITT, 5 ANA_OUTPUT_OK_SCHMITT, 7 DIG_SOURCE_OK_SCHMITT |
| M_U2 | 3 | 3 PWR_V5_REG, 11 N12_OV_REF, 13 N12_OV_OK |

## Checks

KiCad 10.0.8 refilled all 605 zones. The saved board has 837 physical groups across 3,481 assigned pads, down from 927. No parent group split. The [reload check](reload.json) found the same open pairs when each endpoint was matched to its connected pads. DRC reported zero violations apart from the 103 opens, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the GND1 warnings at N_U19 and N_U24 pin 4 on isolated references.

All 2,784 [exported drills](drill-export.json) match native holes. None of the 2,578 via drills intersects a [surface-mount land](lands.json) or a [plotted mask or paste opening](openings.json). The smallest drill-to-opening distance is 0.105 mm. Registration and assembly tolerances remain subject to the fabricator's review.

From this directory, run the following with KiCad 10, its Python bindings and Shapely 2 with NumPy. The DRC command leaves the source file unchanged. The comparison script reads the included drc.json and reload.json. Regenerate both when revising the design, using the second DRC run without refill on the saved board. The [assembly review tools](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) reproduce the plotted checks.

```sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-193 .
python ../check_reference.py ../native-routes-193 .
```

The regulator-to-stud feeds, regulated 5 V distribution, converter switching loop, negative-rail interlocks, monitor dividers and fan watchdog still require routing. Recheck the return planes and thermal interface after further copper and placement changes. Seven backside courtyards intersected the thermal area in the parent review. The housing capture and manufacturing package have not been requalified.

The [P03 supply requirements](../../../electronics/power_distribution/p03/README.md) reserve the 5 V header pins for probing. Keep operating current on the stud paths and verify the separate 1 mΩ regulator-to-stud and 2 mΩ installed-link limits. The consolidated layout still needs a decision on how to represent external links in native connectivity.
