# Negative 12 V output feed trials

Both layouts connect bulk capacitor E_C16 pad 2 to output header E_J3 pad 5. Each one passed a saved-fill connectivity check and KiCad 10.0.8 schematic parity. Each closed one connection. Both are retained for comparison while a more direct path is assessed.

| Trial | Parent revision | Added copper | Remaining opens | Modeled terminal resistance |
|---|---:|---|---:|---:|
| inner-traces | 636 | 9.91 mm of trace across In2 and In5 with one transfer via | 284 | 94.68 mΩ |
| inner-pour | 637 | A 3 mm nominal pour on In4, with no added drill | 283 | 103.95 mΩ |

Resistance covers the full copper path between the front annuli of E_C16 and E_J3. The table uses the finest sampled mesh of 0.05 mm, 70 µm copper at 85 °C, and 25 µm barrel plating. The estimates vary with mesh spacing. Each trial includes the results for three spacings and two copper conditions. Connector contacts, capacitor ESR and solder are outside the model.

Open either trial's power_protection.kicad_pro to inspect its board alongside the corresponding parent schematic and board rules. The active power layout remains revision 637 as of this comparison.
