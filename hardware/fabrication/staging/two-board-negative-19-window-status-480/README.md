# Negative 19 V rail window status

M_U9 pin 6 now drives M_U11 pin 2 on N19_WINDOW_OK. These two SN74LVC08A pads were separate in revision 479. The new 32.96 mm connection uses 0.26 mm copper on the front and back layers, with two 0.65 mm through vias and 0.30 mm drills. Each layer transition has a ground via connecting the adjacent reference planes within 2.19 mm. The full trace width has ground coverage beyond the two signal via clearances. [Trace path](layout.json) · [Ground coverage](reference.json) · [Adjacent traces](adjacency.json)

Each DC-input sheet remains contiguous and loses 1.633 mm² around the new vias. Across 253 port pairs per sheet, the largest modeled resistance change is 55.77 µΩ on a 0.25 mm grid and 47.13 µΩ on a 0.18 mm grid. The maximum relative change is below 0.100%. [Plane changes](plane-review.json) · [DC sheet measurements](dc-plane-comparison.json)

KiCad connectivity counts 516 open connections. A repeat fill reproduces the saved copper. DRC reports zero geometry and schematic parity findings. The two existing isolated-reference ERC warnings remain. The minimum via drill-edge gap to the plotted mask and paste openings is 0.120 mm. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)

## Monitor bypass placement

The rail-monitor BOM assigns a 100 nF bypass to each of M_U1 through M_U6. The distances below are straight-line lower bounds on the supply connection length. The return path also matters to the bypass loop. These placements remain open for review. [BOM](../../../electronics/rail_monitor/bom.csv) · [Pad coordinates and measurements](monitor-bypass-placement.json)

| Capacitor | Assigned IC | Supply pin | Distance |
| --- | --- | ---: | ---: |
| M_C37 | M_U1 | 3 | 43.48 mm |
| M_C38 | M_U2 | 3 | 81.16 mm |
| M_C39 | M_U3 | 3 | 36.86 mm |
| M_C40 | M_U4 | 3 | 77.40 mm |
| M_C41 | M_U5 | 4 | 77.02 mm |
| M_C42 | M_U6 | 2 | 11.32 mm |
