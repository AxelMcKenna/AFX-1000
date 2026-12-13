# Power and protection · ten-layer routing option

[KiCad 10 project](power_protection.kicad_pro) · [Board](power_protection.kicad_pcb) · [Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · [Eight-layer parent](../native-routes-3/README.md)

**Zero unconnected items after refill and reload. Engineering review only. Do not fabricate or energize.** The additional layers are a design choice pending stackup, cost and electrical review. The eight-layer alternative retains three open connections. Both versions use the same board profile and component placement.

## Changes

[![The two new 5 V supplies on the center layers](distribution.svg)](distribution.svg)

The new In4.Cu and In5.Cu carry two matching pairs of supply pours. Original In4, In5 and In6 move to In6, In7 and In8. F.Cu, In1, In2, In3 and B.Cu retain their layer names. The [layout record](supply-layout.json) identifies the new zones, vias, keepouts and the one text change on the [fan sheet](F_fan_power_health.kicad_sch).

- **Fan input** runs from the 18-via bank at P_J23 to F_J201 pin 1. Both new layers also reach the ten regulator vias at P_L20. A gap separates the regulator and fan branches until they meet at the stud. The sheets clear unrelated same-net vias, including those by E_J11. The F_J201 return uses PCB ground. [TBP18](../../../fabrication/WORKLOG.md#u20-local-placementrouting-and-internal-port-retirement--tbp18) retired the old J21 terminal. The [return check](returns.json) confirms connectivity through ground and the three switch inputs. Check ground offset, shared current, inrush and the 4.90–5.20 V receiving range at F_J201.
- **Analog supply** runs from LT3045 P_U22 pin 10 to P_J24 and across to E_J10. Two front pours and nine new 0.60/0.30 mm through vias connect the paired sheets. Pin 9 remains the local OUTS sense connection. Check the sense loop and the effective output capacitance at the device. The new sheets clear P_J2 pin 6 and use the existing four-via bank at E_J10. P_J2 and P_J3 remain probe points for 5 V.
- **Installed wiring** still requires review. The analog board path adds a parallel path to the planned external link. Digital distribution already had one. The [P03 requirements](../../../electronics/power_distribution/p03/README.md) call for separate four-wire measurements of the local feeds (≤1 mΩ each) and complete installed links (≤2 mΩ each including both joints). Validate current sharing, transient behavior, return paths and cable fit before adopting this stack. No cable or return bar has been qualified or removed by this change.

## Electrical estimates

The [paired-layer model](resistance.json) uses the overlap of the two actual filled sheets in parallel and lumps the via transfers at 0.90 mm depth. The [digital regulator model](local-feed.json) resolves the individual In4, In5 and In6 sheets at illustrative depths 0.70, 0.90 and 1.10 mm. Transfers through each barrel segment are modeled separately. The report also contains an In6-only control case. Both models use 85 µm outer copper, 70 µm inner copper, 50 µm plated walls and a 0.00393/°C coefficient. These values extend the standalone P03 construction assumptions to a provisional ten-layer design.

| Copper path | 20 °C (mΩ) | 85 °C (mΩ) | Example load | Hot drop |
|---|---:|---:|---:|---:|
| P_L20 pin 2 to P_J23 | 0.325 | 0.408 | 2.400 A | 0.98 mV |
| P_U22 pin 10 to P_J24 | 0.594 | 0.745 | 0.251 A | 0.19 mV |
| P_J24 to E_J10 | 0.961 | 1.206 | 0.251 A | 0.30 mV |
| P_J23 to F_J201 pin 1 | 4.513 | 5.666 | 0.433 A | 2.46 mV |


The [fan branch budget](../../../qualification/boards/fan_health/composite_nf_branch/README.md) allocates 433.376483 mA positive and 447.376483 mA return. These separate path examples exclude simultaneous loading, return losses, other layers, contact and solder resistance, current sharing with the cable, and thermal gradients. They use ideal lands and a finite square grid. The fan estimate includes the connector barrel. Confirm the LT3045 and buck behavior with the distributed copper and wiring.

### Sensitivity and fabrication limits

At a common 0.075 mm mesh pitch, In6 alone reaches 1.030 mΩ at 85 °C under the more conservative E28 material assumptions. Adding In4 and In5 reduces the estimate to 0.439 mΩ. This cross-check uses the resistivity limits in the [E28 comparison](../../../electronics/rail_disconnect/revision28/generate.py), 18 nΩ·m for traces, 20 nΩ·m for barrels and 0.0041/°C. These are scenario inputs. The ten-layer stack and plating process have no supplier acceptance. The 35 µm copper and 25 µm wall case gives 0.845 mΩ digital and 1.675 mΩ analog at 85 °C.

A 1.6 mm ten-layer board with two 85 µm faces and eight 70 µm inner layers leaves only 0.87 mm in aggregate between copper layers before other allowances. Confirm laminate construction, dielectric thickness, impedance, copper balance, 0.20 mm clearance capability, plating, registration, drill webs and finished thickness. The fan PH connector requires checking the actual thickness ceiling of 1.60 mm. No supplier has accepted this process.

## Verification

KiCad 10.0.8 reports no violations, opens, schematic differences or ignored checks in [refill DRC](drc.json) and [reload DRC](reload.json). [ERC](erc.json) retains two isolated GND1 warnings at N_U19 and N_U24 pin 4. Review those local reference connections without tying them to common ground.

The [comparison](connectivity.json) verified 1,101 placements, 3,481 assigned pads, 25,078 inherited tracks and vias and 608 original zones including rule areas. The new layers duplicate 12 individual keepouts and extend all-layer restrictions. Physical pad groups fell from 737 to 734 with no splits. The [fill comparison](fills.json) preserved 2,919 checked contacts in the original layers and found exactly 29 digital and 14 analog connections on each new sheet. Ground area decreased by 7.11 mm² on In1 and 6.89 mm² on In8. Recheck return impedance, switch currents, crosstalk and false trips on long monitor traces under the actual stackup.

All 3,458 [exported drill hits](drill-export.json) match the board. None of the 3,252 via drills intersects a [surface-mount land](lands.json) or [mask or paste opening](openings.json). Minimum drill-to-opening distance is 0.105 mm. The [two-board survey](pair.json) found 1.60 mm between board profiles and no same-side courtyard overlaps. It excludes the unplaced codec, heights and the housing. Four inherited back courtyards still intersect the projected [U20 thermal contact](thermal.json). Check enclosure supports, thermal interfaces and [stud spacing](ports.json).

## Rear thermal contacts

The [ten-contact survey](thermal-regions.json) registers each standalone [P03 contact](../../../electronics/power_distribution/p03/spec.py) to the same front device on this board, accounting for position and rotation. The [standalone PCB](../../../electronics/power_distribution/p03/power_p03.kicad_pcb) supplies the original positions only. Its LT3090 pinout is obsolete. All projected rectangles lie within the board outline. **Every rectangle intersects at least one rear component courtyard**. There are 44 distinct intersecting courtyards and five additional ones within the original 0.15 mm placement margin.

| Front device | Projected area (mm²) | Area inside courtyards (mm²) | Intersecting rear parts | Additional parts within 0.15 mm |
|---|---:|---:|---|---|
| P_U1 | 20.25 | 10.88 | P_C11, P_C13, P_C8, P_D1, P_R6 | — |
| P_U7 | 48.00 | 12.22 | P_C37, P_C38 | P_C35 |
| P_U8 | 280.00 | 97.65 | P_C30, P_C31, P_C41, P_C42, P_C50, P_R17, P_R25, P_R28, P_R37, P_U4 | P_R26, P_R27, P_R29 |
| P_U11 | 110.00 | 48.57 | P_C57, P_C58, P_C67, P_C69, P_R222, P_R43 | — |
| P_U13 | 252.00 | 40.19 | P_C72, P_C74, P_C76, P_R45, P_R48, P_R49, P_R50 | — |
| P_U20 | 80.00 | 22.27 | P_C204, P_R114, P_R202, P_R203 | — |
| P_U22 | 16.00 | 9.05 | P_C241, P_C254, P_R22 | — |
| P_U23 | 25.00 | 5.06 | P_R223 | — |
| P_U101 | 25.00 | 14.68 | P_C101, P_R101, P_R102 | P_R104 |
| P_U102 | 12.00 | 3.70 | P_R103, P_R108, P_R130 | P_R104 |

These are placement envelopes. Actual contact depends on the combined enclosure, component heights, compression, electrical isolation and support geometry. Do not reuse the standalone pad cuts without redesign. Check live thermal nodes against the metal base, including the positive output and raw negative supply. Re-evaluate heat flow, mounting pressure and dielectric isolation before energizing the assembly. The ten projections cover the specified P03 rectangles only. They exclude other heat sources on the combined board.

## Reproduce

Run from this directory with KiCad 10, its Python bindings, Shapely 2, NumPy and SciPy. Save fresh reports when the layout changes. Use the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) for plotted mask and stencil comparisons.

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../check_supply_revision.py ../native-routes-3 .
python ../check_supply_fills.py ../native-routes-3 .
python ../check_supply_resistance.py ../native-routes-3 .
python ../check_local_feed.py . ../native-routes-3
(cd .. && python -m unittest test_feed_mesh)
python ../check_power_ports.py .
python ../check_timing_clearance.py .
python ../check_thermal_regions.py .
python ../check_consolidated_returns.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-137/signal_main.kicad_pcb
~~~
