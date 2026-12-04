# Negative 12 V ramp control routing trial

The LTC4261 ramp output on N_U23 pin 18 now connects to the existing film-capacitor and resistor group. The [combined power-stage board](../README.md) has 258 opens, and adding this route reduces the count to 257. KiCad preserves every other land group. The route uses 81.12 mm of 0.29 mm copper and six conventional 0.60 mm vias with 0.30 mm drills. It clears the existing fixed copper by at least 0.2114 mm. [Reproducible copper edit](edit.json)

The ground stitch moves to (197.100, 179.900) mm. In a selective refill the back-layer source-via path to N_C53 measures 3.20 mm, and six other controller-return paths each measure at least 2.31 mm. A local In4 ground extension under the first In3 segment leaves 0.000 mm of centerline and 0.0000 mm² of trace area outside the reference copper after allowing for the signal via clearances. Selective refill preserves the 257-open count and every pad group. [Native measurements](checks.json)

Whole-board refill, design-rule checks and manufacturing review are pending for this trial. The [active board index](../../../active/README.md) identifies the selected layout.

A second route reaches the same bank in 77.59 mm using five vias and 0.215 mm copper. All six trace sections retain their full reference coverage outside via clearances on the parent copper. This route uses existing reference copper throughout. The selective back-layer refill preserves every pad group, the 3.20 mm source-to-capacitor path and six source paths of at least 2.30 mm. The five-via route was selected for whole-board verification. [Five-via edit](five-via-edit.json) · [Measurements](five-via-checks.json)

On the five-via layout, refilling all 540 zones and reopening the saved board preserves the 257-open count and every expected physical pad group. The source-to-N_C53 path measures 3.20 mm. Across all ramp sections, 0.0000 mm² of existing trace lies outside the ground or local source reference after accounting for terminal clearances. [Whole-board refill, connectivity and return paths](refilled-five-via.json)
