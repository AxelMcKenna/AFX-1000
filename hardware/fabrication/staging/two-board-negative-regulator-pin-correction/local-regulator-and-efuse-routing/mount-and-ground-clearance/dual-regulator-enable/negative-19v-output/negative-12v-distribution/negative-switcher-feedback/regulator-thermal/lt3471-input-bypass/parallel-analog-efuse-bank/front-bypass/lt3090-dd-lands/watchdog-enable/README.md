# Fan watchdog enable pull-up

F_R7, the 47 kΩ pull-up for the TPS3431 watchdog enable, moves from (85.5, 171.5) on the front to (55.0, 174.825) mm on the back. It connects F_U4 pin 3 to the pull-up and takes 3.3 V from the nearby supply via at (54.25, 171.0). The timing capacitor stays at F_C7. Its escape moves to make room for the enable trace. Both traces use conventional through vias.

KiCad verified 208 opens, one fewer than the parent. All other pad groups are preserved, including the two timing-capacitor terminals and the 3.3 V supply. The nearest modeled body clearance is 1.425 mm and the nearest back courtyard is 1.435 mm away. The minimum measured spacing from changed copper to unrelated fixed copper is 0.203 mm. All four mask and paste films clear the via drills. [Editable project](power_protection.kicad_pro) · [Pad groups](local-partitions.json) · [Placement](mechanical.json) · [Fixed copper](clearance.json) · [Manufacturing films](openings.json)

After local refill, ground covers each new trace centerline outside its terminal clearances. No retained trace in the watchdog region loses adjacent ground above the 0.0000001 mm² measurement threshold. On the 0.10 mm mesh, the modeled +19 V copper resistance from P_U7 to E_Q1 in this region changes from 0.4098 to 0.4195 mΩ at 85 °C. The model assumes six 35 µm copper layers and 25 µm via plating and excludes the rest of the board. Full-board DRC, thermal operating margin and remaining system connections still require verification. [Return fields](field.json) · [Retained traces](retained.json) · [Local copper model](rail-model.json)

[Negative-output overvoltage sense](negative-output-overvoltage-sense/README.md) connects N_U15 pin 6 and records the local reference-edge differences on the 207-connection board.

Full-board KiCad refill preserved all pad groups across 581 zone and rule-area objects. The reloaded layout has 208 open connections. Strict DRC recorded 0 other rule findings, 0 schematic-parity differences and 0 ignored checks. [Full-board DRC](full-drc.json) · [Refill and board hashes](native-refill.json)
