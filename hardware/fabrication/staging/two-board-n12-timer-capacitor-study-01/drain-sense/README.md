# LTC4261 drain-voltage pickup trial

The drain sense connection runs from N_U23 pin 16 to N_R88 pad 2 on the alternative power-650 layout with the relocated ground stitch. KiCad's pre-refill connectivity check reports 268 opens, down from 269. Every other physical pad group is preserved. [Native connectivity](native.json)

The pickup uses 35.99 mm of trace and 5 through vias. Moving the soft-start via allows the drain trace to escape the controller. The soft-start, auxiliary supply and auxiliary fault traces are rerouted locally. The minimum fixed-copper clearance measured across the edited traces is 0.2054 mm. Against the earlier ground fill, 0.000 mm of pickup centerline is outside ground coverage after allowing for terminal openings. [Geometry](layout.json) · [Copper measurements](profile.json)

This is a routing study. The back-layer changes enter the previous negative-source pour. The supply return widths, final ground coverage, board-wide design rules and manufacturing outputs require verification on the refilled candidate before selection. The copper edit records its source and output hashes, the removed segments, the moved via and the appended KiCad objects. [Reproducible edit](authored-copper.json)
