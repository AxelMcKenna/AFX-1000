# Positive 19 V source-divider input

The [editable KiCad project](power_protection.kicad_pro) connects P_R304 pad 1 on the 324 kΩ divider to the existing PWR_P19_SRC group at P_R24 pad 1. The regulator output, external sense connection and protection-device source routing retain their existing physical connections. The native board reopened with 228 open connections. The [229-open parent](../README.md) and candidate differ by one pad-group join. [Pad-group comparison](connectivity.json)

The 0.25 mm sensing branch runs 90.27 mm. Six through vias use 0.60 mm lands and 0.30 mm drills. Across the new tracks and vias, native copper outlines gave 0.282 mm minimum foreign-copper clearance and 0.258 mm minimum drill-to-pad-opening clearance. Removing each via and the longest new track on each routed layer independently disconnected the divider input. Restoring each item reconnected it. [Route geometry](route.json) · [Measured clearances](clearance.json) · [Independent cuts](cuts.json)

A local In6.Cu ground zone extends beneath the divider input and its escape, overlapping 5.42 mm² of existing ground. Its outline clears foreign copper by 0.281 mm. Full refill, ground coverage, whole-board DRC and plotted film checks are pending for this candidate.
