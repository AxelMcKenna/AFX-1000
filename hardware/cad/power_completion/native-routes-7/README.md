# Power and protection board — 7 open connections

[Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · Both viewed from above

[KiCad 10 project](power_protection.kicad_pro) · [PCB](power_protection.kicad_pcb) · [Previous layout](../native-routes-8/README.md) · [Open connections by pad group](connectivity.json)

**Engineering review only. Do not fabricate or power this revision.** KiCad reports 7 opens across 5 nets. This pass closed one connection. The thirteen passes have closed 186 connections from the [193-open layout](../native-routes-193/README.md).

## Changes

M_C16 and M_R45 through M_R48 moved together to the back of the lower arm. The −12 V overvoltage reference now reaches the M_U2 pin 11 and M_R49 pin 2 group. The branch from M_R48 pin 2 to the existing via is 19.03 mm long and runs on B.Cu, In5.Cu and In4.Cu. M_R45 pin 1 connects to the 2.5 V reference through a new via. The two ground returns use existing vias. The [divider record](n12-divider.json) lists the seven retired leads, the old 2.5 V via and the replacement connections. The comparison checks package identities, values, pad assignments, coordinates and trace geometry.

This keeps the reference network on the comparator arm. Verify the divider accuracy and temperature gradient under load. Check noise pickup on the reference, especially near the ±12 V traces, and measure overvoltage response through startup and shutdown. Confirm back-side assembly clearance. The original inner-layer reference traces still meet at the retired via position on In5.Cu. All zone outlines are unchanged.

## Timing capacitor placement

The [thermal projection](thermal.json) rotates the standalone P03 U20 contact rectangle with P_U20. The resulting bounds are X 173.50–181.50 mm and Y 131.50–141.50 mm. N_C95 clears this area by 0.28 mm. Four inherited back courtyards overlap the projection, including P_C204, P_R114, P_R202 and P_R203. Reconcile the contact footprint and pad thickness with the enclosure before accepting these placements.

## New traces and return paths

| Net | Length (mm) | Vias | Screened (mm) | Over ground gaps (mm) |
|---|---:|---:|---:|---:|
| N12_OV_REF | 21.29 | 2 | 16.05 | 1.62 |
| N12_OV_REF_BASE | 6.11 | 0 | 6.11 | 0.00 |
| N12_OV_REF_MID | 3.18 | 0 | 3.18 | 0.00 |
| REF_2V5 | 4.24 | 1 | 1.32 | 0.47 |
| PWR_AGND | 4.25 | 0 | 0.00 | 0.00 |

The [ground survey](reference.json) excludes ground traces and samples added tracks adjacent to In1.Cu or In6.Cu at intervals of 0.10 mm or less. Of 26.66 mm screened, 2.09 mm lack ground immediately above or below. Another 8.15 mm on In3 and In4 are outside this screen. Replacement traces cross 4.66 mm of gaps. No sampled points on unchanged tracks lost coverage. Check the reference distribution, switching noise, delay and coupling on the long runs.

The [11-open ground survey](../native-routes-11/reference.json) found 68.55 mm of E28_FAULT_ANY over gaps in the adjacent reference plane. Review that fault path and check the +19 V distribution on In4.Cu, which lost 35.03 mm² in that pass.

## Remaining connections

| Circuit | Nets | Opens |
|---|---:|---:|
| Shared across sheets | 2 | 4 |
| Rail monitors | 3 | 3 |

Each dot separates physically disconnected groups on the same net. Commas group pads that already share copper. Large groups show representative pads. See the [full pad lists](connectivity.json) before choosing tie points.

| Net | Opens | Disconnected pad groups |
|---|---:|---|
| 5V_DIG_OV_OK | 1 | M_R100.1, M_U10.13 · M_R101.2, M_U4.13 |
| 5V_DIG_UV_OK | 1 | M_U10.12 · M_R93.1, M_R94.2, M_U4.14 |
| V5_REG_OV_OK | 1 | M_U10.10 · M_R86.1, M_R87.2, M_U4.1 |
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

KiCad 10.0.8 [DRC after refill](drc.json) and [DRC after reload](reload.json) agree on the 7 disconnected pad-group pairs. Both report zero other violations, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the isolated GND1 warnings at N_U19 and N_U24 pin 4.

The board retains 605 zones, 1,101 footprints with 1,096 unchanged placements and 3,481 assigned pads. The physical group count fell from 742 to 741 with zero splits. The [replacement record](detours.json) covers 6 changes preserving widths, nets and layers. The comparison checks both ends of each replacement. The [route coordinates](routes.json) identify each branch by net, layer and width. The layout adds 29 further segments and three through vias.

All 3,351 [exported drill hits](drill-export.json) match the PCB. None of the 3,145 through-via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The smallest drill-to-opening gap is 0.105 mm. Confirm drill and mask registration with the fabricator.

Run the following from this folder with KiCad 10, its Python bindings, Shapely 2, NumPy and SciPy. The comparison scripts use the saved board and reports. For a new revision, save fresh zone fills, regenerate both DRC reports and repeat the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md).

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-8 .
python ../check_reference.py ../native-routes-8 .
python ../check_supply_planes.py ../native-routes-8 .
python ../check_fill_contacts.py ../native-routes-8 .
python ../check_rail_margins.py ../native-routes-8 .
python ../check_timing_clearance.py .
python ../check_power_ports.py .
python ../check_digital_path.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-136/signal_main.kicad_pcb
~~~
