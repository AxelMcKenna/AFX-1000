# Rail-monitor reference divider tap

The M_R27 pin 1 group now reaches M_R83 pin 1. The 33.21 mm trace crosses from the back to the front layer through one signal via. The connected group now has seven pads. The REF5025 output still needs a connection to this group. [Route](layout.json) · [Pad groups and divider load](reference-load.json) · [Ground coverage](ground-corridor-0.json)

KiCad’s integer polygon union recovered 14 physical regions before and after routing and showed continuous coverage beneath the back trace outside its terminal clearances. The plotted In6 Gerber confirmed continuity across the seam at a tested width of 0.25 mm. [Native polygon check](native-ground.json) · [Gerber check](plotted-ground.json)

KiCad reports 341 open connections and zero geometry or schematic-parity violations. An independent refill reproduced the saved copper, and removing the signal via restored the original pad groups. Two existing ERC warnings concern the negative-source isolators. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Cut test](monitor-cut-0.json)
