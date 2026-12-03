# Fan-controller crystal routing

F_U1 now connects to both terminals of the 4 MHz F_X1 crystal and its two 15 pF load capacitors. The added XTAL1 and XTAL2 traces measure 10.59 mm and 10.24 mm. Both oscillator nets use F.Cu with no vias. In1.Cu ground covers the added traces. Cutting either connection separately restores the previous pad groups for that net. [Oscillator copper](oscillator-connections.json) · [XTAL1 and XTAL2 routes](layout.json)

The crystal specifies a 12 pF load. The two fitted capacitors contribute 7.5 pF in series, and the circuit design assumes 4.5 pF additional effective stray capacitance. Drive level, startup and frequency tolerance still require measurements on the assembled board. [Fan-controller BOM](../../../qualification/boards/fan_health/circuit/bom.csv)

The fan run and watchdog signals retain their pad groups. The relocated watchdog layer transition has a bonded ground via 2.09 mm away. KiCad reports 327 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. [Ground return](ground-corridor-3.json) · [DRC](drc.json) · [Connectivity and refill](connectivity.json)
