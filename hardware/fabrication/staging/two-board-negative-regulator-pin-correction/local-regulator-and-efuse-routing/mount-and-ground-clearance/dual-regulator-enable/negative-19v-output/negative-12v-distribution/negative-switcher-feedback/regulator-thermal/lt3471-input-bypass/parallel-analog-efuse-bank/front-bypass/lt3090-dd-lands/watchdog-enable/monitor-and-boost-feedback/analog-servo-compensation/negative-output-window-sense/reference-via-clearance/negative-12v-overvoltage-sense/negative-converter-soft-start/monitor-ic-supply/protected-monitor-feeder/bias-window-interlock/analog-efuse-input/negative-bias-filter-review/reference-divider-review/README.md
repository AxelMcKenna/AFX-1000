# Negative overvoltage reference divider

Rotating M_R20 on the component face and moving its center 0.25 mm connects its reference input to M_R15 pin 1. Its high-impedance divider trace shortens from 7.83 mm to 4.52 mm. On the combined board, removing the new reference via restores all 196 parent pad groups. Reinstalling it restores the 195-open layout. The resistor retains both original pad UUIDs and schematic nets. Full-board and manufacturing verification of this combined layout is pending.

[Connectivity check](native.json) · [Changed routes and placement](delta.json) · [Board object changes](ledger.json)

[Editable KiCad project](power_protection.kicad_pro) · [195-open board layout](power_protection.kicad_pcb)
