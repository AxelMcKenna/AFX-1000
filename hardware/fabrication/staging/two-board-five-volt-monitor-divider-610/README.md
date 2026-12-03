# Regulated 5 V monitor divider

M_R85 moved to the back of the power board. A 1.64 mm connection joins the regulated 5 V overvoltage divider base to the pad group containing M_R83 pin 2. A 7.27 mm back-layer trace reuses the existing output via to preserve the filtered comparator connection. The nearest modeled body is 2.12 mm away. [Placement](component-placement.json) · [Routing](layout.json) · [Courtyard clearances](courtyard-proof.json)

Both routes have continuous adjacent ground outside terminal clearances. The layer transitions have bonded ground connections within 3 mm. [Divider return](ground-corridor-0.json) · [Filter return](ground-corridor-1.json)

Removing one divider segment restores its previous pad groups. Across both mesh pitches the largest modeled change in terminal resistance was 59.46 µΩ. On both DC inlet planes, the 1 mm and 2 mm wide paths at the divider detour outside the original 4.5 mm radius. The original probe pairs reconnect within radii of 5.0 mm and 5.5 mm respectively. All tested whole-plane terminal pairs retain connectivity at their sampled widths. [Local detour](divider-inlet-detour.json) [Divider cut](monitor-cut-0.json) · [Supply widths](all-supply-widths.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 311 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. An independent refill reproduces the saved copper. Electrical, housing and manufacturing qualification remain open. [DRC](drc.json) · [Connectivity and refill](connectivity.json) · [Mask and paste](openings.json)
