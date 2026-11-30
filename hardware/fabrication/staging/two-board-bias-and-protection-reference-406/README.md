# Negative-rail sensing and protection reference

Three 0.20 mm traces connect groups on the negative 12 V bias monitor, negative 19 V overvoltage monitor and protection reference. Six 0.65 mm vias use 0.30 mm drills. Each transition has a ground via within 2.4 mm connected to both reference regions. The final approach to E_U10 pad 10 avoids the clearance hole in the In1.Cu ground plane. [Trace geometry](layout.json) · [Ground coverage](plane-review.json)

| Net | Connected pad groups, identified by one pad each | Added length | New vias |
| --- | --- | ---: | ---: |
| N12_BIAS_SENSE | N_R79:2 to N_U25:1 | 47.81 mm | 2 |
| PWR_N19_OV_SENSE | E_C27:1 to E_U9:6 | 15.23 mm | 2 |
| PWR_PROTECT_REF | E_R75:1 to E_U10:10 | 25.70 mm | 2 |

KiCad verified exactly three pad-group joins, leaving 664 open connections. Geometry and schematic parity checks passed, and an independent refill reproduced the saved zones. The isolation-package midlines remain clear. The schematic retains two isolated-reference ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json) · [ERC](erc.json)

The paired board placements match the enclosure capture. The nominal 0.035 mm gap between M_C28 and E_Q8 still needs assembly-tolerance verification. Loaded rail and protection performance remain unverified. [Placement comparison](placement.json) · [Capacitor fit measurements](../two-board-overvoltage-reference-capacitors-402/component-placement.json)
