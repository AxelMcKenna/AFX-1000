# Independent feedback replay

The initial watchdog board drops from 224 to 223 missing connections when the regulator feedback closes. Its input-bus filled polygon matches the independent parent across the reviewed section. Removing and reinserting the feedback via restores both sets of physical pad groups. This older branch retains a separate 0.073 mm back mask clearance at a watchdog via. [Connectivity](native.json) · [Cut check](cut.json) · [Input copper](input-bus.json) · [Mask and paste](openings.json)

Reconstruct the native 224 board with the [independent parent patch](../../independent-replay/independent-parent.patch) as described in that stage. Apply [feedback-layout.patch](feedback-layout.patch) to that native 224 PCB to produce the 223 board identified in [native.json](native.json).
