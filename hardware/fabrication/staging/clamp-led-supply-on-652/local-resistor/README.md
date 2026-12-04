# Negative 12 V clamp LED resistor placement

N_R11 now sits beside the N_U11 optocoupler input. A 2.96 mm front-layer trace connects its anode to N_R11 pin 2. The pins were previously 115.55 mm apart. The shared supply still reaches N_R11 pin 1 through a new 0.28 mm branch and one conventional 0.60 mm via. Moving the resistor also allowed removal of four obsolete trace segments at the old site. [Editable KiCad project](power_protection.kicad_pro)

The nearest front courtyard belongs to N_C50, with a 0.185 mm gap. The minimum spacing to foreign fixed copper on the edited objects is 0.208 mm, and the new drill edge clears the closest pad opening by 1.599 mm. Reloading the board verifies 265 opens, one fewer than the preceding supply routing trial, with every other physical land group preserved. Zone refill, full design-rule checks and assembly film checks remain pending. [Placement and route measurements](checks.json) · [Parent supply route](../README.md)
