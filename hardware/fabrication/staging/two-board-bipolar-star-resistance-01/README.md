# ±19 V and ±12 V disconnect copper resistance

The routed input and common-source copper on the +19 V disconnect total **4.321 mΩ** before the output reaches its header. The −19 V common-source copper alone measures **0.271 mΩ** in the same model. Each bipolar rail has a 1 mΩ allocation for its complete copper path. The existing +19 V copper exceeds that allocation. The −19 V input and output together have about 0.729 mΩ of the allocation available. [Revision 638 board](../two-board-n12-output-capacitor-638/power_protection.kicad_pcb) · [Original disconnect design](../../../electronics/rail_disconnect/README.md) · [Electrical budget, `normal_drop`](../../../electronics/rail_disconnect/generated/electrical-screens.json)

| Rail and section | Physical endpoints | Modeled resistance at 70 µm, 85 °C and 0.05 mm mesh |
| --- | --- | ---: |
| +19 V input | E_J1 pin 1 to all five E_Q1 drain lands | [1.0874 mΩ](p19-input.json) |
| +19 V common source | All three E_Q1 source lands to all three E_Q2 source lands | [3.2338 mΩ](p19-common.json) |
| −19 V common source | All three E_Q3 source lands to all three E_Q4 source lands | [0.2715 mΩ](n19-common.json) |
| +12 V common source | E_Q5 source lands to E_Q6 source lands | [0.2782 mΩ](p12-common.json) |
| −12 V common source | E_Q7 source lands to E_Q8 source lands | [0.2837 mΩ](n12-common.json) |

On revision 638 the ±12 V switch inputs and outputs remain open. After the common-source sections, the +12 V input and output together have 0.722 mΩ of copper allocation available, and the −12 V sections have 0.716 mΩ. The shortest front-land gaps from input header to switch and from switch to output header are 55.09 and 46.99 mm for +12 V, and 70.07 and 51.86 mm for −12 V. Each common-source section contributes about 0.04 mV at the 151 mA rail load screen. The separate bulk-capacitor branches connect to the protected header. [Measured land gaps](12v-disconnect-placement.json) · [Positive capacitor routing](../p12-output-feed-trials-01/README.md) · [Negative capacitor routing](../two-board-n12-output-capacitor-638/README.md)

A rigid placement sweep moved each 12 V MOSFET pair together with its isolated driver and six local passive components. It tested 96,500 combinations per rail at a 0.5 mm pitch and four quarter-turns, with the headers and other equipment in place. At both 0.15 and 0.20 mm envelope clearance, only seven +12 V combinations passed, all near the original position. The best cuts the two direct solder-land gaps by 1.19 mm combined. No −12 V position passed at either clearance. At the installed position, E_Q8 and M_C28 have a 0.035 mm gap between their native courtyard outlines and a 0.640 mm gap between their nominal F.Fab body outlines. The sweep screens captured envelopes, substrate and mounting holes. Sub-grid positions, changes to surrounding components, copper and installed tolerances remain outside it. [Positive placements](p12-switch-placement.json) · [Negative placements](n12-switch-placement.json) · [Reproduce the sweep](screen_12v_switch_placement.py)

The corrected front copper trial reduces the two +19 V sections to 2.5145 mΩ and passes native geometry and schematic-parity DRC. [Front copper trial](p19-spreading-trial/corrected/README.md)

The design also allocates 6 mΩ per hot MOSFET and screens a steady 26 mA load on each 19 V rail. With that load, the two measured +19 V sections contribute 0.1124 mV of modeled drop before the output copper, package, contacts and harness. Revision 638 has an open +19 V output and open −19 V input and output. Each end-to-end supply and ground loop still needs verification.

The first output searches placed a transfer at y=108.500 mm on the board cut, or 0.350 mm outside the cut. Both paths were rejected. A 0.60 mm via land needs its center at least 0.80 mm inside the outline to satisfy the 0.50 mm copper-to-edge clearance. [Output transfer edge checks](output-edge-review.json)

A later trial places the transfer 4.25 mm inside the board edge and connects all five output drain lands with a modeled 10.7466 mΩ from drain to header. [Protected output feed trial](p19-output-feed-trial/README.md)

A separate single-zone trial reduces the capacitor-to-header path from 6.9496 to 2.2287 mΩ. [Output capacitor and header trial](p19-bulk-header-trial/README.md)

The solver reads copper geometry and fills from the native board, samples 0.12, 0.08 and 0.05 mm meshes, and reports the board hash and KiCad version. It treats each package terminal as equipotential across its own physical solder lands. The model assumes eight uniformly spaced copper layers over a 1.6 mm board, 25 µm hole-wall plating, and uniform copper temperature. The two modeled stack cases use 35 µm copper at 20 °C and 70 µm at 85 °C. Actual stackup, current sharing inside each package, transient behavior and temperature rise still require verification.

Run from the repository root with the KiCad 10 Python bindings, NumPy, SciPy and Shapely. [Solver](verify_star.py)

The aligned positive switch trial joins the full E_J1-to-E_J3 path. Its three board-copper legs total 3.3681 mΩ under the 70 µm, 85 °C condition, including a 0.0885 mΩ common-source bridge. The offset switch placement reached 4.738 mΩ on the common leg alone. [Complete positive feed](p19-aligned-source-trial/complete-feed/README.md) · [Offset placement](p19-compact-placement-trial/README.md)

E_J1 and E_J3 mark the rail-disconnect circuit boundaries in the prototype. Final carrier verification must also trace the generator and load connections that extend beyond the modeled header lands. The design excludes external contact and harness resistance from its copper budget. [Rail-disconnect connection and voltage allocations](../../../electronics/rail_disconnect/README.md)

```sh
audit=hardware/fabrication/staging/two-board-bipolar-star-resistance-01
board=hardware/fabrication/staging/two-board-n12-output-capacitor-638/power_protection.kicad_pcb
PYTHONPATH=. python "$audit/verify_star.py" "$board" input /tmp/p19-input.json
PYTHONPATH=. python "$audit/verify_star.py" "$board" common /tmp/p19-common.json
PYTHONPATH=. python "$audit/verify_star.py" "$board" common /tmp/n19-common.json --rail N19
PYTHONPATH=. python "$audit/verify_star.py" "$board" common /tmp/p12-common.json --rail P12
PYTHONPATH=. python "$audit/verify_star.py" "$board" common /tmp/n12-common.json --rail N12
```
