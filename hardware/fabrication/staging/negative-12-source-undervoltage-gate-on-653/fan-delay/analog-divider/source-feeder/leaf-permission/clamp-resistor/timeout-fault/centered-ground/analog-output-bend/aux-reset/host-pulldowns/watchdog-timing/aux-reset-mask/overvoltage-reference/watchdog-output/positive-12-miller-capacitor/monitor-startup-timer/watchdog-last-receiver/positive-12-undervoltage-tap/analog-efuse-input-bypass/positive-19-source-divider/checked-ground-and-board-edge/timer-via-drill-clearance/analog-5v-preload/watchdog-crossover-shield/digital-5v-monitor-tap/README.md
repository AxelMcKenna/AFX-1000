# Digital 5 V overvoltage monitor tap

M_J1 pin 1 now reaches M_R95 pin 1, the input to the digital 5 V overvoltage divider. The 0.25 mm sense trace runs 1.48 mm on the back and 10.32 mm on the front. Its through via has a ground stitch 0.91 mm away. The stitch contacts both filled reference layers. The reference covers the trace centerline outside the supply via and connector clearance openings. The connector and divider still need a connection to the main digital 5 V rail.

KiCad reopened the board with 226 open connections. Removing the signal via or cutting the route between its terminals restores the 227-open parent. Two short terminal segments share copper with the connector land or via annulus. Cutting each terminal’s pair of overlapping segments independently also restores the parent. Reinserting the copper restores all candidate pad groups. The minimum fixed-copper clearance for this edit is 0.2335 mm. All 2,342 exported drill hits matched the native board. Via drill edges clear the plotted mask and paste openings by at least 0.1050 mm.

KiCad refilled all 546 zones and reopened the result with the same physical pad groups. The full-board design-rule check reports 226 open connections, 0 additional findings, 0 schematic-parity findings and 0 ignored checks. [Native refill](native-refill.json) · [Full DRC and parity](full-drc.json) · [Refilled return copper](refilled-reference.json)

[Editable project](power_protection.kicad_pro) · [Parent](../README.md) · [Reference copper](design-reference.json) · [Connectivity](candidate.json) · [Cut tests](cut.json) · [Copper clearances](clearance.json) · [Mask and paste](openings.json) · [Drill export](drill-export.json)
