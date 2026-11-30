# Overvoltage reference capacitors

M_C12 and M_C28 sit beside the rail-monitor comparators on the front of the power board. The 100 pF capacitors connect to the positive 12 V and regulated 5 V overvoltage reference inputs through 2.19 mm and 4.35 mm traces respectively. Each capacitor returns to an existing ground via. The new traces have continuous ground copper underneath on In1.Cu. [Trace geometry](layout.json) · [Ground coverage](plane-review.json)

KiCad verified both intended pad-group joins and 680 remaining open connections. Geometry and schematic parity checks passed. The schematic retains two isolated-reference ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)

The nearest modeled component body to M_C28 is E_Q8, with 0.035 mm nominal separation. Courtyards pass the board rules. Component tolerance and assembly fit remain unverified. [Placement measurements](component-placement.json) · [Enclosure comparison](placement.json)
