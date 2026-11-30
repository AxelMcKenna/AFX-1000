# Negative 12 V bias supervisor bypass

N_U25 pin 2 now joins the negative 12 V source at N_U22. The new 0.26 mm branch crosses to In5.Cu beside the supervisor. The supervisor uses this branch as its local return. The front-layer sense and reset traces run around the new via.

The 100 nF bypass capacitor N_C36 now sits on the back of the board beside N_U25. The local supply path measures 3.82 mm and the return path measures 1.24 mm between the capacitor and supervisor lands. Moving N_C36 restored 27.84 mm² of rear-layer source copper at its former location. Power has 540 open connections.

[Bypass loop](bypass-loop.json) · [Connectivity](connectivity.json) · [Copper and return coverage](plane-review.json) · [KiCad design-rule report](drc.json)
