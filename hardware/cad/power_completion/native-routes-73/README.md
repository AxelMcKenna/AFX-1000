# Power and protection board — 73 open connections

[KiCad project](power_protection.kicad_pro) · [Board](power_protection.kicad_pcb) · [Previous layout](../native-routes-74/README.md) · [Remaining connections](drc.json)

**Engineering review only. Do not fabricate or power this revision.** The layout has 73 opens across 57 nets. The three routing passes closed 120 connections from the [193-open layout](../native-routes-193/README.md). The [pad group inventory](connectivity.json) lists every remaining disconnected group by net.

## Negative converter switch

The new 16.986 mm route connects P_L2 pin 2 to P_U1 pin 6 and P_C1 pin 1 on RAW_N_SW. It uses eight 0.65 mm front-layer segments and no vias. To clear the path, two ground vias at P_U1 pin 11 and one at P_C2 pin 2 moved with their front traces. The [move record](ground-vias.json) identifies the three pairs. The comparison confirms unchanged source pads, trace widths, hole sizes and existing ground-plane contacts. Review the revised bypass return and switch loop together.

The [switch survey](switch.json) measures 0.426 mm to the nearest front-layer positive feedback track or via and 1.520 mm to the negative feedback network on the same basis. Approximately 1.492 mm² of the 11.361 mm² projected track area lies outside the In1 ground fill. The [centerline survey](reference.json) finds 2.278 mm without ground directly underneath at a maximum step of 0.10 mm. Neither measurement includes a switching or field model. Check ringing, feedback pickup, loop area, EMI and thermal margins before accepting the placement.

No retained non-ground track lost sampled coverage in this pass. [Previous ground gaps](../native-routes-74/README.md) remain open for review. The [supply-plane check](planes.json) confirms the same via pairs still connect through their respective fills. The DC input path on In2.Cu narrows under the 0.25 mm inset test. In3.Cu retains connectivity at this inset. These are geometric measurements only.

## Power delivery

The [port check](ports.json) confirms all 22 LT3090 DD pad assignments. Both ground returns use pin 8. Pin 3 follows the raw input for the internal current limit. The [P03 schematic current model](../../../electronics/power_distribution/p03/generated/dc-current-ports-schematic.json) uses these pin numbers. The older standalone P03 layout still carries the superseded pinout. Its ground matrix cannot qualify this board.

The [P03 wiring requirements](../../../electronics/power_distribution/p03/README.md) specify separate positive links. Stud centers on the current layout give the following straight-line distances.

| Path | Studs | Center distance | Maximum installed conductor length |
|---|---|---:|---:|
| Digital 5 V | P_J23 to E_J11 | 83.00 mm | 110 mm |
| Analog 5 V | P_J24 to E_J10 | 148.57 mm | 190 mm |

Allow for lugs, bends, insulation and supports. Confirm how installed links are represented in the consolidated schematic and PCB. Keep the J2 and J3 5 V pins for probing. Measure each installed link against the 2 mΩ limit and each regulator-to-stud path against 1 mΩ. Both source feeds still need work.

Finish the 5 V distribution, negative 12 V feed, protection reference, disconnect logic, negative-rail interlocks, monitor dividers and fan watchdog. The [previous routing review](../native-routes-74/README.md) identifies congested ICs and long traces. Housing fit, thermal contact, load capacity and manufacturing tolerances remain unqualified.

## Verification

KiCad 10.0.8 refilled 605 zones. [DRC](drc.json) and [reload](reload.json) agree on all 73 open pairs by pad group. Both report zero other violations, zero schematic differences and zero ignored checks. All 1,101 placements and 3,481 assigned pad identities remain unchanged. Physical pad groups fell from 808 to 807 with zero splits. [ERC](erc.json) retains two GND1 warnings at N_U19 and N_U24 pin 4 on isolated references.

All 2,945 [exported drill hits](drill-export.json) match the board. None of the 2,739 via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The minimum drill-to-opening gap is 0.105 mm. Review registration with the fabricator.

Run these checks here with KiCad 10, its Python bindings, Shapely 2 and NumPy. The comparisons read the supplied saved fills, DRC and reload reports. When revising copper, save a fresh refill and repeat DRC without refill on the saved board. See the [assembly review tools](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) for plotting and drill checks.

```sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-74 .
python ../check_reference.py ../native-routes-74 .
python ../check_supply_planes.py ../native-routes-74 .
python ../check_switch.py ../native-routes-74 .
python ../check_power_ports.py .
```
