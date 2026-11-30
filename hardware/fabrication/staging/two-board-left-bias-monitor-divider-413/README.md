# Left bias undervoltage comparator input

The 100 pF filter capacitor M_C18 and 10 kΩ divider resistor M_R53 now sit on the back of the board near comparator M_U3. Pin 4 reaches the filter through one 0.30 mm drill and the resistor connects to the filter through 1.05 mm of back-layer trace. Both components return to the same existing ground via through 0.55 mm and 2.65 mm traces, respectively. The adjacent ground regions for both sides meet at that via. [Trace geometry](layout.json) · [Ground coverage](plane-review.json) · [Placement dimensions](component-placement.json)

KiCad verified exactly two pad-group joins, leaving 655 open power-board connections. Geometry and schematic parity passed and an independent refill reproduced the saved zones. The reference feed from M_R52 pad 2 remains open. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)

Both board placements match the updated enclosure capture. The capacitor and resistor retain their modeled height allowances on the back side. The assembled threshold and noise margin still require measurement. [Placement comparison](placement.json) · [Isolation survey](isolation-midlines.json)
