# Negative 19 V feedback divider

The two 330 kΩ divider resistors now sit together on the back of the board. A 2.59 mm trace connects the high-impedance midpoint directly between P_R34 and P_R35. An 88.62 mm feed reconnects P_R34 to the filtered DAC setpoint at P_C50. Each section has a continuous adjacent ground reference outside terminal clearances. [Layout](layout.json) · [Return paths](trace-reference.json)

Removing the midpoint trace separates the two resistors. Removing the setpoint via disconnects P_R34 from P_C50 while preserving the connection from P_C50 to P_U10 pin 4. The minimum projected clearance from the divider routing to checked switching copper is 1.19 mm. [Connectivity tests](divider-cut.json)

P_R34 has 0.38 mm of modeled clearance to the nearest component, P_R35. Its mounting side and height envelope are unchanged. Housing fit and regulator response still require verification. [Placement](component-placement.json)

KiCad reproduced the saved fills. The power board has 374 open connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [DRC](drc.json) · [ERC](erc.json) · [Mask and paste](openings.json)
