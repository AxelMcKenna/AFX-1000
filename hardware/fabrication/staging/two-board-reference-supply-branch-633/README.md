# Six-volt input branch for the voltage reference

The 44.51 mm, 0.50 mm trace joins the ADR4550 reference input and its local bypass capacitor (P_U21 pin 2 and P_C253 pin 1) to the LT3045 input group at P_U22. Removing a segment restores the original two pad groups. The buck output group at P_L23 and its capacitors still needs a separate connection to supply this net. [Layout](layout.json) · [Cut test](monitor-cut-0.json)

Three 0.30 mm drills carry the branch between layers. One transition shares the same inner ground plane. At the other two transitions, the nearest bonded ground transfer is within 0.87 mm. Adjacent ground covers the trace outside the terminal antipads. The closest screened switching conductor on the route layers or either neighboring layer is 1.81 mm away. [Ground returns](ground-corridor-0.json) · [Switching clearance](switching-clearance.json)

The refill reduces ground overlap at the edge of one existing +19 V conductor by 0.0000112 mm². Its centerline coverage is preserved. The affected edge lies within 2.72 µm of the remaining ground polygon. The board uses a 5 µm arc approximation. The DC sheet model gives the same sampled supply-terminal resistances at both mesh pitches. [Reference detail](reference-edge-detail.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 288 opens, zero geometry violations, zero schematic parity issues and two existing ERC warnings. Independent refill reproduces the saved copper. Fabrication qualification and reference-noise measurements remain pending. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
