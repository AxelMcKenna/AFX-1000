# Clamp switch input bypass

N_C97 now sits behind N_U57. The routed 5 V path between their pin centers drops from 21.10 mm to 7.00 mm. The two ground pins connect through 2.46 mm of copper and a shared through via. These lengths are planar and exclude vertical barrel travel. Moving the capacitor removes its previous supply via and branch. [Trace measurements](bypass-lengths.json)

The capacitor clears the nearest modeled component body by 6.78 mm and the nearest KiCad courtyard by 1.92 mm. The installed height estimate comes from existing back-side parts with the same footprint. Supplier registration and assembly fit still need confirmation. [Placement](component-placement.json) · [Drill clearances to plotted mask and paste](openings.json)

KiCad reports 282 opens, zero geometry or schematic-parity findings and two existing ERC warnings. Opening each new trace isolates only its capacitor pad. A fresh zone fill reproduces the saved copper. [Trace cuts](capacitor-cuts.json) · [Physical lands](physical-lands.json) · [Connectivity](connectivity.json) · [DRC](drc.json) · [Plane changes](fill-effects.json)

With KiCad’s Python bindings available, run `PYTHONPATH=. python hardware/fabrication/staging/two-board-clamp-input-bypass-640/verify_placement.py` from the repository root to compare the physical lands and independently refill every power-board zone. [Verification script](verify_placement.py)

The [previous power revision](../two-board-n12-overvoltage-reference-639/README.md) records the negative 12 V overvoltage-reference route and its ground-return checks.
