# Positive output stage copper cleanup

Apply the incremental patch after the original revision 650 positive-stage patch. Forward replay reproduces the saved native board and reverse replay restores its parent. [Patch](cleaned-positive-stage.patch) · [SHA-256 checks](patch.json)

KiCad counts 263 opens before the whole-board refill, down from 270 on power revision 650. Seven groups of physical lands gain connections, including the LT3080 feed, both MOSFETs and the production takeoff. Every previously connected group of lands remains intact. [Pad partitions against revision 650](partitions.json)

The cleanup removed 131 pieces of dangling copper, shortened the 3.3 V, positive-enable and watchdog branches, and centered ten track ends on vias. A direct 1.246 mm front trace connects the positive rail monitor to the supply trunk. KiCad's connectivity engine reports zero dangling track or via ends before refill. [Pruning records](prune.json) · [Branch trims](trim.json) · [Via centers](centered.json) · [Monitor landing](monitor-bond.json) · [Native dangling ends](native-dangling.json)

All 2,031 through vias use a 0.30 mm drill and clear the surface-mount lands by at least 0.10 mm from the drill edge. All 20 moved footprints match the transformed pads and captured body envelopes. The paired geometry comparison covers 1,101 power footprints and 477 signal footprints on signal revision 132. Supplier body heights remain provisional. [Drill-to-land geometry](lands.json) · [Moved footprints](moved-placement.json) · [Paired placement](paired-placement.json)

This is a staged board. The full 540-zone refill, schematic-parity DRC and power-plane checks are pending on this revision.

KiCad exported 2,237 drill hits. The smallest drill-edge gap to either plotted mask or paste is 0.120 mm on the front and 0.105 mm on the back. [Drill export](drill.json) · [Mask and paste](openings.json)

The whole-board refill retained all seven connectivity gains, cleared the 13 isolation midlines and preserved the sampled power-plane paths. [Complete refill and return-width checks](whole-refill/README.md)
