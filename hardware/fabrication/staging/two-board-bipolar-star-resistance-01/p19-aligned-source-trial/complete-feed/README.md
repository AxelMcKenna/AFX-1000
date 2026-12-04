# Copper from the positive 19 V input header to the output header

This partial board aligns E_Q1 and E_Q2 and routes the full power path through both MOSFET footprints. Each leg was solved on the same KiCad source. The complete board-copper resistance is **3.368 mΩ** at 85 °C, 70 µm copper and a 0.05 mm mesh.

| Board copper | Resistance |
| --- | ---: |
| E_J1 pin 1 to the five E_Q1 drain lands | 0.957 mΩ |
| Three E_Q1 source lands to the three E_Q2 source lands | 0.089 mΩ |
| Five E_Q2 drain lands to E_J3 pin 1 | 2.323 mΩ |
| E_C4 positive to E_J3 pin 1, measured separately | 1.365 mΩ |

The three series legs exceed the 1 mΩ copper allocation by 2.368 mΩ. Their calculated drop is 87.6 µV at the 26 mA nominal load and 3.37 mV at 1 A. MOSFET, wire, solder and connector contact losses are additional. Each leg report contains all six copper, temperature and mesh conditions.

The layout moves E_Q1, E_Q2, E_C17 and E_R2. The gate pull-down joins the new source and gate banks. The input uses front, In5 and back copper, including five added plated transfers at E_J1 and ten at E_Q1. The output uses front, In3 and back copper. Eleven new plated transfers each contact at least two modeled output zones. Seven noncontributing output drill locations were removed from the earlier routing candidate.

Across all 34 new transfers, the smallest hole-edge clearance to a native component mask or paste shape is 0.240 mm. This screen uses pad geometry. The assembly supplier's finished hole, solder mask registration and stencil tolerances remain unverified.

The patch applies to power revision 638 from the repository root. Applying and reversing it reproduced the candidate and parent board hashes. The 80 moved land/layer geometries and their intended net assignments are preserved. All original physical pad groups are intact, and the MOSFET output now joins E_C4 and E_J3. Native open count changes from 283 to 284. This board uses selected native fills. PCB release remains blocked by the resistance result and pending complete refill, DRC, return-path and manufacturing checks.
