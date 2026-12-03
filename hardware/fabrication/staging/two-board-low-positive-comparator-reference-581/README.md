# Low positive comparator reference

The E_R85 pin 2 group connects to E_U10 pin 9, the noninverting input of the TLV1824 comparator. The 36.31 mm reference trace uses In2 and the front layer with one plated signal via. Both trace sections reference the same In1 ground plane. [Route](layout.json) · [Reference copper](ground-corridor-0.json) · [Switching-node clearances](switching-clearance.json)

KiCad reports 342 open connections and zero geometry or schematic-parity violations. An independent refill reproduced the saved copper. Removing the new via restores the prior pad groups. The two existing ERC warnings concern the negative-source isolators. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Cut test](monitor-cut-0.json)
