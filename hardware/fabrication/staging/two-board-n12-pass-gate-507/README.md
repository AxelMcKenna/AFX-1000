# Negative 12 V pass-transistor gate drive

Controller N_U23 pin 15 now reaches N_Q2 pin 1 and N_R13 pin 1 through 23.96 mm of 0.32 mm copper. One new through via takes the trace from F.Cu to In3.Cu. The inner trace ends at an existing gate via. N_R87 pin 1 is the remaining open connection on this net. [Named pad groups](branch-connectivity.json) · [Route geometry](layout.json)

Ground on In1.Cu and In4.Cu covers the added tracks between terminal clearances. The closest other-net trace is 0.45 mm away on In3.Cu. A ground via 3.70 mm from the new signal via connects the two reference planes. Existing copper retains its ground coverage, and the DC-input resistance model matches revision 506 at both mesh resolutions on both layers. [Reference coverage](trace-reference.json) · [Plane review](plane-review.json) · [DC-input comparison](dc-plane-comparison.json)

KiCad reports 464 open connections, zero geometry or schematic parity violations, and two inherited isolated-reference ERC warnings. The saved zone fills reproduce. The power board still requires routing and loaded startup and gate-response checks. [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
