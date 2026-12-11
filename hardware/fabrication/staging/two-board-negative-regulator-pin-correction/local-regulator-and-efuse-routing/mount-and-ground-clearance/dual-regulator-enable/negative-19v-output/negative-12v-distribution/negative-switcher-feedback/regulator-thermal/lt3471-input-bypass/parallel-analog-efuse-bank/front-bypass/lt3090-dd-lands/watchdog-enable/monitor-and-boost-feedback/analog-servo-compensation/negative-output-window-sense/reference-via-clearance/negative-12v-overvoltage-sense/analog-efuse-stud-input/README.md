# Analog eFuse stud input

The editable KiCad board joins the M3 analog source stud E_J10 to the VIN bank of E_U13, E_U14 and E_U32. It closes one physical pad group, taking this branch from 202 to 201 pending connections. The other pad groups, including the enable and fault circuits, retain their connectivity. The protected output to E_J3 and the E_C20 bulk reservoir still require routing.

Four 0.70 mm front copper spokes leave the northern stud land. Four off-pad plated vias at the stud and five at the device bank connect the In4 and In6 input copper. Each new via uses a 0.60 mm land and a 0.30 mm drill. E_R100 moves 0.04 mm left and 0.29 mm up, with 0.45 mm courtyard clearance to E_C42. Ground tracks between existing capacitor ground barrels on In1 and In5 and a local In6 ground area preserve the return for the moved follower pull-down.

## Native and assembly checks

KiCad 10.0.8 refilled all 592 zones. The saved board has zero design-rule violations and zero schematic parity violations. The 201 outstanding connections appear in the full DRC report. Reopened native groups agree with the local refill and the intended single merge. The four plotted soldermask and stencil layers have zero intersections with via drills. The minimum front drill-to-opening distance is 0.11669 mm and the back minimum is 0.105 mm. All nine added vias have at least 0.356 mm between their drill edge and a component opening. The edited fixed copper has at least 0.210 mm of clearance to unrelated copper.

## Power and reference checks

The modeled stud-to-bank copper resistance is 1.6805 mΩ for equal current in the three branches, or 2.0163 mΩ with E_U13 alone during startup. The calculation uses the native copper, a 3 mm radius stud contact, 70 µm foil at 85 °C, a 25 µm plated via wall, and an assumed 1.52 mm span with evenly spaced copper layers. The finest input mesh is 0.05 mm. The physical stackup and plating need fabrication confirmation. The output path and its contribution to the complete current-sharing budget remain open.

The capacitor-return transfer model falls from 5.4275 to 5.0947 mΩ on a 0.08 mm grid. The existing input fuse-to-MOSFET path rises from 9.9361 to 9.9481 mΩ on a 0.17 mm grid. The stud spokes have continuous adjacent reference outside their land and via transitions, and the rerouted pull-down has adjacent ground up to its existing transition. The reference-field report records local boundary changes on neighboring conductors. These resistance figures are calculations on copper geometry.

The source ledger contains the exact reversible edits against the parent board before filling. Use `python3 replay_input.py source-ledger.json ../power_protection.kicad_pcb new.kicad_pcb` for an independent source replay, followed by a native refill. After KiCad removed the filled polygons and serialized both files, the independent replay and the published board had identical SHA-256 hashes. The saved board in this directory contains the completed native refill.
