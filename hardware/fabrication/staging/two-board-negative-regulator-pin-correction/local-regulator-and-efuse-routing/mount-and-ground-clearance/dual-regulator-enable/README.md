# Negative-regulator enable supply

The filtered digital 5 V rail at P_L20 pin 2 now supplies SHDN pin 6 on both LT3090 regulators. The route also connects the existing local supply group at P_C30. A shared branch on In2 feeds the two enables, with four 0.60/0.30 mm through vias and 0.24 mm traces. The source joins the existing filtered rail at a split track. [Editable project](power_protection.kicad_pro) · [Route](plan.json)

KiCad reopened the board at 216 opens, down from 218, with precisely the two intended physical pad-group joins. The closest changed copper measures 0.220 mm from a foreign pad, track or via. The nearest new via drill edge is 0.391 mm from a component mask or paste opening. Complete post-refill DRC, return coverage, regulator thermal validation and manufacturing review remain open. [Connectivity](partitions.json) · [Native clearance](clearance.json)

[Low-range negative feedback](low-range-negative-feedback/README.md) closes the LT3471 inverting divider and reduces the native count to 215.

After native refill and reopen, KiCad found 216 open connections. Full-board DRC reported 1 other findings, 0 schematic-parity differences and 0 ignored checks. The largest enable-route centerline length without bonded adjacent ground beyond its via clearances was 0.0000 mm. The minimum plotted via-drill edge clearance across mask and paste was 0.105 mm. [DRC](full-drc.json) · [Refill](native-refill.json) · [Return coverage](refilled-reference.json) · [Mask and paste](openings.json) · [Drill export](drill-export.json)
