# Positive 12 V window status and low-voltage status

| Status signal | Connected pads | Trace length |
| --- | --- | ---: |
| P12_WINDOW_OK | M_U11 pin 4 and M_U9 pin 8 | 23.15 mm |
| LV_OK | M_U11 pin 6 and M_U12 pin 2 | 28.23 mm |

Both connections use 0.26 mm traces on the front and back layers. The four new through vias have 0.65 mm lands and 0.30 mm drills. Beyond the 0.65 mm radius of each signal via, the full trace width has adjacent ground copper. At each layer transition, a plated ground via connects both reference planes within 2.54 mm. [Route geometry](layout.json) · [Ground coverage and stitching](reference.json) · [Adjacent traces](adjacency.json)

Each DC-input sheet remains contiguous after refill. Each loses 3.510 mm² around the four new signal vias. Across 253 contact pairs per sheet, the largest modeled resistance change is 108.66 µΩ at 0.25 mm mesh pitch and 94.46 µΩ at 0.18 mm pitch. The largest relative change is 0.194%. [Copper review](plane-review.json) · [Sheet resistance comparison](dc-plane-comparison.json)

The KiCad 10.0.8 connectivity engine counts 517 open connections. The DRC report lists 499 unconnected items, zero geometry violations and zero schematic parity findings. The two existing schematic isolation warnings remain. A second fill reproduces the saved polygons. The minimum drill-edge gap to any plotted mask or paste opening is 0.120 mm. Both boards remain in layout. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
