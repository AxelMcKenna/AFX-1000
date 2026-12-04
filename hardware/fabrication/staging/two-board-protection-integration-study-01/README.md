# Combined power protection routing trial

This KiCad project combines the positive 19 V output stage and disconnect timeout capacitor with four local connections. On the same physical layout KiCad counts 258 open connections before zone refill, down from 262 on the positive-stage and timeout-capacitor trial. The four new connections join the N19 summing amplifier, the N12 translator input, and the LTC4261 shunt and drain-sense inputs. The native connectivity check confirms every other physical land group is preserved. [KiCad project](power_protection.kicad_pro) · [Pad groups and board hashes](connectivity.json)

The trial retains the existing schematic. Its project dependencies match power revision 651. The positive-stage regulator loop and load return are under placement review. Copper-zone, design-rule, and fabrication checks for this combined trial remain pending. The [active board index](../../active/README.md) identifies the selected layout.
