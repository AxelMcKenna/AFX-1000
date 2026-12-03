# Auxiliary logic supply and fan-qualified run signal

The 2.5 V auxiliary regulator now connects all 230 assigned pads, including N_U49 pin 5 and N_U51 pin 14. Each new supply branch uses one through via and has a nearby ground via. The two rerouted control nets preserve their original pad connectivity, including when cut for comparison. [Supply and control connections](logic-loads.json) · [Route geometry](layout.json)

The 59.60 mm fan-qualified run signal connects the F_U15 pin 6 group to the E_J5 pin 3 group. The adjacent ground covers the trace outside the terminal antipads. [Fan run cut test](monitor-cut-4.json) · [Return paths](ground-corridor-4.json)

KiCad reports 333 open connections, zero geometry violations and zero schematic-parity violations. Fresh zone fill reproduces the saved copper. Two existing ERC warnings concern the negative-source isolators. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
