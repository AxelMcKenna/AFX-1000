# Analog source supervisor divider

E_R123, E_R124 and E_C53 sit together near E_U18 pin 5. The filter capacitor reaches the supervisor through 6.68 mm of back-side trace. The three sense branches use no vias. The closest courtyard gap is 0.180 mm. The physical pad positions and courtyards match the edited footprints.

KiCad reopened the board with 244 open connections, down from 245. The supervisor input joined the intended three-pad filter group. Every other physical pad group was preserved after accounting for the three footprint moves. The divider input at E_R123 pin 1 still needs its 5 V feed. Full-board DRC is pending on the refilled board.

The 54 edited copper objects have at least 0.200550 mm clearance to other fixed copper. The closest new drill edge is 1.247 mm from a pad opening. The global land check found no through-via overlaps with SMD or paste-target lands across 2,081 vias. [Local clearance](clearance.json) · [Via and land check](lands-raw.json)

[Editable KiCad project](power_protection.kicad_pro) · [Native pad groups and board hashes](preflight.json) · [Mechanical measurements](mechanical-raw.json) · [Moved pads](lands-raw.json) · [Parent board](../README.md)

KiCad refilled all 540 copper zones and reopened the saved board with 244 opens. Every physical pad group matched the board before refill. [Independent refill report](native-refill.json)
