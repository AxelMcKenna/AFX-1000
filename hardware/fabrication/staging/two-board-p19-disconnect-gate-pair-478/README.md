# Positive 19 V disconnect gate pair

E_Q1 and E_Q2 now share a gate connection with the output of E_R1 and the gate-side pad of E_R2. The 18.42 mm, 0.26 mm trace uses the front and back layers and two 0.65 mm vias with 0.30 mm drills. The copper clears the inside board corner by 0.5104 mm against a 0.50 mm minimum. All six MOSFET source pad geometries and the existing common-source tracks are unchanged. The E_U1 output and return still need connections. [Gate pad groups](gate-pairs.json) · [Corner and source-copper measurements](positive19-copper.json) · [Route geometry](layout.json)

Each DC-input sheet remains contiguous. The refill removes 1.6004 mm² per sheet around the two via clearances. This includes 0.0018 mm² of rounding along existing pour edges within 0.72 mm of the via centers. At 0.25 mm and 0.18 mm mesh pitch, the largest modeled resistance change across 253 plated-contact pairs per sheet is 83.83 µΩ. The largest relative increase is below 0.155%. [Copper fill review](plane-review.json) · [DC sheet measurements](dc-plane-comparison.json)

KiCad 10.0.8 reports 519 open connections, zero geometry violations and zero schematic parity findings. The repeat refill reproduces the saved copper and neither via drill intersects the plotted mask or paste openings. Switching timing and loaded rail operation still require verification. [Connectivity](connectivity.json) · [Design rules](drc.json) · [Isolation geometry](isolation-midlines.json)

### Positive 19 V driver return trials

Two trial routes joined E_U1 pin 5 to the common source bank. Moving E28_ANA_FOLLOW2 on In6.Cu reduced the native open count from 519 to 518, but removed 0.149 mm² of reference copper beneath current-limit resistor E_R117 pin 1. A second trial moved E28_ANA_FOLLOW2 onto B.Cu between its existing vias. Of the 20.97 mm replacement trace, 12.21 mm lacked In6.Cu ground reference beyond the endpoint clearances. Revision 478 retains the original copper. The trial coordinates, affected layers and reference measurements are recorded in [driver-return-trials.json](driver-return-trials.json).
