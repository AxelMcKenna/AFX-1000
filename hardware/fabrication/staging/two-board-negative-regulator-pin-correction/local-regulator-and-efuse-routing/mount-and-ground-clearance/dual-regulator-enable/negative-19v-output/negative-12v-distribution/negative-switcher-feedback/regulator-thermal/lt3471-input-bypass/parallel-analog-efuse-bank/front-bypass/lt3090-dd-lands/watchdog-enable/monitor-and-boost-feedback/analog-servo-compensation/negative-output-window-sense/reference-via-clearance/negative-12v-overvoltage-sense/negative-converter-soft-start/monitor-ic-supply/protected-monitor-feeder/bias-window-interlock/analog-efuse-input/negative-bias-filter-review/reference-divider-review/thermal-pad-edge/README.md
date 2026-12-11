# P03 thermal interface edge

Moving the 200 kΩ feedback resistor P_R47 0.40 mm left clears the translated P03 thermal interface outline. Its KiCad back courtyard now ends at x = 267.825 mm, leaving 0.175 mm to the x = 268.000 mm interface edge. Three feedback trace ends follow the resistor. Two small bends in the neighboring 0.35 mm RAW_N17 segment maintain separation.

KiCad preserves every connected pad group on the 195-open parent layout after accounting for the two moved lands. Checking every backside component shows that this move removes 0.331 mm² of courtyard overlap. Seven courtyards still intersect the interface region, including P_R45, P_R48, P_R49, P_R50, P_C72, P_C74 and P_C76. Installed thermal contact and temperature rise remain open. Refill, field and manufacturing checks for this placement are in progress.

[Courtyard and native connectivity](native.json) · [Placement and trace changes](ledger.json)

[Full backside courtyard comparison](tim.json)
