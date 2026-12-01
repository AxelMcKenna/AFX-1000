# N19 controller reference trial 01

Engineering trial based on [two-board-startup-control-500](../two-board-startup-control-500/). Fabrication selection remains with the parent revision.

A separate 0.55 mm controller-reference trace connects N_R69 pin 1 to the local negative-controller copper. The load-current path still requires routing. The new trace parallels PWR_N19_POST_NF for 2.40 mm at a 0.227 mm edge gap. Its via removes 0.0351 mm² of ground-plane overlap beneath N_C7 pin 2. Both areas need review before selection. KiCad reports 473 open connections, zero schematic parity differences and two inherited ERC warnings.

KiCad found zero board-rule violations. Native named-pad connectivity and a fresh zone refill confirm the intended connection. Mask and paste measurements are recorded in openings.json.
