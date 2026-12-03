# Rail-disconnect fault status

The rail-disconnect fault status connects the groups containing E_J9 pin 4 and E_U23 pin 5. The new copper measures 159.15 mm. At three layer changes the signal switches ground reference planes. The nearest bonded ground via is within 1.61 mm at each change. The fourth layer change shares a continuous reference on In1.Cu around the signal via. The adjacent output undervoltage trace was adjusted between its original endpoints to follow the ground plane. Each trace has ground coverage outside its terminal antipads. [Route](layout.json) · [Ground returns](ground-corridor-0.json)

Opening one trace restores the preceding pad groups. KiCad reports 320 remaining open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. [Cut test](monitor-cut-0.json) · [DRC](drc.json) · [Connectivity and refill](connectivity.json)
