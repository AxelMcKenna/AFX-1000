# Negative 12 V monitor reference divider

M_R46 now sits beside M_R45 on the component side. The trace from M_R45 pin 2 to M_R46 pin 1 is 2.44 mm long and has continuous ground on In1.Cu. M_R46 pin 2 still needs its connection to the divider base. The nearest component body clears M_R46 by 1.033 mm and the nearest courtyard clears it by 1.047 mm. [Placement](component-placement.json) · [Courtyard check](courtyard-proof.json) · [Ground return](ground-corridor-0.json)

Opening one trace restores the preceding pad groups. KiCad reports 318 remaining open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. [Cut test](monitor-cut-0.json) · [DRC](drc.json) · [Connectivity and refill](connectivity.json)
