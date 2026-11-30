# Negative 12 V controller bias supply

The LTC4261 internal regulator at N_U23 pin 7 now reaches its fault input at pin 22, the isolator supply at N_U24 pin 1 and the isolator bypass capacitor N_C40. The new branch measures 12.58 mm on F.Cu and In5.Cu. The N_U25 and N_U26 supply connections to this regulator remain open.

Power has 536 open connections. [Regulator connectivity](controller-bias.json) · [Copper and return coverage](plane-review.json) · [KiCad design-rule report](drc.json)
