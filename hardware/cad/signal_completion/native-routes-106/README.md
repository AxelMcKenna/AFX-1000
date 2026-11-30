# Audio word-select clock

LINK_WS now connects A_J203 pin 3 to D_U1001 pin 34. The 61.86 mm route uses 0.20 mm traces and six signal vias. Two new ground vias provide return paths at layer changes. The longest distance to a common ground via at a change of reference plane is 2.02 mm. Four nearby traces were adjusted. All existing pad groups retain their connections. [Route](layout.json) · [Ground coverage](plane-review.json) · [Adjacent traces](adjacency.json)

Two via clearances remove 1.61 mm² from the digital 5 V plane. The plane stays connected. A 1.5 mm minimum-width screen detects a local narrowing. With four simultaneous 96 mA header loads, the largest change at a header was 0.016 µV across 0.20 and 0.15 mm meshes. The model assumes 18 µm copper, 20 µm barrel plating and a 20 °C board. Bench verification of loaded rail voltage and clock timing remains open. [DC comparison](supply-comparison.json) · [Reproduce the model](verify_header_loads.py)

KiCad reports 23 open connections, zero geometry violations and zero schematic ERC findings. A_U201 still needs the ES9292QPRO footprint. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
