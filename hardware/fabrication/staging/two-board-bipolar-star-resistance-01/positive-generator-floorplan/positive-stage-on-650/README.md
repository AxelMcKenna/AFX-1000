# Positive output stage on power revision 650

The trial places the +19 V regulator and both isolation MOSFETs near the fixed production output connector. It includes the isolated drive pair, input bypass, clamp networks, raw supply, feedback, both header feeds and their associated fan and interlock branches. Apply the binary patch to revision 650 to reproduce the saved board. Forward and reverse replay matched the original files byte for byte. [Board patch](positive-stage-on-650.patch) · [Replay hashes](patch.json)

KiCad counts 265 opens before the final refill compared with 270 on revision 650. Seven physical pad groups merge. Every previously connected group remains intact. The 13 revised tracks and two via edits from the preceding regulator feedback revision survive composition. The native partition report includes the main takeoff, both MOSFETs, the LT3080, the driver and both test headers. [Physical pad groups](partitions.json) · [Rebase checks](applied.json)

All 20 moved footprints passed the pad-position, courtyard and captured body-envelope checks against revision 650. The 1,101 power footprints and 477 signal footprints agree with the updated receiving-envelope capture for signal revision 131. The capture retains the supplier-height and complete-harness qualifications. [Moved footprints](moved-placement.json) · [Paired placement comparison](paired-placement.json)

This intermediate layout has 45 dangling track or via findings before cleanup. Full geometry, power-plane width, resistance and thermal checks remain in progress. The selected power PCB continues to be tracked separately in the active hardware index. [Active hardware](../../../../active/README.md)

Seven newly joined land groups and zero dangling ends remain after trimming the routed branches and connecting the monitor directly to the supply trunk. [Cleaned routing on revision 650](cleaned/README.md)
