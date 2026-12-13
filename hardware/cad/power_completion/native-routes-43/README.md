# Power and protection board — 43 open connections

[Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · Both viewed from above

[KiCad 10 project](power_protection.kicad_pro) · [PCB](power_protection.kicad_pcb) · [Previous layout](../native-routes-53/README.md) · [Open connections by pad group](connectivity.json)

**Engineering review only. Do not fabricate or power this revision.** KiCad reports 43 opens across 33 nets. This pass closed 10 connections across 10 nets. The five passes have closed 150 connections from the [193-open layout](../native-routes-193/README.md).

## Changes

- [N_C92 and N_C95](timing-moves.json) moved to the back near N_U52 pin 5 and N_U54 pin 5. The original pad separations from the CT pins were 60.43 mm and 95.42 mm. New trace lengths are 2.26 mm and 3.74 mm. Both ground vias reach In6.Cu. The original 1206 land geometry, net assignments, ground trace widths and via sizes were checked against the previous layout.
- [N_C8](vin-timing.json) moved to the front near N_U21 pin 5. Its timing trace runs 5.59 mm without a via. A 0.25 mm trace ties pad 2 to the existing −19 V source via at (326.7215, 124) mm. A separate 0.65 mm bridge joins the original branches under the old pad. The N19_BIAS_RESET_N path grew by 13.15 mm and passes between the timing capacitor pads. Check reset coupling and the local return loop before release.
- [N_C10](bias-timing.json) moved to the front near N_U20 pin 5. The 10.05 mm timing trace changes layers twice. Its 0.25 mm return meets the source via at (323.25, 132.875) mm. A 0.65 mm bridge replaces the old pad connection. The reset via shifted by 0.58 mm. All three attached tracks retain their opposite endpoints and widths. The PWR_N19_SOURCE row combines the returns and bridges of both capacitors.

- One adjacent [ground via](ground-vias.json) and the [N19_NOT_PERMIT via](permit-via.json) moved. The latter meets 0.20 mm traces on In2.Cu and In3.Cu at its new center. Confirm the timing constants and noise margins under actual startup conditions.
- N_R46 pin 1 now joins PWR_PROTECT_REF. N19_COMPLETE reaches N_U36 pin 4, N12_SAFE reaches N_U43 pin 11 and N19_RUN_HOST5 reaches N_U16 pin 7. DIG_SOURCE_OK_SCHMITT joins E_U24 pin 2 to E_U39 pin 7. E28_SAFE_REQUEST joins E_U12 pin 13 to the E_U27 and E_R140 group.

## Timing capacitor placement

The [thermal projection](thermal.json) rotates the standalone P03 U20 contact rectangle with P_U20. The resulting bounds are X 173.50–181.50 mm and Y 131.50–141.50 mm. N_C95 clears this area by 0.28 mm. Four inherited back courtyards overlap the projection, including P_C204, P_R114, P_R202 and P_R203. Reconcile the contact footprint and pad thickness with the enclosure before accepting these placements.

## New traces and return paths

| Net | Length (mm) | Vias | Screened (mm) | Over ground gaps (mm) |
|---|---:|---:|---:|---:|
| DIG_SOURCE_OK_SCHMITT | 87.02 | 4 | 35.22 | 4.08 |
| E28_SAFE_REQUEST | 138.88 | 8 | 84.21 | 6.04 |
| N12_SAFE | 114.64 | 6 | 34.97 | 3.02 |
| N12_START_CT | 3.74 | 1 | 3.74 | 1.07 |
| N19_BIAS_CT | 10.05 | 2 | 10.05 | 2.01 |
| N19_COMPLETE | 77.82 | 4 | 42.37 | 2.63 |
| N19_RUN_HOST5 | 147.61 | 6 | 102.28 | 14.56 |
| N19_START_CT | 2.26 | 1 | 2.26 | 0.94 |
| N19_VIN_VALID_CT | 5.59 | 0 | 5.59 | 0.00 |
| PWR_N19_SOURCE | 5.54 | 0 | 5.54 | 0.99 |
| PWR_PROTECT_REF | 60.70 | 6 | 39.19 | 2.44 |

The [ground survey](reference.json) samples added tracks adjacent to In1.Cu or In6.Cu at intervals of 0.10 mm or less. Of 365.41 mm screened, 37.78 mm lack ground immediately above or below. Another 288.45 mm on In3 and In4 are outside this screen. Replacement traces cross 9.63 mm of gaps. No sampled points on unchanged tracks lost coverage. Check the reference distribution, switching noise, delay and coupling on the long runs.

## Remaining connections

| Circuit | Nets | Opens |
|---|---:|---:|
| Negative startup and protection | 12 | 14 |
| Rail monitors | 9 | 12 |
| Rail disconnect | 7 | 7 |
| Shared across sheets | 4 | 7 |
| Power supply | 1 | 3 |

Prioritize the N19_WDO branches and the remaining monitor and disconnect logic. Check the return paths and timing at the four startup supervisors. E_U24 still needs the digital and analog output Schmitt signals. The [DRC report](drc.json) identifies the endpoints and their board coordinates.

## Supply copper

The [rail margin comparison](rails.json) checks pairs of common via and pad centers on PWR_P19, PWR_N12_SOURCE and PWR_N19_SOURCE. No pair separated on the actual fills. All probe pairs connected in the parent at the tested offsets remained connected at those offsets. Offsets shrink the fill equally on both sides. Recheck the affected current paths under load.

The [fill comparison](contacts.json) checked 620 common contacts across 45 non-ground net and layer pairs. No checked contact disappeared or separated from its original group. The B.Cu digital output fill between E_J4 and E_C24 retains a path at 0.20 mm inward offset and separates at 0.25 mm in both layouts. The [input and digital source probes](planes.json) also retain their previous results. These are geometric checks. Verify voltage drop and thermal limits under load.

The [power ports](ports.json) retain all 22 LT3090 assignments. Finish both regulator-to-stud feeds and the digital fan branch. Reconcile the external links from P_J23 to E_J11 and P_J24 to E_J10 with the consolidated schematic. The [P03 requirements](../../../electronics/power_distribution/p03/README.md) limit each local feed to 1 mΩ and each installed link to 2 mΩ. The J2 and J3 5 V pins are for probing. The monitor dividers, interlocks, disconnect logic, fan watchdog timing, switch loop, thermal interfaces and enclosure fit also require work.

### Existing digital feed

P_L20 pin 2 already reaches E_J11 through a front trace, two vias near X 176 mm, the In4.Cu fill and two vias near X 128 mm. P_J23 remains separate with the P_J3 probe. The [digital path check](digital.json) estimates **1.423 mΩ for the In4.Cu section alone** at 20 °C with 70 µm copper. Square grid pitches of 0.150, 0.100 and 0.075 mm give 1.430, 1.424 and 1.423 mΩ. The model uses ideal via terminals, excludes the outer traces and barrels, and leaves the branch loads open. Assess current division before fitting a parallel link.

For scale, straight 85 µm copper strips spanning the actual center distances would need widths of 6.14 mm from P_L20 pin 2 to P_J23 and 5.78 mm from P_U22 pin 10 to P_J24 to reach 1 mΩ at 20 °C. These are separate local feed calculations. They omit necks, vias, spreading resistance, heating and manufacturing tolerances. P_U22 pin 10, P_J24 and E_J10 still belong to three separate groups.

## Board spacing

The [two-board check](pair.json) compares both KiCad profiles and the placed component courtyards in shared XY coordinates. The nearest board edges are 1.60 mm apart at the step near X = 288 mm. The closest front courtyards are M_C17 and A_C122 at 3.91 mm. The closest back courtyards are P_D103 and A_H4 at 5.85 mm. This excludes the missing A_U201 package, Z heights, harnesses, standoffs, tolerances and enclosure. Repeat after placing the codec.

## Verification

KiCad 10.0.8 [DRC after refill](drc.json) and [DRC after reload](reload.json) agree on the 43 disconnected pad-group pairs. Both report zero other violations, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the isolated GND1 warnings at N_U19 and N_U24 pin 4.

The board retains 605 zones, 1,101 footprints with 1,097 unchanged placements and 3,481 assigned pads. The physical group count fell from 787 to 777 with zero splits. The [replacement record](detours.json) covers 22 changes preserving widths, nets and layers. All endpoints are fixed except the two meeting the relocated permit via. The layout adds 320 further segments and 38 through vias.

All 3,099 [exported drill hits](drill-export.json) match the PCB. None of the 2,893 through-via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The smallest drill-to-opening gap is 0.105 mm. Confirm drill and mask registration with the fabricator.

Run the following from this folder with KiCad 10, its Python bindings, Shapely 2, NumPy and SciPy. The comparison scripts use the saved board and reports. For a new revision, save fresh zone fills, regenerate both DRC reports and repeat the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md).

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-53 .
python ../check_reference.py ../native-routes-53 .
python ../check_supply_planes.py ../native-routes-53 .
python ../check_fill_contacts.py ../native-routes-53 .
python ../check_rail_margins.py ../native-routes-53 .
python ../check_timing_clearance.py .
python ../check_power_ports.py .
python ../check_digital_path.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-136/signal_main.kicad_pcb
~~~
