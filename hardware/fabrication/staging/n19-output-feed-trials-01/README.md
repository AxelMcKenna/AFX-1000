# Negative 19 V bulk capacitor to output header

This trial connects the negative terminal of E_C8 to output header E_J3 pin 3 and resistor E_R16 pin 1. KiCad reports 282 opens on the trial and 283 on power revision 638. All other physical pad groups match the parent. This branch connects the capacitor to the header. The MOSFET-to-header star path remains open. [Native pad comparison](saved-partitions.json)

Two pours on In3 and In4 carry the branch through one 0.30 mm plated hole. A second 0.30 mm ground via connects a section of In4 ground to the reference planes. The In3 outline reserves 0.36 mm around previously filled negative 12 V copper. The nearest board-edge distances are 7.900 mm for the new pour outlines and 13.636 mm for the two via lands. [Outline measurements](edge.json)

The ground via crosses the inlet supply on In2 and In3. A preliminary 12 mm square sheet model compares opposite edges of the local inlet copper with and without a 0.59 mm radius antipad. The model reports each layer separately. It excludes the rest of the inlet path and interlayer current sharing. [Local inlet screen](inlet-window-preview.json)

The binary patch applies to the revision 638 PCB from the repository root. Forward and reverse application reproduced the saved candidate and parent bytes. The native pad check used a local refill of the 16 zones near the changed copper. Whole-board qualification remains open. [KiCad board patch](n19-capacitor-feed.patch) · [Parent project](../two-board-n12-output-capacitor-638/README.md)

KiCad 10.0.8 reports zero geometry and schematic parity violations on the saved trial. ERC reports the same two isolation-reference warnings as the parent. The drill export matches all 2,136 physical holes. Front and back via drill edges clear the plotted mask and paste openings by at least 0.120 mm and 0.105 mm respectively. [DRC](drc.json) · [ERC](erc.json) · [Drills](drill-export.json) · [Mask and paste](openings.json)

The added ground via bonds a 57.26 mm² In4 ground region to both main reference planes. All four resulting In4 regions have ground contacts. On a 0.05 mm sheet mesh, the filled antipad adds 0.024 mΩ per inlet layer across the local 12 mm window at an assumed 70 µm copper thickness and 85 °C. A 0.075 mm mesh gives 0.025 mΩ. [Ground contacts](ground-regions.json) · [Via overlap](actual-bond.json) · [Filled inlet model](inlet-window-actual.json)

The saved fill trims 0.01218 mm² from the existing In3 negative 12 V pour. The trimmed copper leaves its two regions connected as before. In4 ground coverage falls by 0.000355 mm² at the edge of one fan-control trace. Its 4.348 mm centerline has the same 0.38047 mm reference gap before and after the change. These measurements apply to this revision 638 trial. [Fill changes](fill-effects.json) · [Fan-control reference](run-after-fan-reference.json)
