# Analog servo compensation

KiCad reports 204 open power-board connections. The OPA2192 output at P_U24 pin 1 now drives P_C240 pin 1 and P_R241 pin 1. Its inverting input at pin 2 now reaches P_C240 pin 2 and the existing P_R244 feedback network. Every other physical pad group from the 206-open parent is preserved. Four independent cuts each reopen the expected branch. [KiCad project](power_protection.kicad_pro) · [Pad groups and copper](candidate.json) · [Independent cuts](cuts.json)

The 47 nF C0G capacitor sits on the back directly below P_U24. Its output and inverting-input connections use 1.125 mm and 0.951 mm of copper respectively, each with a single through via. The 6.8 kΩ series resistor P_R241 sits beside P_C241. Moving and rotating the resistor allows the SET-side connection to use 1.000 mm of new track. The low-impedance output branch to P_R241 uses 36.482 mm of track and four vias. The P_C240 and P_R241 courtyards have 1.235 mm and 0.230 mm of clearance respectively. [Native placement checks](mechanical.json)

The ten new trace sections have continuous adjacent AGND under their full widths outside their own via antipads. The local In6 ground fill covers 65.91 mm² and connects to a retained ground via that also contacts the In1 ground. The nearest unrelated copper is 0.216 mm away. The nearest new drill edge is 0.125 mm from a footprint opening. [Ground coverage](design-reference.json) · [Copper and drill clearances](clearance.json) · [Exact native change set](transfer.json)

Plotted assembly-film, Excellon and full-board design-rule checks are in progress.
