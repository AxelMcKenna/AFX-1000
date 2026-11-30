# Fan connector supply and negative raw-rail sense

The existing PWR_NF_RAW5 branch at F_C403 now reaches F_J401 pin 1 through a 2.30 mm back-layer trace, 0.50 mm wide. On the same layer, a 15.95 mm branch 0.40 mm wide connects the existing RAW_N17 copper to pin 2 of the 10 kΩ P_R48 resistor. Both routes stay on the back layer for their full length. [Trace geometry](layout.json)

The adjacent In6.Cu ground covers the new branches outside the through-hole connector pad clearance. KiCad independently refilled the zones and verified both intended pad-group joins, bringing the power board to 652 open connections. The geometry and schematic parity checks passed. The power schematic retains two isolated-reference ERC warnings. [Ground coverage](plane-review.json) · [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)

The signal and power component placements match the enclosure capture, and the isolation-package midlines are clear. Fan start-up under load and analog rail performance still require measurement. [Placement](placement.json) · [Isolation](isolation-midlines.json)
