# Protected NF control-power output

F_U401 pin 6 now reaches F_C403, F_C404 and the positive contact of F_J401. The switch supplies NF control power through a 3.95 mm, 0.50 mm-wide branch. One 0.30 mm drill carries the output between the board faces. A second drill 2.30 mm away connects the adjacent ground-reference planes. The two capacitor returns, switch ground and connector return belong to the common ground network. [Output connectivity](fan-output.json) · [Return paths](plane-review.json) · [Trace spacing](adjacency.json)

KiCad 10.0.8 reports 530 open connections, zero geometry violations and zero schematic parity findings. The saved copper refill repeats. F_C401 still needs its input bypass connection. Loaded performance, fault response and manufacturing qualification remain open. [Native connectivity](connectivity.json) · [Design-rule report](drc.json)
