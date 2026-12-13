# Power and protection board — 17 open connections

[Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · Both viewed from above

[KiCad 10 project](power_protection.kicad_pro) · [PCB](power_protection.kicad_pcb) · [Previous layout](../native-routes-26/README.md) · [Open connections by pad group](connectivity.json)

**Engineering review only. Do not fabricate or power this revision.** KiCad reports 17 opens across 13 nets. This pass closed 9 connections across 9 nets. The nine passes have closed 176 connections from the [193-open layout](../native-routes-193/README.md).

## Changes

- N19_START_SAFE connects N_U37 pin 1 to N_U36 pin 11. The [N19_PCLR0 via](n19-pclr0-via.json) moved 1.63 mm.
- N19_PERMIT_CLR_N connects N_U37 pin 11 to N_U1 pin 6. The [N19_PCLR1 via](n19-pclr1-via.json) moved 0.75 mm.
- E28_RUN_AND_SOURCE connects E_U24 pin 12 to E_U27 pin 6. The [TEMP_L_ADC via](temp-l-adc-via.json) moved 0.79 mm.
- N12_CLAMPS_RELEASE_HCS joins N_U33 pin 1 to N_U42 pin 3. The [buffer output via](n12-clamps-release-buffer-mid-via.json) moved 0.06 mm and the [protection reference via](pwr-protect-ref-via.json) moved 2.13 mm.
- E28_SAFE_STAGE connects E_U25 pin 3 to E_U27 pin 12. The [PWR_E28_NOT_FAULT via](pwr-e28-not-fault-via.json) moved 2.14 mm. Its front and back traces are 0.20 mm wide. Its In3.Cu trace is 0.24 mm wide.
- N12_OV_OK connects M_U2 pin 13 to M_R49 pin 1. The [N12_OV_SENSE via](n12-ov-sense-via.json) moved 0.51 mm. The branch to M_U9 pin 13 remains open.
- NBIAS_R_OV_OK connects M_U10 pin 5 to the group containing M_U3 pin 13, M_R71 pin 1 and M_R72 pin 2. The [NBIAS_R_UV_OK via](nbias-r-uv-ok-via.json) moved 1.94 mm. Both 0.21 mm traces follow its new center. The adjacent NBIAS_L_OV_OK junction stays at (32.9, 36.0) mm.
- N19_NOT_COMPLETE connects N_U3 pin 5 to N_U2 pin 3. The [ground via](ground-vias.json) at N_R96.2 moved 0.54 mm. The back trace still leaves the same pad on B.Cu and reaches the through via. Its retained plane contacts are In1.Cu, In6.Cu.
- P03_SOURCES_READY connects P_U23 pin 3 to P_U26 pin 3 on In5.Cu. The [P03_A_ENABLE via](p03-a-enable-via.json) moved 2.18 mm and the [P03_MON_REF via](p03-mon-ref-via.json) moved 0.63 mm. Check the bypass path and enable pin routing on P_U23. P_U20 pin 3 and P_R246 pin 2 remain separate.

All ten signal vias retain their identities, nets, land diameters and 0.30 mm drills. The buffer output and protection reference use 0.65 mm lands. The other eight use 0.60 mm lands. No footprints moved. Review the protection reference and temperature sense paths for coupling. Check the long N19_START_SAFE, N19_NOT_COMPLETE and NBIAS_R_OV_OK runs for propagation delay, edge quality and noise pickup.

## Timing capacitor placement

The [thermal projection](thermal.json) rotates the standalone P03 U20 contact rectangle with P_U20. The resulting bounds are X 173.50–181.50 mm and Y 131.50–141.50 mm. N_C95 clears this area by 0.28 mm. Four inherited back courtyards overlap the projection, including P_C204, P_R114, P_R202 and P_R203. Reconcile the contact footprint and pad thickness with the enclosure before accepting these placements.

## New traces and return paths

| Net | Length (mm) | Vias | Screened (mm) | Over ground gaps (mm) |
|---|---:|---:|---:|---:|
| E28_RUN_AND_SOURCE | 59.40 | 5 | 28.38 | 3.68 |
| E28_SAFE_STAGE | 96.24 | 6 | 40.72 | 14.24 |
| N12_OV_OK | 56.13 | 5 | 56.13 | 15.49 |
| NBIAS_R_OV_OK | 264.11 | 13 | 46.06 | 7.16 |
| N12_CLAMPS_RELEASE_HCS | 115.04 | 9 | 28.93 | 3.11 |
| N19_NOT_COMPLETE | 292.37 | 11 | 82.43 | 20.27 |
| N19_PERMIT_CLR_N | 108.45 | 9 | 78.83 | 6.19 |
| N19_START_SAFE | 245.61 | 14 | 144.29 | 27.73 |
| P03_SOURCES_READY | 32.97 | 2 | 32.97 | 18.27 |

The [ground survey](reference.json) samples added tracks adjacent to In1.Cu or In6.Cu at intervals of 0.10 mm or less. Of 538.75 mm screened, 116.14 mm lack ground immediately above or below. Another 731.58 mm on In3 and In4 are outside this screen. Replacement traces cross 54.83 mm of gaps. Previously routed copper lost 1.19 mm of sampled ground coverage on N19_PCLR0, PWR_PROTECT_REF. Check the reference distribution, switching noise, delay and coupling on the long runs.

The most exposed new run by proportion is P03_SOURCES_READY. Of its 32.97 mm on In5.Cu, 18.27 mm cross gaps in In6.Cu. Review the return path and coupling to the regulator before relying on this signal. N19_START_SAFE has 27.73 mm over gaps. Check the protection reference near (304.29, 155.05) mm on In5.Cu and N19_PCLR0 near (185.30, 178.65) mm on F.Cu, where previously routed copper lost ground coverage.

## Remaining connections

| Circuit | Nets | Opens |
|---|---:|---:|
| Rail monitors | 6 | 7 |
| Shared across sheets | 2 | 4 |
| Rail disconnect | 3 | 3 |
| Power supply | 1 | 2 |
| Negative startup and protection | 1 | 1 |

Each dot separates physically disconnected groups on the same net. Commas group pads that already share copper. Large groups show representative pads. See the [full pad lists](connectivity.json) before choosing tie points.

| Net | Opens | Disconnected pad groups |
|---|---:|---|
| E28_FAULT_ANY | 1 | E_U23.11 · E_U25.10 |
| N12_MCAP2_LIMIT | 1 | E_C15.1 · E_R31.2 |
| NF_VALID_LOGIC | 1 | E_U25.5 · E_U35.2 |
| 5V_DIG_OV_OK | 1 | M_R100.1, M_U10.13 · M_R101.2, M_U4.13 |
| 5V_DIG_UV_OK | 1 | M_U10.12 · M_R93.1, M_R94.2, M_U4.14 |
| N12_OV_OK | 1 | M_U9.13 · M_R49.1, M_R50.2, M_U2.13 |
| N12_OV_REF | 2 | M_R49.2 · M_U2.11 · M_C16.1, M_R48.2 |
| V5_REG_OV_OK | 1 | M_U10.10 · M_R86.1, M_R87.2, M_U4.1 |
| V5_REG_UV_SENSE | 1 | M_C25.1, M_R75.1 · M_R74.2, M_R78.2, M_U4.5 |
| N19_CLAMPS_RELEASE_HCS | 1 | N_U32.1 · N_U38.8 |
| P03_SOURCES_READY | 2 | P_R246.2 · P_U20.3 · P_U23.3, P_U26.3 |
| PWR_5V_DIG_SRC | 2 | P_J23.1, P_J3.1 · F_C302.1 (+30 more) · P_L20.2, E_J11.1 (+30 more) |
| PWR_V5_REG_SRC | 2 | P_J24.1 · P_U22.10 (+5 more) · E_J10.1 (+12 more) |

Remaining work includes the rail monitor thresholds, P03_SOURCES_READY, disconnect logic and negative startup interlocks. The [DRC report](drc.json) identifies the endpoints and their board coordinates.

## Supply copper

The [rail margin comparison](rails.json) checks pairs of common via and pad centers on PWR_P19, PWR_N12_SOURCE and PWR_N19_SOURCE. No pair separated on the actual fills. All probe pairs connected in the parent at the tested offsets remained connected at those offsets. Offsets shrink the fill equally on both sides. PWR_P19 on In2.Cu lost 0.67 mm². PWR_P19 on In4.Cu lost 19.23 mm². PWR_N12_SOURCE on B.Cu lost 16.60 mm². PWR_N19_SOURCE on In3.Cu lost 0.75 mm². Measure voltage drop and temperature rise under load at the affected branches.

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

KiCad 10.0.8 [DRC after refill](drc.json) and [DRC after reload](reload.json) agree on the 17 disconnected pad-group pairs. Both report zero other violations, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the isolated GND1 warnings at N_U19 and N_U24 pin 4.

The board retains 605 zones, 1,101 footprints with 1,101 unchanged placements and 3,481 assigned pads. The physical group count fell from 760 to 751 with zero splits. The [replacement record](detours.json) covers 106 changes preserving widths, nets and layers. The comparison checks both ends of each replacement and the 21 trace ends at the ten relocated signal vias. The [route coordinates](routes.json) identify each branch by net, layer and width. The layout adds 594 further segments and 74 through vias.

All 3,278 [exported drill hits](drill-export.json) match the PCB. None of the 3,072 through-via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The smallest drill-to-opening gap is 0.105 mm. Confirm drill and mask registration with the fabricator.

Run the following from this folder with KiCad 10, its Python bindings, Shapely 2, NumPy and SciPy. The comparison scripts use the saved board and reports. For a new revision, save fresh zone fills, regenerate both DRC reports and repeat the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md).

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-26 .
python ../check_reference.py ../native-routes-26 .
python ../check_supply_planes.py ../native-routes-26 .
python ../check_fill_contacts.py ../native-routes-26 .
python ../check_rail_margins.py ../native-routes-26 .
python ../check_timing_clearance.py .
python ../check_power_ports.py .
python ../check_digital_path.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-136/signal_main.kicad_pcb
~~~
