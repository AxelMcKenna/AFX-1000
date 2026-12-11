# Negative 12 V watchdog timing capacitor

The TPS3431 watchdog N_U9 sits 1.20 mm closer along the board Y axis to its 33 nF C0G timing capacitor N_C2. The timing connection uses 1.93 mm of front copper, a 0.60 mm via with a 0.30 mm drill, and 1.20 mm of back copper. The N19 output-qualified signal shifts to In5.Cu locally to clear the watchdog routing.

KiCad reopened this board with 236 open connections. N_U9 pin 2 and N_C2 pad 1 joined, and all other physical pad groups matched the 237-open parent. Minimum foreign copper clearance across the edited conductors and watchdog lands is 0.20424 mm. The smallest measured distance from the edited drill edges to pad openings is 0.430 mm. Native refill and full board DRC are pending.

[Editable project](power_protection.kicad_pro) · [Parent revision](../README.md) · [Native connectivity](connectivity.json) · [Edited copper clearances](clearance.json)
