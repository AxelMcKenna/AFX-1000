# Signal main revision 137

[KiCad 10 project](signal_main.kicad_pro) · [Board](signal_main.kicad_pcb) · [Front copper](plots/signal_main-F_Cu.svg) · [Back copper](plots/signal_main-B_Cu.svg) · [Parent](../native-routes-136/README.md)

**Engineering review only. A_U201 is still missing.** All placed components are connected. The [ESS ES9292PRO datasheet v0.1, page 179](https://www.esstech.com/wp-content/uploads/2026/08/ES9292_DS_v0.1.pdf#page=179) recommends an uninterrupted ground plane below the chip and multiple vias from the package pad to ground on the back. The layout prepares both planes while leaving the chip and thermal vias unplaced.

[![Inner signal traces and adjacent ground before and after the change](converter.svg)](converter.svg)

## Converter clearance

The 16 × 16 mm reservation spans X 84–100, Y 64–80 mm. The measurement uses the nominal 7 × 7 mm body centered at (92, 72) mm. Final placement and pin escape directions depend on the approved package. Three 0.20 mm paths now skirt the body without changing endpoints, layers or drills. Seven nets cross the larger reservation. No tracks cross the nominal body.

| Changed segment group | Length before (mm) | Length after (mm) | Copper to nominal body (mm) |
|---|---:|---:|---:|
| In3.Cu /A_ADC/BUF_L | 28.229 | 31.171 | 1.668 |
| In5.Cu A__REF_ADC2 | 24.655 | 29.745 | 1.102 |
| In5.Cu LINK_MCU_PERMIT | 25.080 | 19.308 | 3.259 |

The new In4.Cu analog ground spans 250.277 mm² of the 256 mm² window. Inside the window all three revised centerlines project onto that ground. Outside it the two In5 paths each have approximately 0.501 mm of clearance void at an endpoint via. Check the longer analog traces for noise and settling after the converter is placed.

In1.Cu still covers 255.801 mm² of the reservation. B.Cu now has 254.592 mm² of continuous ground in the window, joined to In1 through existing vias at (83.650, 73.406) and (88.211, 63.198) mm. All three planes cover the nominal body. The B.Cu rule now allows pours. All four existing restricted layers retain their track, via, pad and footprint exclusions. The two perimeter vias do not connect the future exposed pad.

[Changed segments](reroutes.json) · [Measurements on saved fills](ground.json) · [Verification script](check_ground.py)

## Verification and remaining work

KiCad 10.0.8 reports zero geometry violations and zero opens on [refill](drc.json) and [reload](reload.json), with one missing footprint warning in schematic parity. [ERC](erc.json) has no findings. All 477 footprint positions and orientations, all 1,304 vias and 9,006 unchanged track segments are preserved. The [1,650 drill hits](drill-export.json) match the board. No via drill intersects a plotted [mask or paste opening](openings.json). The [21 existing thermal land contacts](lands.json) still need process approval.

The schematic matches the [41 assigned pins on 30 nets and eight no-connect pins](../native-routes-135/unplaced.json). Obtain the [manufacturer package and assembly data](../../../electronics/converter/package_review/README.md) before changing the placement reservation. Place and route A_U201, connect exposed pad 49 to ground with multiple thermal vias, and recheck bypass placement, analog force/sense loops, serial clocks, clearance, thermal performance and the new pours.

Run from this directory with KiCad 10, its Python bindings and Shapely 2. The [assembly tools](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) reproduce drill and aperture comparisons.

~~~sh
python check_ground.py
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/signal-drc.json signal_main.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/signal-reload.json signal_main.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/signal-erc.json signal_main.kicad_sch
~~~
