# Power and protection · LT3045 Kelvin sense

[KiCad 10 project](power_protection.kicad_pro) · [Board](power_protection.kicad_pcb) · [Front](plots/power_protection-F_Cu.svg) · [Rear](plots/power_protection-B_Cu.svg) · [Parent](../mount-clearance-01/README.md) · [Signal board](../../signal_completion/codec-support-01/README.md)

**Engineering review only. Hold fabrication and power-up.** The package drawing for the signal board, electrical qualification, supplier stack, thermal interfaces and installed fit are outstanding.

## Output sensing

![LT3045 feed and sense conductors on selected layers](power.svg)

P_U22 pin 9 (OUTS) now meets the power path at P_C254 pad 1. The 0.20 mm sense trace changes layers at (233.451572, 141.835148) and (229.150741, 139.200343) mm. The 7.658 mm planar run uses F.Cu, In3.Cu and B.Cu. Six pour exclusions keep both barrels clear on F.Cu, In4.Cu and In5.Cu. Pin 10 still feeds the load via at (233.592488, 141.009731) mm. The small retraction of its 0.55 mm track stays inside the land at the pin end.

An [independent geometry check](../check_kelvin.py) found at least 0.2109 mm of separation between the sense route and other same-net feed copper before the capacitor. Ordinary DRC allows these same-net connections. The [comparison](comparison.json) confirms the one intended loss of F.Cu pour contact at the capacitor sense via, zero fill splits among the monitored contacts, unchanged placements, 3,481 assigned pads, 734 physical groups and 3,252 vias. Two existing barrels changed nets. SET takes a former ground stitch and OUTS takes the old SET via. [Replacement segments](kelvin.json)

A wider 0.65 mm ground trace connects P_C241 to its ground via. In1 and In8 cover the direct line between the two capacitor ground vias. This is still a shared return. Review load current through this area, including the 1.39 mm² reduction in rear ground. The previous ground spreader via count predates the SET change. Confirm effective COUT, ESR, ESL, noise, transient stability and rejection under bias and load. See [LT3045 Figure 3](https://www.analog.com/media/en/technical-documentation/data-sheets/lt3045.pdf).

## Verification

KiCad 10.0.8 reported zero violations, opens, schematic differences and ignored checks on [refill](drc.json) and [reload](reload.json). [ERC](erc.json) retains two warnings on N_U19 and N_U24 pin 4. Review the isolated GND1 references against the negative supply domains. Do not tie them to system ground just to remove warnings. [Drill comparison](drill-export.json) matched 3,458 holes. No via drills touch [SMD lands](lands.json) or plotted [mask or paste openings](openings.json). [Output bypass check](bypass.json) · [Stud positions](ports.json) · [Return connectivity](returns.json)

At 85 °C the [local analog feed](resistance.json) changes from 0.74517 to 0.75381 mΩ on a 0.075 mm grid. At 251 mA the modeled drop is 0.189 mV. The feed via beside OUT carries 55.5% of modeled local current. The [parallel digital feed](local-feed.json) estimates 0.40775 mΩ on a 0.05 mm grid. Analog distribution and fan paths estimate 1.20568 and 5.66605 mΩ respectively. These are selected copper models with assumed transfer depths and materials. The 35 µm copper, 25 µm wall alternative gives 1.71225 mΩ local analog on a 0.125 mm grid, exceeding the 1 mΩ target. [Supplier review and measurements](construction.md)

## Installed geometry

The [paired profiles](pair.json) have 1.60 mm minimum separation and zero cross-board same-side courtyard overlaps. All [22 main washer locations](mounts.json) clear a 2.40 mm radius including 0.15 mm registration allowance. D_H4 now has 0.07259 mm additional margin. N_H102 has only 0.01151 mm. D_H2 and D_H5 are sensor mounts outside this check.

The [r125 housing capture](mechanical-freshness.json) is stale. The [updated envelopes](envelopes.json) account for 336 changed power poses and 33 signal poses, including 178 and 11 side changes. Three conservative box pairs overlap. M_R107 and M_R82 clear M_C40 by 0.295 and 0.120 mm in courtyard projection. P_C41 clears P_C70 by 1.187 mm. Obtain body and tail dimensions before resolving these cases or repeating the 169 installed checks.

Open [fit-review.scad](fit-review.scad) beside [contact-options.scad](contact-options.scad) in OpenSCAD. Blue shows shifted parts, red marks the three pairs, gold shows tails and teal shows contact candidates. This separate study uses inherited heights, board Z and hole guides. The contact markers are 0.05 mm thick for display. The housing selection is unchanged.

![Rear contact fit study](contact-options.svg)

Six of the ten [original contact projections](thermal-regions.json) intersect 31 rear courtyards. The [alternative outlines](contact-options.json) retain the largest connected area that accepts a 1.5 mm square on a 0.1 mm grid after a nominal 0.30 mm exclusion around rear courtyards, exposed lands, component holes, mount envelopes and inherited rear boxes. These are screening assumptions. Five include the device center. P_U8, P_U11 and P_U20 have offset patches only. P_U22 and P_U101 have none. Explore a different spreader or contact face for these two. Verify insulation over copper and vias, tolerances, compression, pressure and thermal performance before assigning heat transfer to any patch.

## Reproduce

Run from this directory with KiCad 10 and its Python bindings, NumPy, SciPy and Shapely 2. Use a working copy and save refilled boards before geometry checks. Recreate [drill and aperture checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) for any changes. Regenerate the paired reports before the contact study.

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/power-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/power-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/power-erc.json power_protection.kicad_sch
python ../check_kelvin.py ../mount-clearance-01 .
python ../check_thermal_regions.py .
python ../check_p19_bypass.py ../native-routes-0 .
python ../check_local_feed.py . ../native-routes-3
python ../check_supply_resistance.py ../native-routes-3 .
python ../check_power_ports.py .
python ../check_consolidated_returns.py .
python ../../test_review_pair.py
~~~

From the repository root the freshness command returns 1 for a stale capture. Check that errors is empty before continuing.

~~~sh
dir=hardware/cad/power_completion/kelvin-01
p=$dir/power_protection.kicad_pcb
s=hardware/cad/signal_completion/codec-support-01/signal_main.kicad_pcb
python -m hardware.cad.check_pair_mounts "$p" "$s"
python hardware/cad/check_pair_outline.py "$p" "$s"
python -m hardware.cad.two_board_installation_06.workflow_adapter.pcb_freshness --power "$p" --signal "$s" --capture hardware/cad/assembly_workflow/pcb_updates/r125/capture.json --output /tmp/assembly-delta.json
python hardware/cad/check_envelopes.py "$dir" "$p" "$s"
python hardware/cad/power_completion/contact_options.py "$dir"
python hardware/cad/preview_pair.py "$dir"
~~~
