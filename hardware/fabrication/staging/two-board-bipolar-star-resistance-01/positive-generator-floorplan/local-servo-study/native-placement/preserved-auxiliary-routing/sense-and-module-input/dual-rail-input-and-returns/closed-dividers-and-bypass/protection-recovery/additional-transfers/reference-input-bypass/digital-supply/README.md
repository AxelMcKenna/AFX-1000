# Precision reference digital supply

A 0.4 mm feed joins the REF5025E input bypass to the 5 V converter output group. KiCad reload finds P_U4 VIN and EN, P_C30 pin 1, P_L20 pin 2, E_J11 and the other eighteen lands on the same copper group. The route is 45.828 mm long and uses three 0.60/0.30 mm through vias. All trace ends connect. The pre-refill count falls from 291 to 290.

The sheet and plated-barrel calculation in feed-resistance.json covers the added sections between their native attachment points at 85 °C. Apply supply-feed.patch after reference-bypass.patch to reconstruct the board. Full-board refill and geometric DRC on the integrated layout remain pending.
