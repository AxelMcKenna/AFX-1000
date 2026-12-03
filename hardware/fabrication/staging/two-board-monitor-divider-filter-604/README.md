# Negative 12 V monitor divider and filter

M_R47, M_R48, and M_C16 sit beside M_R46 on the front of the power board. Two traces totaling 4.76 mm connect the divider base. The M_R48-to-M_C16 filter connection is 2.50 mm long. M_R47 and M_C16 have separate short connections to existing ground vias. The filter output still requires a route to the comparator. [Routes](layout.json) · [Placement](component-placement.json) · [Courtyard clearances](courtyard-proof.json)

The new traces have continuous underlying ground. All filled plane geometries match the previous revision. KiCad reports 317 open connections, zero geometry violations, zero schematic-parity issues, and two existing ERC warnings. Removing the new feed from M_R46 pin 2 restores the previous pad groups. [Plane comparison](planes.json) · [Connectivity and refill](connectivity.json) · [DRC](drc.json)
