# LED 41 driver-to-header connection

LED 41 now connects D_U3002 pin 22 to D_J3002 pin 19 through four vias. The 68.36 mm path passes clear of the 5 V thermal spokes on header pin 25. Local changes to LINK_ARMED and the 0.30 mm LINK_V3V3_IO branch provide space for the driver escape. At the SEED_VIN layer transition the 1 mm supply tracks still cover the entire original via land on both sides. [Trace measurements and land overlap](branch-review.json) · [Layout](layout.json)

Ground covers the new traces outside their terminal clearances. The retained traces preserve their previous ground overlap. At 96 mA per header, the worst modeled distribution drop changes from 5.23 to 5.52 mV on the 0.20 mm mesh and from 4.95 to 5.19 mV on the 0.15 mm mesh. Loaded hardware measurements remain open. [Ground review](reference-review.json) · [Header load model](supply-comparison.json)

KiCad reproduces the saved fills and the expected pad groups. Fourteen LED connections and SERIAL_0 remain open. Geometry and schematic ERC checks report zero violations. A_U201 still needs the ES9292QPRO footprint. The 1,241 through-via drills clear the plotted mask and paste openings by at least 0.1026 mm. The paired placement check uses power revision 528. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
