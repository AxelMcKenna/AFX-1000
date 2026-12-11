# Compact positive 12 V regulator trial

The trial places all 12 displaced packages and the six regulator feedback and bypass passives on the board. It adds 17, 13 and 12 plated transfers respectively for the regulator-to-drain, common-source and drain-to-connector paths. The two ground-plane layers are reserved. The compressed KiCad file contains the full native refill of 604 zones. Decompress it to restore the exact trial layout. [Native board](power_protection.kicad_pcb.gz) · [Verified KiCad footprint coordinates and courtyards](actual-placement.json) · [Via positions and copper regions](field.json) · [Board hashes](refill.json)

At 85 °C the full modeled copper path reaches 0.9978 mΩ at 0.03 mm mesh and 1.0090 mΩ at 0.05 mm mesh for the reference construction. The mixed-process result at 0.03 mm is 1.5339 mΩ, above the 1 mΩ allocation. The regulator-to-first-drain leg contributes 0.9603 mΩ to that result. [Layer construction, barrel assumptions and mesh convergence](current.json)

KiCad counted 346 opens and 204 other DRC findings. These include 115 dangling tracks, 25 copper clearance findings, 8 shorts and 4 courtyard overlaps. The trial remains unsuitable for fabrication or integration into the active carrier. [Full native DRC](drc.json)
