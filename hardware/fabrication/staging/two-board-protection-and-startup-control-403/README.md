# Power-board protection and startup controls

Five 0.20 mm traces join protection and startup circuits. Seven through-vias use 0.30 mm drills and 0.65 mm lands. Each layer transition has a ground via within 2 mm on the reference copper shared by both trace layers. Existing traces and component placements are preserved. Outside the 1.3 mm neighborhoods of the vias, the largest ground-fill difference was 0.000047 mm² on a single zone. The largest overlap of that loss with an existing referenced copper item was below 0.000001 mm². [Route geometry](layout.json) · [Ground coverage and return vias](plane-review.json)

| Net | Connected pad groups, identified by one pad each | Added length | New vias |
| --- | --- | ---: | ---: |
| P19_MCAP2_LIMIT | E_C3:1 to E_R7:2 | 27.41 mm | 1 |
| N19_START | N_U53:4 to N_R19:1 | 23.93 mm | 1 |
| N19_OUTPUT_OV_GOOD | N_U42:10 to N_U15:1 | 24.10 mm | 1 |
| P19_OV_SENSE | E_C30:1 to E_U9:4 | 22.59 mm | 2 |
| P19_OV_REF | E_R60:2 to E_R59:2 | 21.32 mm | 2 |

KiCad verified exactly five pad-group joins, leaving 675 open connections. Geometry and schematic parity checks passed, and an independent refill reproduced the saved zones. The isolation-package midlines remain clear. The schematic retains two isolated-reference ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json) · [ERC](erc.json)

The paired board placements match the enclosure capture. The nominal 0.035 mm gap between M_C28 and E_Q8 still needs assembly-tolerance verification. Loaded rail and protection performance remain unverified. [Placement comparison](placement.json) · [Capacitor fit measurements](../two-board-overvoltage-reference-capacitors-402/component-placement.json)
