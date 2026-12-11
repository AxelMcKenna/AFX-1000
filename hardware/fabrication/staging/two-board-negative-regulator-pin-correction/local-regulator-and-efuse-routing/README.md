# Local negative regulator and analog eFuse routing

KiCad 10.0.8 verified twelve intended joins on the corrected power board. Opens fell from 230 to 218 and every other physical pad group was preserved. The minimum spacing from changed copper to a foreign pad, track or via is 0.205 mm. [Editable KiCad project](power_protection.kicad_pro) · [Pad groups](partitions.json) · [Local copper checks](clearance.json) · [Source board hashes and changes](composition.json)

| Circuit | New connections |
| --- | --- |
| P_U10, negative 19 V | The input and exposed pad reach the raw supply. The output pair reaches P_C52. Both ground connections reach analog ground and SET reaches P_C50. |
| P_U11, negative 12 V | The output pair reaches P_C57. Both ground connections reach analog ground, SET reaches P_C55, and SHDN reaches the local P_C30 enable supply group. |
| E_U13 and E_U14, analog 5 V | Equal-length front-layer links join VIN to VIN and VOUT to VOUT. The follower enable crosses the pair on In5. |

The LT3471 feedback escape also moves three vias to preserve the adjacent shared input bus. Thermal margin and local input decoupling on the negative regulators, connection to the digital enable supply, remote load distribution, eFuse current sharing, and full-board manufacturing checks remain open. The watchdog capacitor mounting-hole courtyard and intersecting ground zone outlines are under review. This board is an engineering checkpoint for continued routing.
