# Fan tachometer input

The 1 kΩ series resistor F_R16 sits on the back of the board near the MCU input. The copper between F_R16 pin 2 and F_U1 pin 10 now measures 1.34 mm, down from 92.21 mm. The buffered signal trace keeps at least three trace widths of edge clearance from the watchdog fault clock, with continuous ground beneath both signal sections. [Switching-net clearance](switching-clearance.json)

The other resistor pad connects to the buffered tachometer output on F_U3 pin 6. [KiCad verification script](verify_tachometer.py) · [Pad and trace measurements](series-link.json) · [Placement](component-placement.json) · [Ground returns](ground-corridor-0.json)

KiCad reports 322 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. Opening the buffered signal trace reproduces the previous pad groups. [DRC](drc.json) · [Connectivity and refill](connectivity.json) · [Cut test](monitor-cut-0.json)
