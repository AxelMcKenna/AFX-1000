# Negative 19 V regulator bypass feed

A 0.26 mm trace on B.Cu and In5.Cu joins the supply pads of N_C9 and N_C11 to the regulator through one 0.30 mm drill. Both layers reference In6.Cu. N_U18 pin 7 now reaches all 17 assigned pads. The two 100 nF capacitors remain at their previous locations. Their placement and the bypass loop at each supervisor still need review. [Regulator connectivity](n19-controller-bias.json) · [Return paths](plane-review.json) · [Trace spacing](adjacency.json)

KiCad 10.0.8 reports 531 open connections, zero geometry violations and zero schematic parity findings. Repeating the copper refill reproduces the saved fills. [Native connectivity](connectivity.json) · [Design-rule report](drc.json)
