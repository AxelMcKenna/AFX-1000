# Digital bulk capacitor to the 5 V solder lug

The new back-layer copper connects the positive terminal of the 4,700 µF bulk capacitor E_C24 to the E_J4 positive solder lug. Independent refill reproduced the saved copper. Removing this pour restored all prior pad groups and all prior zone fills. [Cut test](zone-cut.json)

The finest 0.05 mm sheet mesh estimates 5.54 mΩ for this branch at 35 µm copper and 20 °C, or 10.77 mΩ at 18 µm. At the historical 70 µm copper and 85 °C design point the estimate is 3.48 mΩ. The model excludes capacitor ESR and ESL, solder, barrel and wire resistance. The capacitor branch still requires a load-step check at the lug with actual capacitor ESR, connection inductance and assembled copper thickness. Current sharing and thermal performance of the eFuse bank also remain open. [Resistance model results](output-surface-resistance.json)

The front-and-back copper model estimates 1.88 mΩ from the retained E_U15 output to the back of E_J4 at 35 µm copper and 20 °C. This includes the lug barrel using an assumed 1.6 mm board thickness and 25 µm barrel plating. [Barrel and sheet model](layered-branch-resistance.json)

KiCad reports 285 opens, zero geometry violations, zero schematic-parity issues and two existing ERC warnings. The board remains in development. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
