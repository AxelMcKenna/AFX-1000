# Negative 12 V startup status

The N12_COMPLETE status line connects N_J1 pin 27 to the existing N_U39 pin 12 and N_U8 pin 5 group. One connection on N12_COMPLETE remains open. The 50.13 mm trace uses 0.26 mm copper and two 0.65 mm vias with 0.30 mm drills. [Pad connectivity](branch-connectivity.json) · [Layout](layout.json)

Ground covers the trace outside the connector and via clearances. Ground vias connect the corresponding reference layers within 3.19 mm of each new via. The adjacency check found no other signal tracks running within 0.8 mm at an angle of 10° or less for 2 mm or more. The DC-input copper geometry is unchanged. The DC-input model reproduced the previous resistances for all 253 port pairs on each sheet at both mesh pitches. [Reference coverage](trace-reference.json) · [Adjacency](adjacency.json) · [DC-input comparison](dc-plane-comparison.json)

KiCad reports 455 open connections, zero geometry or schematic-parity violations, and two inherited isolated-reference ERC warnings. The saved zone fills reproduce. The smallest measured via-drill edge clearance to the four plotted mask and paste layers is 0.120 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement check](placement.json)
