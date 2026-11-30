# Negative 12 V disconnect gate drive

The Si8751 isolated driver E_U4 pin 8 reaches the 22 Ω gate resistor E_R25. Its other terminal reaches E_Q8 gate pin 2 and the pull-down E_R26. Driver pin 5 returns to the common source pads of E_Q7 and E_Q8 and to E_R26 pin 2 through a 0.38 mm trace on In5.Cu. Four 0.30 mm drills carry the drive, gate and source connections between layers. E_Q7 gate pin 2 still needs its gate feed. [Gate connectivity](gate-connectivity.json) · [Plane changes](plane-review.json) · [Trace spacing](adjacency.json)

KiCad 10.0.8 reports 526 open connections, zero geometry violations and zero schematic parity findings. Repeating the copper refill reproduces the saved fills. All reviewed isolator midlines remain clear. Gate timing, fault turnoff and loaded operation remain unverified. [Native connectivity](connectivity.json) · [Design-rule report](drc.json) · [Isolation review](isolation-midlines.json)
