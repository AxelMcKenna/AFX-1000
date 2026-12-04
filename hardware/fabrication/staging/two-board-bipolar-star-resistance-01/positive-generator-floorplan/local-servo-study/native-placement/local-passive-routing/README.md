# Local positive-regulator passives and first routing pass

This staged power-board layout moves sixteen existing parts around the shared OPA4192 and both LT3080 regulators. It preserves the schematic and both feedback networks. The native placement check compared each transformed pad and tested the moved component bodies and courtyards against surrounding captured geometry. The largest pad-transform rounding error was 0.00000030 mm.

The +19 V SET resistor P_R23 now sits 2.042 mm from P_U7 pin 4, measured between land centers. The +12 V SET resistor P_R28 sits 0.522 mm from P_U8 pin 2 on the opposite face. The new copper connects the latter pair in 5.811 mm with one via. Its SET capacitor P_C40 connects in 5.656 mm with one via. The +19 V compensation capacitor reaches the two op-amp lands in 3.104 mm and 6.044 mm.

KiCad connectivity confirmed thirteen new joins from the 370-open placement source. The resulting unrefilled design has 357 open connections. The route ledger lists native track lengths, widths, layers, vias, identifiers and the ten pending pairs from the initial twenty-three. Final pours, feedback and Kelvin routing, return-path geometry, the +12 V output copper and release DRC remain pending.

The binary patch applies to the exact twelve-part native placement in the parent directory. Its manifest records the verified forward and reverse file hashes. The placement and geometry ledgers retain the original and relocated footprints and the copper retired from the earlier servo layout.
