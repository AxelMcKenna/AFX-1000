# Negative regulator feedback divider

P_R39 moved to the back-side position (305.25, 129.50) mm. The 7.77 mm N12_RMID trace reaches P_R40 pin 1. A 12.05 mm N12_SET trace restores the existing capacitor and resistor connections. Both 0.22 mm traces run on B.Cu and have continuous ground beneath their full width. The midpoint references the main In6 ground field. The two routes add no vias. [Layout](layout.json) · [Ground coverage](reference.json) · [Ground contacts](direct-ground-bonds.json)

The nearest modeled component is P_C224 with 0.20 mm of body clearance and 0.21 mm of courtyard clearance. The paired mechanical capture includes the new location. Supplier height tolerances remain outstanding. [Mechanical measurement](mechanical.json) · [Assembly capture](capture.json)

Power has 271 open connections after the independent all-zone refill. KiCad reported zero geometry and schematic-parity violations. Reversing the divider edit restores every parent design object and physical pad group. [Connectivity](connectivity.json) · [Design rules](drc.json) · [Drill export](drill-export.json) · [Previous revision](../two-board-disconnect-permission-648/README.md)
