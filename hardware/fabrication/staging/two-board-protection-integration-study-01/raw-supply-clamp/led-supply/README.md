# Clamp LED supply across the positive regulator section

The shared clamp LED supply reaches N_R4 pin 1 on the refilled 254-open board. Reusing the original route would cross the P19_SET feedback trace on In5. The revised route crosses that section on other layers. Its last 19.62 mm use 0.32 mm tracks and the whole branch uses 8 conventional through-vias. The minimum spacing to fixed foreign copper is 0.209 mm and every new drill clears pad openings by at least 0.378 mm. [Layer changes and copper geometry](route.json) · [Clearance measurements](clearance.json)

Appending the copper objects in the route file before the final parenthesis of the parent board reproduces the recorded board hash. KiCad confirms 253 opens and exactly one new physical group connection. A fresh refill and full design-rule check are pending for the combined geometry. [Parent board](../power_protection.kicad_pcb)
