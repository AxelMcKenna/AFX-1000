# Aligned positive 19 V MOSFET source banks

The candidate moves and rotates E_Q1 and E_Q2 so their three source lands face one another across 0.888 mm of clearance. A native solid front-layer zone spans all six source lands. It has no layer transfers. A 2.06 mm shift of E_C17 clears the E_Q2 courtyard. Five existing tracks and two vias on the gate-enable, power-good and ground circuits were removed for the placement.

E_Q1 source to E_Q2 source measures **0.09253 mΩ** at 85 °C, 70 µm copper and a 0.05 mm mesh, down from **3.23384 mΩ** on revision 638. That leaves 0.90747 mΩ of the complete 1 mΩ copper allowance for the input and output legs. The six model conditions and source hash are in `common.json`.

This intermediate placement has 292 native opens versus 283 on revision 638. The pull-down resistor still needs to join the common-source copper. The input, gate, enable, auxiliary supply, ground and power-good groups also need repairs. The native land check retained the net assignments and intended geometry across 74 moved copper, mask and paste land/layer combinations.

The patch is relative to the 638 power board. A forward and reverse application verified both source hashes. Only the new common-source zone received a native fill. Full design-rule, parity, refill and fabrication checks remain pending.
