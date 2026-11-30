# Rail-monitor and protection inputs

Six 0.20 mm routes connect the 12 V and 5 V overvoltage monitors, the negative 12 V startup circuit and the auxiliary supply monitor. Eleven 0.65 mm through-vias use 0.30 mm drills. Each layer transition has an existing ground via within 2.5 mm on both reference regions. [Route geometry](layout.json) · [Ground coverage and return vias](plane-review.json)

| Net | Connected pad groups, identified by one pad each | Added length | New vias |
| --- | --- | ---: | ---: |
| P12_OV_REF | E_U9:9 to E_R68:2 | 40.24 mm | 1 |
| V5_REG_OV_SENSE | E_C32:1 to E_R74:1 | 20.56 mm | 2 |
| 5V_DIG_OV_SENSE | E_U10:6 to E_C33:1 | 15.96 mm | 2 |
| P12_OV_SENSE | E_U9:8 to E_C31:1 | 24.42 mm | 2 |
| N12_START | N_U55:4 to N_R21:1 | 33.52 mm | 2 |
| ABS_AUX_SENSE | N_U56:1 to N_R93:2 | 42.20 mm | 2 |

KiCad verified exactly six pad-group joins, leaving 667 open connections. Geometry and schematic parity checks passed, and an independent refill reproduced the saved zones. The isolation-package midlines remain clear. The schematic retains two isolated-reference ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json) · [ERC](erc.json)

The paired board placements match the enclosure capture. The nominal 0.035 mm gap between M_C28 and E_Q8 still needs assembly-tolerance verification. Loaded rail and protection performance remain unverified. [Placement comparison](placement.json) · [Capacitor fit measurements](../two-board-overvoltage-reference-capacitors-402/component-placement.json)
