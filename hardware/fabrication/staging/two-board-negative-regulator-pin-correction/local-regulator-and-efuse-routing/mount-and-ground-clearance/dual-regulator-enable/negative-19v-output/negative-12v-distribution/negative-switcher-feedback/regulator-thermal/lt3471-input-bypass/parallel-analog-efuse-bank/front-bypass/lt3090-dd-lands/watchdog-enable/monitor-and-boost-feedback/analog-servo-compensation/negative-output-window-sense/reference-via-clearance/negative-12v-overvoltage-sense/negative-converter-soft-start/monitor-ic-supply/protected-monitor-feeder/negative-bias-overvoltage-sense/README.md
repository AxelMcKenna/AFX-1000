# Right-channel negative-bias overvoltage sensing

M_U3 pin 10 now joins the M_R67 and M_C23 filter. Moving the 10 kΩ precision resistor and 100 pF C0G capacitor to the back reduces their connecting trace from 21.24 mm to 3.02 mm. M_C23 returns through 0.98 mm of copper to M_C21’s ground land. The upstream branch from M_R62 to M_R67 shortens from 39.00 mm to 14.13 mm. The neighboring left-channel reference escape retains its original width and endpoints.

KiCad measures 198 open connections on this branch of the 199-open project. Cutting the comparator escape restores all parent groups. Restoring that via reproduces all child groups. The two moved parts retain all four pad UUIDs and nets. The changed copper clears foreign fixed copper by at least 0.205 mm. All four mask and paste films clear plated drills by at least 0.105 mm, and all 2,407 plotted holes match the board.

A regional KiCad fill shows adjacent ground across the full width of all ten changed routes outside their own terminating via clearances. The two inner branches use local grounded copper on In3 and In5. The regional comparison found no loss of backing on retained traces. The positive input rail retains its connected regions through both local inner layers. The field and contact receipts give the extents of the checked region. The complete refill and strict results are recorded below.

[Pad groups](native.json) · [Placement](mechanical.json) · [Foreign copper clearance](clearance.json) · [Mask and paste](openings.json) · [Drill export](drill-export.json) · [Ground coverage](nbias-rapid-reference.json) · [Plane continuity](nbias-rapid-plane-continuity.json) · [Reversible board edits](ledger.json)

## Full-size return check

A selective refill on the full-size board reproduced complete adjacent ground across all ten changed routes outside their terminating vias, with zero loss on retained traces. Two ground vias contact the In3 reference under the inverter branch, and one contacts the connected In5 area under the sense escape. The local positive input rail remains connected on each of In2 and In3. All rail copper removed outside the new via windows totals less than 0.000001 mm² per layer. The closest of the six regulator switch nodes is 173.23 mm from the comparator sense net. The closest monitored clock is 96.22 mm away. [Full-size return](selective-reference.json) · [Plane contacts](selective-plane-continuity.json) · [Switch and clock spacing](switch-separation.json)

## Complete refill and schematic parity

KiCad refilled all 602 zones, saved and reopened the board, and preserved every physical pad group. The complete ground-field comparison reproduces zero uncovered width on the changed paths and zero reference loss across retained traces. Strict DRC reports zero geometry violations, zero schematic-parity findings and 198 open connections. [Full refill](refill.json) · [DRC and parity](full-drc.json) · [Ground coverage](full-reference.json) · [Plane contacts](full-plane-continuity.json)
