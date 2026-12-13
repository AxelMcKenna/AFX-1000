# Power and protection · rear ground spreaders, revision 2

[KiCad project](power_protection.kicad_pro) · [Board](power_protection.kicad_pcb) · [Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · [Routed parent](../native-routes-0/README.md)

**Engineering review only. Do not fabricate or apply power.** The ten-layer board keeps zero open connections while clearing four of the ten projected heat spreader contacts. The required finished stackup, component heights, contact pressure and cooling performance remain unverified.

## Rear ground spreaders

Compared with [revision 1](../thermal-clearance-01/README.md), six new B.Cu ground pours add 301.72 mm² of filled area. No footprint, track or via moved in this step. The pours follow the grounded contact regions in the [P03 specification](../../../electronics/power_distribution/p03/spec.py). Some outlines extend past the contact to reach existing through vias. P_U102 already has rear ground. The three live thermal nodes at P_U7, P_U8 and P_U11 retain their prior copper. Check the isolation of every live node from the housing.

[![Rear copper, vias, front ground pads and projected contact conflicts](ground-spreaders.svg)](ground-spreaders.svg)

[Measurements](spreaders.json) use saved zone fills. The first two area columns show the contact and the copper inside it after subtracting the drill openings. The third counts only polygons that contain a ground via center. The via counts include the portions outside the contact. The last column measures the shortest XY distance from a connected via center to the indicated front ground land. P_U20 and P_U23 use ground pins 9 and 11. Their switch pad 10 is excluded.

| Device | Pad | Contact mm² | Fill mm² | Fill with vias mm² | Vias | Nearest center to land (mm) |
|---|---|---:|---:|---:|---:|---:|
| P_U1 | 11 | 20.25 | 10.84 | 10.84 | 4 | 1.41 |
| P_U23 | 9, 11 | 25.00 | 16.48 | 16.48 | 6 | 1.41 |
| P_U20 | 9, 11 | 80.00 | 57.24 | 57.24 | 8 | 1.41 |
| P_U13 | 11 | 252.00 | 163.06 | 163.06 | 9 | 1.51 |
| P_U101 | 25 | 25.00 | 19.28 | 19.28 | 2 | 1.07 |
| P_U22 | 11 | 16.00 | 6.11 | 6.11 | 2 | 1.09 |

The polygons with vias cover 273.02 mm² within the six projections. The vias are offset from the front lands. No direct exposed-pad via array has been added. The standalone converter's thermal results cannot be reused. Check the lateral paths, plating, insulation and pressure under actual load. Review parasitic coupling on the reference, feedback and soft-start nets at P_U13, the P_U22 SET node, regulator noise, and solder balance on the newly connected ground lands.

[![Original and revised rear component courtyards](rear-clearance.svg)](rear-clearance.svg)

## Placement and routing relative to native-routes-0

The [change list](changes.json) records 16 moved parts, 30 removed tracks and 50 new tracks on B.Cu. The smallest gap between a moved courtyard and a projected thermal contact is 0.153 mm. All front placements, via positions, drill sizes and layer assignments are unchanged. All original circuit values and footprints remain in use.

- **P_U101 and P_U102** — The input threshold dividers and auxiliary trim resistors shift away from the two contacts. A short change to the fault request path maintains separation. Check input thresholds, trim stability and noise rejection on that path. P_C101 still occupies part of the P_U101 contact.
- **P_U7** — P_C35 moves slightly east. P_C37 and P_C38 move to opposite sides of the contact. P_C37 has a longer ground return, widened to 0.55 mm. Verify high-frequency output impedance and regulator stability with the changed bypass paths.
- **P_U23** — P_R223 moves west and rotates 90 degrees. It uses the existing ground via at (292, 124.3) mm. A short 12 V trace detour opens space for the mode resistor. Confirm mode selection and coupling to nearby switch nodes.
- **P_U1** — P_C8 and P_C11 shift west. P_D1 moves north and slightly east. P_C13 and P_R6 move outside the projected contact. Review switching loop area, the soft-start trace, diode clearance at the board edge and the raw output path under transient load.
- **P_U8** — P_R27 shifts 0.15 mm south. Ten other components still overlap the original contact.

## 19 V output and ground coverage

The new B.Cu pour covers the full supply lands of both capacitors. Its [geometry check](bypass.json) includes all 24 local 19 V vias. The filled area within the measurement window changed from 176.27 to 168.54 mm². A uniform corridor to the local via bank grew from 3.62 to 4.06 mm at P_C37 and remained 2.54 mm at P_C38. This measurement treats the destination holes as solid copper to distinguish approach width from the annular rings. With the holes removed from the copper, all four paths narrow to 0.30 mm at the via rims. These measurements do not qualify regulator stability.

Four new In8.Cu ground fills add 197.26 mm² under the revised rear routing. These are the only internal-layer fill changes. The original zone boundaries are retained. The following values measure the changed segments alone. In8 coverage is a geometric screen. A centerline gap can include a via clearance hole. Review the increased gaps on INPUT_OV and RAW_P_SS for noise coupling. This check cannot establish the actual current return path.

| Net | Length removed (mm) | Length added (mm) | Outside ground before (mm) | Outside ground after (mm) |
|---|---:|---:|---:|---:|
| AUX_FB | 2.27 | 1.46 | 0.50 | 0.50 |
| INPUT_OV | 3.39 | 2.94 | 0.50 | 1.12 |
| INPUT_UV | 3.03 | 3.43 | 0.00 | 0.00 |
| P03_AUX_TRIM | 5.34 | 7.64 | 2.51 | 0.00 |
| P03_A_MODE | 1.30 | 3.72 | 1.30 | 0.00 |
| RAW_P22 | 10.35 | 12.17 | 0.00 | 0.00 |
| RAW_P_SS | 2.18 | 7.74 | 0.50 | 1.04 |
| RAW_P_SW | 3.17 | 4.30 | 1.07 | 1.06 |
| PWR_5V_DIG_SRC | 2.91 | 1.06 | 0.50 | 0.50 |
| PWR_DC_IN | 3.31 | 3.16 | 1.00 | 1.01 |
| PWR_E28_COMBINED_FAULT_REQUEST | 8.70 | 9.75 | 2.19 | 0.00 |
| PWR_P12_SRC | 3.96 | 4.84 | 3.32 | 0.00 |
| PWR_P19_SRC | 0.00 | 1.50 | 0.00 | 0.50 |
| PWR_V2V5_AUX | 1.69 | 1.71 | 0.56 | 0.00 |

## Thermal review

The [contact comparison](thermal-regions.json) projects the standalone P03 rectangles onto the corresponding front devices. A gap of at least 0.15 mm to rear courtyards meets the original placement screen. The number of distinct overlapping courtyards falls from 44 to **31**. The clear projections are P_U1, P_U7, P_U23, P_U102. Other areas still need placement changes or an agreed heat spreader design. Review dielectric isolation for live thermal nodes and confirm fit in the actual enclosure.

| Contact | Overlaps before | After | Occupied mm² | Remaining rear parts | Additional gaps under 0.15 mm |
|---|---:|---:|---:|---|---|
| P_U1 | 5 | 0 | 0.00 | — | — |
| P_U7 | 2 | 0 | 0.00 | — | — |
| P_U8 | 10 | 10 | 97.65 | P_C30, P_C31, P_C41, P_C42, P_C50, P_R17, P_R25, P_R28, P_R37, P_U4 | P_R26, P_R29 |
| P_U11 | 6 | 6 | 48.57 | P_C57, P_C58, P_C67, P_C69, P_R222, P_R43 | — |
| P_U13 | 7 | 7 | 40.19 | P_C72, P_C74, P_C76, P_R45, P_R48, P_R49, P_R50 | — |
| P_U20 | 4 | 4 | 22.27 | P_C204, P_R114, P_R202, P_R203 | — |
| P_U22 | 3 | 3 | 9.05 | P_C241, P_C254, P_R22 | — |
| P_U23 | 1 | 0 | 0.00 | — | — |
| P_U101 | 3 | 1 | 14.02 | P_C101 | — |
| P_U102 | 3 | 0 | 0.00 | — | — |

## Electrical and assembly review

KiCad 10.0.8 reports no opens, geometry findings, ignored checks or schematic differences in [refill](drc.json) and [reload](reload.json). [ERC](erc.json) retains the two isolated GND1 warnings at N_U19 and N_U24 pin 4. The [physical comparison](comparison.json) checks all 3,481 assigned pads in 734 groups, 3,252 vias and 3,021 stationary fill contacts. The report also measures how much of each changed centerline projects outside the In8 ground pour. Check these paths for return impedance and coupling.

All [3,458 drill hits](drill-export.json) match the layout. No via drill intersects a [surface land](lands.json) or plotted [mask or paste opening](openings.json). Minimum drill-to-opening gap is 0.105 mm. The [pair survey](pair.json) measures 1.60 mm board edge separation and no overlapping same-side courtyards. It excludes the missing codec, enclosure, heat spreader and vertical tolerances.

The [local digital model](local-feed.json) and [analog and fan model](resistance.json) reproduce the [parent estimates and construction assumptions](../native-routes-0/README.md#electrical-estimates). The measurements apply to the modeled copper paths only. Verify the installed [stud links](ports.json), [common return](returns.json), local feed resistance, heat rise, transients and startup with the actual stackup and wiring.

## Installed geometry

**The [r125 housing capture](../../../cad/assembly_workflow/pcb_updates/r125/capture.json) is stale for these boards.** The [assembly comparison](mechanical-freshness.json) reports changed poses and physical records relative to the earlier capture. Counts include changes already present in the routing baselines. The 169 historical assembly checks apply only to the selected assembly. Update receiving envelopes, confirm component heights on both sides and run the assembly workflow before release.

**Seven power mounts have unresolved copper contact.** The [washer screen](mounts.json) checks front copper under all 22 main bearings with a 4.5 mm maximum washer OD and a 0.15 mm registration allowance. The screen finds 32 front-track segments and 11 via annuli within the washer boundaries at H_NEW1, H_NEW3, H_NEW4, H_NEW5, H_NEW8, N_H101 and N_H102. No credit is taken for mask insulation. The inspection copy excludes only empty internal zone outlines, identified in the report. The 35 nonplated pads pass the drill-only guard. The sensor-owned D_H2 and D_H5 are outside this check. The seven tied power minima are represented by one bearing in this table. Positive gaps depend on those registration assumptions.

| Board | Changed poses | Side changes | Main bearings | Closest bearing | Copper gap (mm) |
|---|---:|---:|---:|---|---:|
| Power | 336 | 178 | 13 | N_H102 | 0.0000 |
| Signal | 27 | 8 | 9 | D_H4 | 0.0085 |

## Reproduce

The [paired review tests](../../test_review_pair.py) check both projects and saved reports against the [file manifest](../../review-pair.json) using Python 3.10 or later. Run the native checks again after any board edit. Use KiCad 10 with Python bindings, Shapely 2, NumPy and SciPy. Start in this directory. The [assembly tools](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) reproduce the aperture and drill checks.

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/thermal-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/thermal-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/thermal-erc.json power_protection.kicad_sch
python ../check_thermal_regions.py .
python ../check_thermal_layout.py ../native-routes-0 .
python ../check_spreaders.py ../thermal-clearance-01 .
python ../check_p19_bypass.py ../native-routes-0 .
python ../../test_review_pair.py
python ../check_local_feed.py . ../native-routes-3
python ../check_supply_resistance.py ../native-routes-3 .
python ../check_power_ports.py .
python ../check_consolidated_returns.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-137/signal_main.kicad_pcb
~~~

Run these checks from the repository root. The freshness command returns 1 while the captured assembly differs. Review its differences before making a new assembly selection.

~~~sh
power=hardware/cad/power_completion/thermal-clearance-02/power_protection.kicad_pcb
signal=hardware/cad/signal_completion/native-routes-137/signal_main.kicad_pcb
python -m hardware.cad.check_pair_mounts "$power" "$signal"
python -m hardware.cad.two_board_installation_06.workflow_adapter.pcb_freshness --power "$power" --signal "$signal" --capture hardware/cad/assembly_workflow/pcb_updates/r125/capture.json --output /tmp/assembly-delta.json
~~~
