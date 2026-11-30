# 5 V coarse sense and negative 19 V output monitor

A 7.12 mm trace connects the M_R110 pad 2 and M_U7 pad 5 groups on the 5 V coarse-sense net. Two 0.65 mm vias with 0.30 mm drills take the 0.20 mm trace from F.Cu to In3.Cu and back. Each transition has a ground via on both adjacent reference planes. [Trace geometry](layout.json) · [Ground coverage and return vias](plane-review.json)

The second route connects the N_U13 pad 2 group to the N_R23 and N_R24 divider on N19_OUT_SUM. The 33.30 mm run uses F.Cu, In5.Cu and B.Cu. Each signal via has a new ground-return via 0.93 mm away.

The 5 V sense route adds clearance holes to the DC-input copper. The inlet-to-source sheet model estimates a 0.22% increase in feed resistance on the two finest grids. With 4.83 A, 35 μm copper and uniform 85 °C copper temperature, that amounts to 0.19–0.20 mV of additional feed drop. The N19 trace removes 12.90 mm² from one In5.Cu ground pour. The pour remains contiguous and retains all 180 existing ground via centers. [Inlet resistance](inlet-plane-review.json) · [Ground pour](ground-pour-review.json)

KiCad verified two pad-group joins, leaving 673 open connections. Geometry and schematic parity checks passed. An independent refill reproduced the saved zones. The isolation-package midlines remain clear. The schematic retains two isolated-reference ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json) · [ERC](erc.json)

The paired board placements match the enclosure capture. The nominal 0.035 mm gap between M_C28 and E_Q8 still needs assembly-tolerance verification. Loaded rail and protection performance remain unverified. [Placement comparison](placement.json) · [Capacitor fit measurements](../two-board-overvoltage-reference-capacitors-402/component-placement.json)
