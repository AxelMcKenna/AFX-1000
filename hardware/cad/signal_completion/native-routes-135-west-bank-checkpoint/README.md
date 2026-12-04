# Signal board with the LED driver serial link

This editable checkpoint connects D_U3001 pin 29 to D_U3002 pin 4. KiCad 10.0.8 reports zero unconnected items, zero design-rule violations, and zero ignored checks. Schematic parity identifies the unplaced ESS ES9292QPRO at A_U201. Its 41 assigned terminals occupy 30 nets. [KiCad project](signal_main.kicad_pro) · [PCB](signal_main.kicad_pcb) · [Native DRC](drc.json) · [Codec terminals](unplaced.json)

The layout adjusts both LED drivers and three nearby resistors. The west bank of D_U3001 has revised pin escapes and through-via locations. A single ground via serves the receiver return at D_U3002. The additional ground-reference and corner checks are in progress. [Parent layout](../native-routes-134/README.md) · [Active hardware selection](../../../fabrication/active/README.md)

Board SHA-256 is `4d6ec7d3a7a86daf97a48d285fc3292df8f2cee8e8b947b9ade6349c62bdcc48`. The DRC report was generated against these board bytes with `kicad-cli pcb drc --schematic-parity --format json`.
