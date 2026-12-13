# Signal main · provisional codec support

[KiCad 10 project](signal_main.kicad_pro) · [Board](signal_main.kicad_pcb) · [Front](plots/signal_main-F_Cu.svg) · [Back](plots/signal_main-B_Cu.svg) · [Parent](../native-routes-137/README.md) · [Power board](../../power_completion/kelvin-01/README.md)

**Engineering review only. A_U201 is absent.** No footprint, exposed pad, stencil or escape routing has been inferred from the nominal body. The [ESS package review](../../../electronics/converter/package_review/README.md) records the missing inputs. All placed parts remain connected.

![Serial routing and provisional support parts](audio.svg)

## Placement and routing

All seven [moved components](support.json) are on B.Cu, outside the unchanged 16 × 16 mm reservation at X 84–100, Y 64–80 mm. No new track or via enters that window. Existing inner routes still cross parts of the window. No tracks cross the nominal 7 × 7 mm body centered at (92, 72) mm. In1, In4 and B.Cu ground cover that body. Measurements use pad 1 centers to the nearest nominal body edge. Final distances to pins and actual bypass loops depend on ESS geometry and orientation.

| Part | Before (mm) | Now (mm) |
|---|---:|---:|
| A_R214 / BCLK | 66.59 | 5.36 |
| A_R215 / WS | 68.50 | 5.36 |
| A_R216 / ADC data | 73.50 | 5.36 |
| A_C202 | 22.54 | 5.81 |
| A_C206 | 16.64 | 5.73 |
| A_C208 | 16.17 | 5.73 |
| A_C209 | 15.09 | 6.01 |

The three 33 Ω series parts move toward the planned source. Each moved capacitor has a 0.36 mm ground connection to a nearby via. Ten new ground vias support the returns. The In4 and In6 reference fills gain 1,934 and 1,842 mm² respectively across the board. In1 loses 6.71 mm². Check the actual plane transitions with the approved construction.

| Placed net | Before (mm) | Now (mm) | Vias now | Outside projected ground (mm) |
|---|---:|---:|---:|---:|
| LINK_BCLK | 124.35 | 165.40 | 5 | 10.26 |
| LINK_WS | 68.66 | 157.46 | 8 | 12.14 |
| LINK_ADC_DATA | 74.76 | 163.45 | 7 | 11.03 |

BCLK beyond A_J203 including the secondary header drops from 121.75 to 75.34 mm. The portion between A_R214 and A_J203 grows from 2.60 to 90.06 mm. Total routed copper increases on all three nets. These summed planar lengths exclude barrels and the future codec connections. Projected gaps include antipads and do not establish return impedance. Verify skew, overshoot, header loading, actual edge rates and the longest transition-to-ground-via distance of 3.62 mm. Verify I²C rise time against 300 ns with module pull-ups and all loads present.

## Verification

KiCad 10.0.8 [refill](drc.json) and [reload](reload.json) report zero geometry violations and opens. The sole parity finding is missing A_U201. [ERC](erc.json) is clear. The [comparison](ground.json) confirms 1,631 assigned pads, 425 unchanged physical groups and 10,302 retained copper objects. The [1,666 exported drill hits](drill-export.json) match the board. No via drill touches plotted [mask or paste openings](openings.json). The [21 thermal land contacts](lands.json) still require process approval. The SDA and LED_03 changes increase the [D_H4 margin](../../power_completion/kelvin-01/mounts.json) from 0.00850 to 0.07259 mm beyond the 2.40 mm washer envelope.

Once the package data arrives, confirm pin 1, land and paste dimensions, mask, exposed pad 49 and its ground via pattern. Finalize the 41 assigned pins on 30 nets and verify eight no-connects. Recheck resistor and bypass placement against individual pins, A_C212–215, reference loops, analog force and sense paths, noise and serial timing. Repeat native, assembly and [manufacturing checks](../../power_completion/kelvin-01/construction.md).

Run from this directory with KiCad 10, its Python bindings and Shapely 2. Save refilled boards in a working copy before comparing geometry. See the [aperture workflow](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) for assembly checks.

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/signal-drc.json signal_main.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/signal-reload.json signal_main.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/signal-erc.json signal_main.kicad_sch
python ../check_support.py .
python ../../test_review_pair.py
~~~
