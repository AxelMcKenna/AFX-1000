# Negative 19 V input-valid supervisor feed

N_U18 pin 7 now supplies both N_U21 supply pins. A 1.25 mm top trace and a 2.58 mm inner trace join the existing bias feed through a new via. A nearby ground via connects the two reference planes. The reset connection between the supervisors stays on the top layer at its original 0.20 mm width. [Regulator pad connectivity](n19-controller-bias.json) · [Return paths](plane-review.json) · [Trace spacing](adjacency.json)

KiCad 10.0.8 reports 532 open connections, zero geometry violations and zero schematic parity findings. Repeating the copper refill reproduces the saved fills. The N_C9 and N_C11 bypass supply pads still need connections to the regulator. [Native connectivity](connectivity.json) · [Design-rule report](drc.json)
