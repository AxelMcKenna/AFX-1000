# Power and protection board — 3 open connections

[Front copper](plots/power_protection-F_Cu.svg) · [Back copper](plots/power_protection-B_Cu.svg) · Both viewed from above

[KiCad 10 project](power_protection.kicad_pro) · [PCB](power_protection.kicad_pcb) · [Previous layout](../native-routes-4/README.md) · [Physical pad groups](connectivity.json)

**Engineering review only. Do not fabricate or power this revision.** The digital regulator output now reaches P_J23. Seventeen passes have closed 190 connections from the [193-open layout](../native-routes-193/README.md). The digital fan feed and two links on the analog supply remain open.

## Local digital 5 V feed

[![Front and internal copper between the digital buck and the operating stud](local-feed.svg)](local-feed.svg)

P_L20 pin 2 feeds the new In4.Cu pour through eight new vias and two existing ones. Eighteen new vias surround the P_J23 solder land. Both ends have solid front pours. The new vias have 0.60 mm lands and 0.30 mm drills. Their explicit net assignments prevent reassignment to ground during refill. The [geometry record](local23.json) and [comparison](feed-changes.json) cover the three pours and all added vias. Review solder heat sinking at the terminal and inductor.

### Estimated local resistance

The [sheet and barrel model](local-feed.json) applies a voltage between the two solder lands. A four-neighbor mesh represents the saved F.Cu and In4.Cu pours within the plotted window. Cylindrical copper walls connect the two sheets. Resistance uses 17.24 nΩ·m at 20 °C with a 0.00393/°C temperature coefficient. The final row shows the sensitivity to thinner copper.

| Grid (mm) | Outer / inner (µm) | Wall (µm) | Depth (mm) | 20 °C (mΩ) | 85 °C (mΩ) |
|---:|---:|---:|---:|---:|---:|
| 0.100 | 85 / 70 | 50 | 0.90 | 0.772 | 0.969 |
| 0.075 | 85 / 70 | 50 | 0.90 | 0.760 | 0.954 |
| 0.050 | 85 / 70 | 50 | 0.90 | 0.755 | 0.947 |
| 0.075 | 85 / 70 | 50 | 1.60 | 0.800 | 1.005 |
| 0.075 | 35 / 35 | 25 | 0.90 | 1.540 | 1.934 |

The [P03 local limit](../../../electronics/power_distribution/p03/README.md) is 1 mΩ. The finest mesh estimates **0.755 mΩ at 20 °C** and **0.947 mΩ at 85 °C**. The deeper and thinner copper cases exceed 1 mΩ at 85 °C. The first rows assume the standalone C50 copper minima and an illustrative 0.90 mm transfer depth. The 1.60 mm case uses full board thickness to stress the barrel estimate. The consolidated board has no agreed stackup or confirmed plating process. The calculation assumes ideal lands and equipotential bore rims, excludes contact and solder resistance, and omits branch loads, other layers and temperature gradients. Confirm the built resistance with four-wire measurements under the intended load and temperature conditions.

P_L20 also reaches E_J11 through the earlier digital distribution. The separate [In4.Cu estimate](digital.json) is 1.384 mΩ at 20 °C with 70 µm copper for just the sheet between the original via pairs. Check current sharing with the required P_J23 to E_J11 harness before use.

### Ground and supply changes

The new In4.Cu pour displaces 345.82 mm² of ground copper. One group of 17 ground vias now has seven sharing one In4.Cu island and ten on individual patches. The [layer comparison](feed-changes.json) confirms that each of those ten shares the same In1.Cu ground fill with 695 other vias. No other tested ground layer showed a split. The digital feed trades some parallel ground area for lower series resistance. Check ground impedance near the buck, input surge return and noise on nearby negative rails. The [reference survey](reference.json) samples retained track centerlines next to In1.Cu and In6.Cu every 0.10 mm or less. It found 7.24 mm of additional gaps, all on the digital supply itself. Review the inherited [monitor paths and thermal projection](../native-routes-4/README.md), including four back courtyards under the proposed U20 contact.

The [supply comparison](contacts.json) checked 624 common contacts across 45 non-ground net and layer pairs. No checked contact disappeared or separated from its group. The [plane checks](planes.json) retained every previously passing inset on In2.Cu, In3.Cu and In4.Cu. See also the [negative rail checks](rails.json), [monitor overlap](overlap.json) and [backside contact area](thermal.json).

## Remaining connections

| Net | Opens | Physically separate groups |
|---|---:|---|
| PWR_5V_DIG_SRC | 1 | F_J201 pin 1 and fan circuitry · P_J23, P_L20 pin 2 and E_J11 |
| PWR_V5_REG_SRC | 2 | P_U22 output group · P_J24 · E_J10 |

P_U22 pin 10 is OUT. Pin 9 is OUTS, the sense input. Keep load current out of the sense lead. The [stud location survey](sites.json) tests a 0.25 mm grid within 31 mm of each output. It reserves a 10 mm square front courtyard, includes the center hole and copper clearances and screens fixed pads, tracks and vias. It omits pours, hardware, enclosure and board edge fit. The nearest screened P_J24 center is 27.82 mm from OUT, compared with 28.52 mm today. The [corridor survey](corridors.json) found no uniform path wider than 0.27 mm in the analog window. A straight 85 µm strip would need about 5.78 mm at 20 °C. Revisit regulator placement or free space across several layers. Neither survey bounds a redesigned multilayer path.

### Ground returns and fan supply

[TBP18](../../../fabrication/WORKLOG.md#u20-local-placementrouting-and-internal-port-retirement--tbp18) retired P_J20, P_J21 and P_J106. The [fan sheet](F_fan_power_health.kicad_sch) still names the retired J21 in its RAW5 operating note. The [return check](returns.json) verifies common ground between F_J201 pin 2, both source output capacitor returns P_C206 and P_C254, and studs E_J7 and E_J8. It also checks that the two fan switches and the NF supply switch share the input from F_J201 pin 1. The XY distance from P_J23 to that pin is 192.57 mm. This distance alone does not define a cable assembly. Confirm input voltage during startup and simultaneous loads, measure return drop and ground offsets, and update the harness and mechanical drawings. No return-bar or harness qualification is implied.

### Installed links

| Studs | Wire | Center separation | Maximum wire length | Length above straight span |
|---|---|---:|---:|---:|
| P_J23 to E_J11 | Alpha 3080, AWG 12 | 83.00 mm | 110 mm | 27.00 mm |
| P_J24 to E_J10 | Alpha 3081, AWG 10 | 148.57 mm | 190 mm | 41.43 mm |

The center separation is a lower bound. Confirm bends, termination space, insulation and strain relief against the enclosure. Measure each installed link using four wires, including solder joints, bolted joints, crimps and wire in the measured path.

## Board spacing

The [two-board check](pair.json) compares both KiCad profiles and the placed component courtyards in shared XY coordinates. The nearest board edges are 1.60 mm apart at the step near X = 288 mm. The closest front courtyards are M_C17 and A_C122 at 3.91 mm. The closest back courtyards are P_D103 and A_H4 at 5.85 mm. This excludes the missing A_U201 package, Z heights, harnesses, standoffs, tolerances and enclosure. Repeat after placing the codec.

## Verification

KiCad 10.0.8 [DRC after refill](drc.json) and [DRC after reload](reload.json) agree on the three open pad-group pairs. Both report zero other violations, zero schematic differences and zero ignored checks. [ERC](erc.json) retains the isolated GND1 warnings at N_U19 and N_U24 pin 4.

The board retains all 1,101 placements and 3,481 assigned pads. It now has 608 zones. Physical groups fell from 738 to 737 with no splits. All 3,449 [exported drills](drill-export.json) match the PCB. None of the 3,243 via drills intersects a [surface-mount land](lands.json) or [plotted mask or paste opening](openings.json). The smallest drill-to-opening gap is 0.105 mm. Confirm registration with the fabricator. See the [port checks](ports.json) for the LT3090 assignments and stud centers.

Run the following from this folder with KiCad 10, its Python bindings, Shapely 2, NumPy and SciPy. The comparison scripts use the saved board and reports. For a new revision, save fresh zone fills, regenerate both DRC reports and repeat the [assembly checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md).

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../verify_routing.py ../native-routes-4 .
python ../check_feed_changes.py ../native-routes-4 .
python ../check_local_feed.py .
python ../check_stud_sites.py .
python ../check_reference.py ../native-routes-4 .
python ../check_supply_planes.py ../native-routes-4 .
python ../check_fill_contacts.py ../native-routes-4 .
python ../check_rail_margins.py ../native-routes-4 .
python ../check_timing_clearance.py .
python ../check_power_ports.py .
python ../check_feed_corridors.py .
python ../check_consolidated_returns.py .
python ../check_digital_path.py .
python ../check_monitor_overlap.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-136/signal_main.kicad_pcb
~~~
