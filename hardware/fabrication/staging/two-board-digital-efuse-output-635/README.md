# Digital eFuse output to the 5 V solder lug

The new front-layer copper connects E_U15 output pins 6 and 11 to the E_J4 positive solder lug. Independent refill reproduced the saved copper. Removing this pour restored all prior pad groups and all prior zone fills. [Cut test](zone-cut.json)

The finest 0.05 mm sheet mesh estimates 1.71 mΩ for this branch at 35 µm copper and 20 °C, or 3.32 mΩ at 18 µm. At the historical 70 µm copper and 85 °C design point the estimate is 1.07 mΩ. The model excludes the device package, solder and wire. Current sharing among parallel eFuses, hot resistance and thermal performance still require verification across the completed bank. [Resistance model results](output-surface-resistance.json)

KiCad reports 286 opens, zero geometry violations, zero schematic-parity issues and two existing ERC warnings. The board remains in development. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
