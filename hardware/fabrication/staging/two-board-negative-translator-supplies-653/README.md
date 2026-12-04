# Raw supply and direction at the negative startup translators

The plated N_J1 pin 3 supplies N_U16 pin 8 and N_U27 pin 1 along 18.53 mm and 26.32 mm paths. The branches share one layer transfer. N_U27 pin 5 now takes its direction level from the same raw 5 V net through a 4.49 mm branch. The 2.5 V auxiliary rail retains its 0.40 mm width beside that route and meets the existing rail at a 0.82 mm tap. [Copper geometry](layout.json)

The five supply vias have 0.60 mm lands and 0.30 mm drills. A sixth via provides a main-plane ground connection 3.29 mm from the first layer transfer. The new routes have ground beneath their full widths outside their own layer transfers and the existing plated connector clearance. All 1,101 native footprint records match the previous board. [Reference copper](local-audit.json) · [Placement comparison](footprints.json)

The N12_SAFE trace on In5 retains full-width In6 ground outside its original 0.65 mm transfer region. The new clearance removes 0.00275 mm² of ground beneath the trace inside that existing transfer. [N12_SAFE reference comparison](reference-fringe.json)

The back-side negative 12 V source field retains all ten contact areas and all previously reachable contact pairs at twelve sampled widths between 0.25 mm and 5.00 mm. The largest modeled increase across the 21 terminal pairs at either grid resolution is 0.0000 mΩ using the recorded 85 °C copper model. [Controller and connector resistance](negative-source-resistance.json) · [Filled copper changes](fill-effects.json)

The new clearance reduces local 2–3 mm space along a copper edge. The closest power contact is 8.75 mm from the check center. Across all 561 terminal pairs, the maximum modeled resistance increase is 0.0124 mΩ. [Plane-edge geometry](negative-source-plane-edge.json) · [All terminal comparisons](negative-source-all-terminals.json)

KiCad verifies 264 open connections, zero design-rule violations and no schematic-parity differences. Removing the branch at each new receiver in turn restores one open and preserves the other two receivers. Reversing the complete change restores 267 opens, all previous physical groups and all 465 filled zone layers. The two isolated-reference schematic warnings match revision 652. [Connectivity](connectivity.json) · [Branch cuts](net-cuts.json) · [Full reversal](reverse.json) · [DRC](drc.json) · [ERC](erc.json)

The native drill export contains 2,161 holes. The through-via holes clear the plotted mask and paste openings. [Drill export](drill-export.json) · [Mask and paste](openings.json) · [Paired placement](placement.json) · [Previous power board](../two-board-disconnect-translator-inputs-652/README.md)

The editable project now uses the same rules as revision 652, including a 0.20 mm minimum clearance, a 0.15 mm minimum via annular ring and all five previously disabled footprint, via-centering and tuning checks. The project SHA-256 is `5838c3003cfcf80e36a1bf6575baa8b24d4654abeaeafe77576af900ddefb10b`. KiCad reproduced all 465 filled zone layers and all physical pad groups with this project. The repeated design-rule check found 264 opens, zero other violations, zero schematic differences and zero ignored checks. [Independent refill](strict-refill.json)
