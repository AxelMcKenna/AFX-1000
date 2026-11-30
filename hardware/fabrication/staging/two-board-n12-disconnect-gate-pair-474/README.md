# Negative 12 V disconnect gate pair

Both MOSFET gate pads now reach the 22 Ω resistor E_R25 and pull-down E_R26. The new 9.67 mm gate trace stays on F.Cu. Driver E_U4 pin 5 returns to both common-source pads through the existing source network. [Gate and source connectivity](gate-connectivity.json) · [Trace spacing](adjacency.json)

The common-source bridge keeps its 2.40 mm width. Its endpoint at E_Q8 moved inward by 0.125 mm. The two source connections at that package widened from 1.20 to 1.38 mm. The six physical source pads retain their copper contact, and the copper between the source-pad centers is preserved. [Measured source copper](source-copper.json)

KiCad 10.0.8 reports 525 open connections, zero geometry violations and zero schematic parity findings. The saved copper refill repeats, and the isolation midlines remain clear. Switching timing and loaded operation remain unverified. [Native connectivity](connectivity.json) · [Design-rule report](drc.json) · [Plane changes](plane-review.json)
