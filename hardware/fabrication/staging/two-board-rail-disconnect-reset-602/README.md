# Rail-disconnect reset inputs

E_U21 pins 5 and 11 share a 4.49 mm reset trace on the back of the board. E_U21 pins 10 and 12 remain connected by the inverted fault signal. Each layer change on that signal has a bonded ground via within 2.70 mm. [Route and endpoints](layout.json) · [Reset ground coverage](ground-corridor-0.json) · [Inverted fault ground coverage](ground-corridor-1.json)

Opening one trace restores the preceding pad groups. KiCad reports 319 remaining open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. [Cut test](monitor-cut-0.json) · [DRC](drc.json) · [Connectivity and refill](connectivity.json)
