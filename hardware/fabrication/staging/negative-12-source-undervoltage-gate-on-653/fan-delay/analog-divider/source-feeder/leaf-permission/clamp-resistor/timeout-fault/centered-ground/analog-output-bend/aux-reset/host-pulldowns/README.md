# Host run-signal pull-downs

The 47 kΩ pull-downs N_R61 and N_R78 now sit on the back of the board beside the receiving pins of isolators N_U19 and N_U24. The negative 19 V run-signal branch is 4.26 mm long and the negative 12 V branch is 1.60 mm. Each uses one 0.60 mm through via with a 0.30 mm drill. Each ground pad connects to an existing ground via. Their nearest same-side courtyards clear by 0.51 mm and 0.66 mm respectively.

KiCad reopened the board with 237 open connections. The two intended receiving-pin groups joined and all other physical pad groups matched the 239-open parent. Minimum measured clearance to foreign copper, including the moved lands, is 0.2342 mm. The edited drill edges clear the nearest pad opening by 0.1295 mm. The Excellon check matched all 2,308 native holes, and all 2,102 vias clear the surface-mount lands.

Full refill and board-wide DRC on this revision are pending. [Editable project](power_protection.kicad_pro) · [Parent](../README.md) · [Connectivity](connectivity.json) · [Placement](placement.json) · [Copper clearance](clearance.json) · [Via lands](via-lands.json) · [Excellon drill export](drills.json) · [Ground reference before refill](ground-reference-before-refill.json)
