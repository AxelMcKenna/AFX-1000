# Startup-timer drill clearance at 228 opens

The [editable power-board project](power_protection.kicad_pro) moves the STARTUP_CT via to (162.945, 39.170) mm. Only the two connecting tracks and the via change from the [ground and edge repair](../README.md). All physical pad groups remain identical, and KiCad reopened the board with 228 missing connections. [Three-object delta](delta.json) · [Connectivity](native.json)

The closest new copper is 0.530 mm from a board edge and 0.248 mm from foreign copper. The smallest measured gap between this via drill and a plotted mask or paste opening is 0.201 mm. The Excellon export matches all 2,340 native holes. [Edge and copper clearance](clearance.json) · [Timer-via plotted gaps](timer-via-films.json) · [Via lands](lands.json) · [Mask and paste](openings.json) · [Drills](drill-export.json)

Full-board refill and whole-board DRC are in progress on this exact source.
