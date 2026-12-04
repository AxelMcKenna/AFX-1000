# Negative 12 V output feed trials

The three layouts connect bulk capacitor E_C16 pad 2 to output header E_J3 pad 5. Each one passed a saved-fill connectivity check and KiCad 10.0.8 schematic parity. Each closed one connection. They are retained for comparison as alternative return paths are evaluated.

| Trial | Parent revision | Added copper | Remaining opens | Modeled terminal resistance |
|---|---:|---|---:|---:|
| inner-traces | 636 | 9.91 mm of trace across In2 and In5 with one transfer via | 284 | 94.68 mΩ |
| inner-pour | 637 | A 3 mm nominal pour on In4, with no added drill | 283 | 103.95 mΩ |
| four-transfers | 637 | Five copper pours and four 0.30 mm transfer vias | 283 | 9.16 mΩ |

The direct four-transfer route reduces the modeled resistance by more than 85 mΩ compared with either shorter addition. It removes some adjacent ground under existing conductors. The measured losses include 0.0013 mm² beneath E28_ANA_FOLLOW on In3.Cu, 0.2363 mm² beneath PWR_N12 on In2.Cu. The active layout reserves these ground paths. [Filled copper comparison](four-transfers/fill-effects.json)

Resistance covers the full copper path between the front annuli of E_C16 and E_J3. The table uses the finest sampled mesh of 0.05 mm, 70 µm copper at 85 °C, and 25 µm barrel plating. The estimates vary with mesh spacing. Each trial includes the results for three spacings and two copper conditions. Connector contacts, capacitor ESR and solder are outside the model.

Open either trial's power_protection.kicad_pro to inspect its board alongside the corresponding parent schematic and board rules. The active power layout remains revision 637 as of this comparison.
