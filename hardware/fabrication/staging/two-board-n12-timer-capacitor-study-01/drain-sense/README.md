# LTC4261 drain-voltage pickup trial

The drain sense connection runs from N_U23 pin 16 to N_R88 pad 2 on the alternative power-650 layout with the relocated ground stitch. KiCad's pre-refill connectivity check reports 268 opens, down from 269. Every other physical pad group is preserved. [Native connectivity](native.json)

The pickup uses 35.99 mm of trace and 5 through vias. Moving the soft-start via allows the drain trace to escape the controller. The soft-start, auxiliary supply and auxiliary fault traces are rerouted locally. The minimum fixed-copper clearance measured across the edited traces is 0.2054 mm. Against the earlier ground fill, 0.000 mm of pickup centerline is outside ground coverage after allowing for terminal openings. [Geometry](layout.json) · [Copper measurements](profile.json)

This is a routing study. The back-layer changes enter the previous negative-source pour. The supply return widths, final ground coverage, board-wide design rules and manufacturing outputs require verification on the refilled candidate before selection. The copper edit records its source and output hashes, the removed segments, the moved via and the appended KiCad objects. [Reproducible edit](authored-copper.json)

KiCad exported 2,162 holes on the original drain trial. All five added vias clear the solder-mask and paste openings. The minimum drill-edge clearance across the plotted films is 0.105 mm. [Drill and film measurements](drain-drill-and-film.json)

The two LTC4261 pickups also fit the [disconnect and translator trial](../../two-board-disconnect-translator-study-01/README.md). Their combined copper takes that board from 267 to 265 native opens. A selective refill of the rear negative-source plane preserves every physical land group and leaves a 3.20 mm path between the source via and N_C53. The other six controller-return paths measure at least 2.30 mm. The combined edit records its input and output hashes. On the pre-refill parent remove each recorded object once, then append the new objects before the board’s final closing parenthesis. [Copper edit, connections and return widths](combined-pickups.json)

Whole-board zone filling and reopening the saved KiCad board preserve both controller pickups. The translator and disconnect input layout has 267 opens after filling. Adding the controller pickups reduces that count to 265, with every other physical land group retained through the refill. The report records both serialized board hashes and the affected zone layers. [Whole-board refill](combined-refill.json)
