# Power and protection board — 32 open connections

[Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · Both viewed from above

[KiCad 10 project](power_protection.kicad_pro) · [PCB](power_protection.kicad_pcb) · [Previous layout](../native-routes-43/README.md) · [Open connections by pad group](connectivity.json)

**Engineering review only. Do not fabricate or power this revision.** KiCad reports 32 opens across 26 nets. This pass closed 11 connections across 8 nets. The six passes have closed 161 connections from the [193-open layout](../native-routes-193/README.md).

## Changes

- N19_WDO now connects N_U3 pin 7, N_R1 pin 2, N_U36 pin 10 and N_U47 pin 5. The last branch meets the In4.Cu trunk at (249.75, 162.40) mm. N19_WD_ENABLE joins N_U3 pin 3 to N_U35 pin 6.
- N12_NOT_WDO links N_U39 pin 10 to N_U47 pin 12. Verify the timing and return paths of both watchdog circuits under startup and fault conditions.
- DIG_OUTPUT_OK_SCHMITT connects E_U24 pin 5 to E_U39 pin 2.
- NBIAS_L_UV_SENSE joins M_U3 pin 5 to the M_R51, M_R54 and M_C17 network. The M_U3 to M_R51 branch runs 25.42 mm. The new copper totals 99.58 mm. Check pickup, comparator margin and the filter response on this long divider connection.
- PWR_E28_COMBINED_FAULT_REQUEST connects N_U34 pin 4 to the E_U21 and N_J1 group. Check propagation and coupling along this cross-board run.
- The 38.11 mm, 0.20 mm wide PWR_5V_DIG_SRC branch feeds the P_R300 source monitor divider. The P_J23 stud and fan supply still need load-rated connections. The final via center at (313.95, 116.36) mm leaves a positive gap between its annular ring and the P_R300 land.
- N12_WINDOW_OK now joins M_U9 pin 11 to M_U11 pin 5. The [V5_REG_WINDOW_OK via](window-via.json) moved 1.35 mm to (205.13, 38.00) mm to make room near M_U11. Both 0.20 mm traces meet the new via center on F.Cu and In5.Cu.

## Timing capacitor placement

The [thermal projection](thermal.json) rotates the standalone P03 U20 contact rectangle with P_U20. The resulting bounds are X 173.50–181.50 mm and Y 131.50–141.50 mm. N_C95 clears this area by 0.28 mm. Four inherited back courtyards overlap the projection, including P_C204, P_R114, P_R202 and P_R203. Reconcile the contact footprint and pad thickness with the enclosure before accepting these placements.

## New traces and return paths

| Net | Length (mm) | Vias | Screened (mm) | Over ground gaps (mm) |
|---|---:|---:|---:|---:|
| DIG_OUTPUT_OK_SCHMITT | 81.15 | 4 | 36.62 | 3.84 |
| N12_WINDOW_OK | 29.63 | 2 | 4.00 | 1.00 |
| NBIAS_L_UV_SENSE | 99.58 | 9 | 65.86 | 6.60 |
| N12_NOT_WDO | 112.60 | 10 | 63.91 | 5.98 |
| N19_WDO | 160.85 | 12 | 29.81 | 6.22 |
| N19_WD_ENABLE | 162.34 | 9 | 142.44 | 20.46 |
| PWR_5V_DIG_SRC | 38.11 | 2 | 30.34 | 18.84 |
| PWR_E28_COMBINED_FAULT_REQUEST | 182.99 | 10 | 117.51 | 18.93 |

The [ground survey](reference.json) samples added tracks adjacent to In1.Cu or In6.Cu at intervals of 0.10 mm or less. Of 490.50 mm screened, 81.87 mm lack ground immediately above or below. Another 376.76 mm on In3 and In4 are outside this screen. Replacement traces cross 21.51 mm of gaps. No sampled points on unchanged tracks lost coverage. Check the reference distribution, switching noise, delay and coupling on the long runs.

## Remaining connections

| Circuit | Nets | Opens |
|---|---:|---:|
| Rail monitors | 7 | 9 |
| Negative startup and protection | 9 | 9 |
| Rail disconnect | 6 | 6 |
| Shared across sheets | 3 | 5 |
| Power supply | 1 | 3 |

E_U24 pin 4 still needs ANA_OUTPUT_OK_SCHMITT. Other remaining work includes the rail monitor thresholds, P03_SOURCES_READY, disconnect logic and negative startup interlocks. The [DRC report](drc.json) identifies the endpoints and their board coordinates.

## Supply copper

The [rail margin comparison](rails.json) checks pairs of common via and pad centers on PWR_P19, PWR_N12_SOURCE and PWR_N19_SOURCE. No pair separated on the actual fills. All probe pairs connected in the parent at the tested offsets remained connected at those offsets. Offsets shrink the fill equally on both sides. Recheck the affected current paths under load.

The [fill comparison](contacts.json) checked 624 common contacts across 45 non-ground net and layer pairs. No checked contact disappeared or separated from its original group. The B.Cu digital output fill between E_J4 and E_C24 retains a path at 0.20 mm inward offset and separates at 0.25 mm in both layouts. The [input and digital source probes](planes.json) also retain their previous results. These are geometric checks. Verify voltage drop and thermal limits under load.

The [power ports](ports.json) retain all 22 LT3090 assignments. Finish both regulator-to-stud feeds and the digital fan branch. Reconcile the external links from P_J23 to E_J11 and P_J24 to E_J10 with the consolidated schematic. The [P03 requirements](../../../electronics/power_distribution/p03/README.md) limit each local feed to 1 mΩ and each installed link to 2 mΩ. The J2 and J3 5 V pins are for probing. The monitor dividers, interlocks, disconnect logic, fan watchdog timing, switch loop, thermal interfaces and enclosure fit also require work.

### Installed links

| Studs | Wire | Center separation | Maximum wire length | Length above straight span |
|---|---|---:|---:|---:|
| P_J23 to E_J11 | Alpha 3080, AWG 12 | 83.00 mm | 110 mm | 27.00 mm |
| P_J24 to E_J10 | Alpha 3081, AWG 10 | 148.57 mm | 190 mm | 41.43 mm |

The center separation is a lower bound. Confirm bends, termination space, insulation and strain relief against the enclosure. Measure each installed link using four wires, including solder joints, bolted joints, crimps and wire in the measured path.

### Existing digital feed

P_L20 pin 2 already reaches E_J11 through a front trace, two vias near X 176 mm, the In4.Cu fill and two vias near X 128 mm. P_J23 remains separate with the P_J3 probe. The [digital path check](digital.json) estimates **1.423 mΩ for the In4.Cu section alone** at 20 °C with 70 µm copper. Square grid pitches of 0.150, 0.100 and 0.075 mm give 1.430, 1.424 and 1.423 mΩ. The model uses ideal via terminals, excludes the outer traces and barrels, and leaves the branch loads open. Assess current division before fitting a parallel link.

For scale, straight 85 µm copper strips spanning the actual center distances would need widths of 6.14 mm from P_L20 pin 2 to P_J23 and 5.78 mm from P_U22 pin 10 to P_J24 to reach 1 mΩ at 20 °C. These are separate local feed calculations. They omit necks, vias, spreading resistance, heating and manufacturing tolerances. P_U22 pin 10, P_J24 and E_J10 still belong to three separate groups.

## Board spacing

The [two-board check](pair.json) compares both KiCad profiles and the placed component courtyards in shared XY coordinates. The nearest board edges are 1.60 mm apart at the step near X = 288 mm. The closest front courtyards are M_C17 and A_C122 at 3.91 mm. The closest back courtyards are P_D103 and A_H4 at 5.85 mm. This excludes the missing A_U201 package, Z heights, harnesses, standoffs, tolerances and enclosure. Repeat after placing the codec.

## Verification

KiCad 10.0.8 [DRC after refill](drc.json) and [DRC after reload](reload.json) agree on the 32 disconnected pad-group pairs. Both report zero other violations, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the isolated GND1 warnings at N_U19 and N_U24 pin 4.

The board retains 605 zones, 1,101 footprints with 1,101 unchanged placements and 3,481 assigned pads. The physical group count fell from 777 to 766 with zero splits. The [replacement record](detours.json) covers 59 changes preserving widths, nets and layers. All replacement endpoints remain fixed except the two that follow the V5_REG_WINDOW_OK via. The [route coordinates](routes.json) identify each branch by net, layer and width. The layout adds 467 further segments and 58 through vias.

All 3,157 [exported drill hits](drill-export.json) match the PCB. None of the 2,951 through-via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The smallest drill-to-opening gap is 0.105 mm. Confirm drill and mask registration with the fabricator.

Run the following from this folder with KiCad 10, its Python bindings, Shapely 2, NumPy and SciPy. The comparison scripts use the saved board and reports. For a new revision, save fresh zone fills, regenerate both DRC reports and repeat the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md).

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-43 .
python ../check_reference.py ../native-routes-43 .
python ../check_supply_planes.py ../native-routes-43 .
python ../check_fill_contacts.py ../native-routes-43 .
python ../check_rail_margins.py ../native-routes-43 .
python ../check_timing_clearance.py .
python ../check_power_ports.py .
python ../check_digital_path.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-136/signal_main.kicad_pcb
~~~
