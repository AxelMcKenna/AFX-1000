# Negative 19 V overvoltage reference divider

M_R20 now joins the existing 2.5 V reference at M_R15 pin 1. Rotating the 2.87 kΩ precision resistor by 180° and shifting it 0.25 mm on the front preserves its divider partners and reduces the high-impedance branch from 7.82 mm to 4.52 mm. The 18.72 mm reference feed runs on the two outer copper layers. Two 0.60/0.30 mm plated vias connect them. Both clear the solder lands.

KiCad measures 197 open connections on this branch of the 198-open project. Cutting and restoring the reference via reproduces the parent and child connectivity. Independent native inspection found at least 0.215 mm from changed copper to other nets. The nearest drill edge is 0.105 mm from a plotted paste or mask opening, with zero intersections and all 2,409 holes accounted for.

A regional KiCad refill backs the complete width of both branches outside their own terminating via clearances. Retained traces keep their previous backing, and the positive input rail stays connected on In2 and In3. The changed copper stays at least 181.21 mm from six converter switch nodes and 100.62 mm from the three measured digital clock nets. Whole-board refill and strict verification are recorded below.

[Pad groups](native.json) · [Placement](mechanical.json) · [Copper clearance](clearance.json) · [Plotted openings](openings.json) · [Drill export](drill-export.json) · [Return fields](nbias-rapid-reference.json) · [Input rail](nbias-rapid-input-rail.json) · [Switch and clock distances](switch-separation.json) · [Reversible board edits](ledger.json)

A full-size selective refill reproduces ground across every changed trace outside its terminating via clearances, preserves the previous backing of retained traces and leaves the positive input rail connected on In2 and In3. [Full-size reference](selective-reference.json) · [Input-plane continuity](selective-input-rail.json)

KiCad saved and reopened the board after refilling all 602 zones. The complete physical pad partition is unchanged. Full refill reproduces all measured return fields. Strict DRC reports zero geometry violations, zero schematic-parity findings and 197 opens. [Full refill](refill.json) · [Strict DRC](full-drc.json) · [Full ground coverage](full-reference.json) · [Input-plane continuity](full-input-rail.json)
