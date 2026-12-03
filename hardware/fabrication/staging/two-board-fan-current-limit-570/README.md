# Fan current-limit resistor

F_R301 now connects to F_U301 pin 5. The resistor sits on the rear face by the controller, with 0.81 mm of signal trace and a 0.39 mm ground trace to a local via. The nearest component body is 4.84 mm away. [Layout](layout.json) · [Placement](component-placement.json)

Ground covers the signal route outside its terminal antipads. The return via is 1.88 mm from the signal via. The supply pours retain their area and continuity. An independent refill reproduced the copper and all intended pad groups. [Ground return](ground-corridor-0.json) · [Plane comparison](planes.json) · [Connectivity](connectivity.json)

KiCad reports 356 open connections, zero geometry or schematic parity violations, and two inherited ERC warnings on the negative-source isolators. Full routing, enclosure fit and manufacturing qualification remain open. [Design rules](drc.json) · [Electrical rules](erc.json)
