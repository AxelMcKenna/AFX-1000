# Watchdog mounting clearance and feedback ground outlines

N_C2 now clears the H_NEW8 mounting-hole courtyard. Its existing return via remains connected. The timing trace and a nearby 2.5 V trace follow the new placement. The smallest bottom courtyard gap in the placement survey is 0.235 mm. Native KiCad reopens the combined board at 218 open connections and preserves each pad group after the move. [Placement and copper edits](watchdog-placement.json)

In1 ground beneath the regulator feedback now uses one outline for a pair of intersecting ground polygons. The other pair has distinct priorities to preserve an enclosed clearance. Local native refill of these zone edits on the feedback source preserved the filled copper area. The combined board still needs a full-board refill and DRC. [Zone edits on the feedback source](ground-outline-changes.json) · [Editable project](power_protection.kicad_pro)
