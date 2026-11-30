# Positive 12 V and negative 19 V disconnect gate pairs

E_Q5 and E_Q6 share the positive 12 V gate connection. E_Q3 and E_Q4 share the negative 19 V gate connection, including the 22 Ω E_R9 gate resistor and E_R10 pull-down. Each new gate trace is 8.79 mm long and 0.26 mm wide on F.Cu. The positive 12 V pair still needs its connection to E_R17. The negative 19 V isolated driver still needs its feed and common-source return. [Native gate groups](gate-pairs.json)

The 2.40 mm source bridge in each bank ends 0.16 mm farther inside the source pad array. The two local source connections at E_Q5 and E_Q3 widened from 1.20 mm to 1.38 mm. Copper contact at all twelve source pads and copper between each bank’s source-pad centers are preserved. [Source-copper measurements](source-copper.json) · [Trace spacing](adjacency.json)

KiCad 10.0.8 reports 523 open connections, zero geometry violations and zero schematic parity findings. Repeating the copper refill reproduces the saved fills. Loaded rail operation and switching timing remain unverified. [Connectivity](connectivity.json) · [Design-rule report](drc.json) · [Isolation review](isolation-midlines.json)
