# Paired positive disconnect traces at the negative summing via

The full-board check found 0.0404 mm clearance from the N19_SUM via to both P19_COMMON on In4 and P19_DRIVE on In5. Both 0.30 mm traces now follow the same shallow bend around the via. Against actual fixed copper, each layer has at least 0.219 mm clearance. The paths remain length matched at 7.087 mm each, an increase of 0.016 mm. [Edited copper and geometry](checks.json)

The saved board retains all physical pad groups and 258 open connections. It includes the digital-supply via correction. Full DRC and fresh zone checks are pending for this geometry. [KiCad project](power_protection.kicad_pro) · [Digital-supply via correction](../centered-via/README.md)

The variant with both ramp and clamp connections retains 256 opens after refilling the two affected ground pours. KiCad 10.0.8 reports zero other DRC violations, zero schematic mismatches and zero ignored checks on that variant. [Exact copper edit](ramp-clamp-edit.json) · [Refill and board identity](ramp-clamp-refill.json) · [Full DRC report](ramp-clamp-drc.json)
