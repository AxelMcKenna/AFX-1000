# Bypass controller local status

Pin 1 of A_U605 now joins the LOCAL_OK group containing A_U604. The 30.44 mm route uses 0.20 mm copper on the front layer, In3.Cu and In2.Cu, with two through vias. At both layer changes the reference planes share a ground via within 2.20 mm. [Route](layout.json) · [Ground coverage](plane-review.json) · [Adjacent traces](adjacency.json)

The 3.3 V I/O supply, coil enable and negative 12 V traces were rerouted locally at their original widths. [Rerouted trace spacing](reroute-adjacency.json) The four-header DC comparison found a maximum modeled change of 0.000 µV at 96 mA per header across the two mesh resolutions. [DC comparison](supply-comparison.json)

KiCad verified the pad-group join and reproduced the copper fills. The board has 21 open connections, zero geometry violations and zero schematic ERC findings. A_U201 still needs the ES9292QPRO footprint. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
