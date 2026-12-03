# Positive 12 V overvoltage receiver

M_R38 pin 2 now connects to M_U9 pin 10. The 88.02 mm P12_OV_OK route uses the rear face between two short front-face connections. Ground vias connect the reference planes at the transitions. A 0.50 mm ground trace bonds two vias on In6.Cu. Ground coverage under M_R38 pin 2 increases from 24% to 44% while the signal via clears part of the pad edge. [Ground connection](ground-strap.json) · [Pad coverage](pad-review.json) [Layout](layout.json) · [Ground return](ground-corridor.json)

The inlet planes retain their connected regions and all previously connected contact pairs at the sampled widths from 0.5 mm to 8 mm. The largest modeled resistance change between two inlet contacts was 47.0 µΩ across both layers and grid pitches. [Inlet widths](global-widths.json) · [Local copper](inlet-sheet.json) · [Sheet resistance](dc-plane-comparison.json)

KiCad reports 354 open connections, zero geometry or schematic parity violations, and two inherited ERC warnings on the negative-source isolators. An independent refill reproduced the saved copper. Full routing, loaded power tests, enclosure fit and manufacturing qualification remain open. [Design rules](drc.json) · [Connectivity](connectivity.json) · [Signal via cut test](monitor-cut.json)
