# Positive 19 V rail enable resistor

E_R4 moved beside the positive rail enable network on the front of the power board. A 0.52 mm trace joins pin 2 to the P19_ALLOW group containing E_R5 pin 1. Pin 1 reaches the master enable network through 1.35 mm of copper and one via. Three existing traces still meet at the former pin 1 position. The nearest modeled body is 1.15 mm away. [Placement](component-placement.json) · [Routing](layout.json) · [Courtyard clearances](courtyard-proof.json)

Both routes have continuous adjacent ground outside terminal clearances. The master enable via has a bonded ground return 2.82 mm away. Removing the new P19_ALLOW segment restores its previous pad groups. [Enable route](ground-corridor-0.json) · [Master enable return](ground-corridor-1.json) · [Cut test](monitor-cut-0.json)

Across both mesh pitches the largest modeled change in terminal resistance was 0.00 µΩ. All tested whole-plane terminal pairs retain connectivity at their sampled widths. [Local widths](all-local-widths.json) · [Supply widths](all-supply-widths.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 309 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. An independent refill reproduces the saved copper. Electrical, housing and manufacturing qualification remain open. [DRC](drc.json) · [Connectivity and refill](connectivity.json) · [Mask and paste](openings.json)
