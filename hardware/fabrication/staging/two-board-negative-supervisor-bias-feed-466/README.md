# Negative 12 V bias supervisor feed

A 29.13 mm, 0.30 mm-wide trace on In3.Cu joins the existing supply vias at N_U25 and N_U24. The LTC4261 internal regulator now reaches N_U25 pins 3 and 4 and their local bypass capacitor, N_C36. N_U26 still needs its regulator feed.

Power has 535 open connections. [Regulator connectivity](controller-bias.json) · [Copper and return coverage](plane-review.json) · [KiCad design-rule report](drc.json)
