# Negative startup supply and gate clamp

The gate clamp reaches N_U11 pin 6 from N_Q2 pin 3. The raw supply at N_J1 pin 3 reaches N_U16 pin 8 and N_U27 pins 1 and 5. Reloading the editable board in KiCad verifies all four joins and preserves every other physical pad group, reducing open connections from 258 to 254. The ramp remains open in this layout. [Connectivity and copper checks](checks.json)

The added routing has at least 0.208 mm clearance to fixed copper. The minimum measured gap between a new drill and a pad opening is 0.267 mm. The full refill and board-wide design-rule checks are pending. [KiCad project](power_protection.kicad_pro)
