# Negative 12 V reset pull-up

The 47 kΩ pull-up N_R83 moved to the back near the negative-rail reset circuit. Pin 2 reaches the N12_BIAS_RESET_N group through 4.45 mm of copper and one via. Pin 1 reaches the existing N12_INTVCC supply through a 7.23 mm trace. The move removes both segments of the old supply stub. The nearest modeled body is 5.55 mm away. [Placement](component-placement.json) · [Layout](layout.json)

Removing the new reset connection restores its previous pad groups. Removing the new supply connection isolates only resistor pin 1. The layer transition has a bonded ground via 2.83 mm away, and the adjacent ground covers the new traces outside their terminal antipads. [Reset cut](monitor-cut-0.json) · [Supply cut](bias-supply-cut.json) · [Ground coverage](ground-corridor-0.json)

KiCad reports 306 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. An independent refill reproduces the saved copper. Reset sequencing, housing fit and manufacturing qualification still require verification. [DRC](drc.json) · [Connectivity](connectivity.json) · [Assembly openings](openings.json)
