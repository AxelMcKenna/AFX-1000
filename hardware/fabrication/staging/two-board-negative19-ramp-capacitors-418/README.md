# Negative 19 V startup ramp capacitors

N_C17 and N_C20, both 100 nF C0G capacitors, now sit behind the existing negative 19 V ramp capacitor bank. Four 0.30 mm back-layer traces join their terminals to existing bank vias. Each branch measures between 0.77 mm and 1.91 mm. The adjacent ground plane covers the traces outside the existing via clearances. [Trace geometry](layout.json) · [Component placement](component-placement.json) · [Ground coverage](plane-review.json)

KiCad reproduced the saved copper in an independent refill and verified exactly four pad-group joins. The board has 643 open connections, zero geometry or schematic parity findings and two existing isolated-reference ERC warnings. Both board placements match the enclosure model. Ramp timing under load still requires measurement. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
