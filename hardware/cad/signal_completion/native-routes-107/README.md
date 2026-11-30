# Safety heartbeat

The processor heartbeat output group at D_U1001 pin 14 now reaches the bypass controller header A_J602 pin 2. The 287.84 mm route uses 0.20 mm copper and five through vias. Each change between reference planes has a ground via within 2.45 mm. KiCad reproduced the saved zone fills and verified the intended pad groups. [Route](layout.json) · [Ground coverage](plane-review.json) · [Adjacent traces](adjacency.json)

The revised front-layer path clears both AC-coupled audio outputs. The same-layer review still finds 7.50 mm alongside the potentiometer ADC input and 7.71 mm alongside the gain-selection line. Bench noise checks should exercise both while the heartbeat toggles.

The header supply remains one connected polygon. With four simultaneous 96 mA loads, the largest modeled change at a header was 0.015 µV across the two mesh sizes. Loaded supply performance and analog noise during heartbeat switching still require bench measurements. [DC comparison](supply-comparison.json) · [Reproduce the model](verify_header_loads.py)

KiCad reports 22 open connections, zero geometry violations and zero schematic ERC findings. A_U201 still needs the ES9292QPRO footprint. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
