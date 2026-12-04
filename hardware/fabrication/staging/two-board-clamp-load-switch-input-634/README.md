# Clamp LED load-switch input

The 8.67 mm, 0.55 mm trace connects the raw 5 V input of the TPS22919 load switch N_U57 to the N_C97 and N_R95 branch. N_U57 supplies the clamp LEDs in the negative startup circuit. Removing a segment restores the previous pad groups. Further routing is required to connect this branch to the raw supply. [Layout](layout.json) · [Cut test](monitor-cut-0.json)

The route changes from front copper to In5 through one 0.30 mm drill. In1 and In6 provide the adjacent ground references. The nearest ground transfer bonded to both planes is 1.58 mm from the new via. The closest screened switching conductor on the route layers or either neighboring layer is 5.24 mm away. [Ground returns](ground-corridor-0.json) · [Switching clearance](switching-clearance.json)

KiCad reports 287 opens, zero geometry violations, zero schematic-parity issues and two existing ERC warnings. Independent refill reproduces the saved copper. Manufacturing and assembled startup tests remain pending. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
