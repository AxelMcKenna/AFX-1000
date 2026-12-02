# Module input connector to converter primary

N_J6 pin 1 now feeds the 12 V input of N_U17 and capacitor N_C4. N_J6 pin 2 returns both components to the connector over a dedicated 0.80 mm trace on In3.Cu. The return is 15.56 mm long. The 0.70 mm feed spans 20.49 mm on In5.Cu and In2.Cu and uses two through vias. The projected area enclosed by the traces and their terminal connections is 12.57 mm². [Routes](layout.json) · [Loop measurement](loop.json)

Cutting either trace in a copy of the board disconnects its connector pin and preserves the other connection. The module's primary current returns through PWR_MODULE_INPUT_GND. The existing supply pours retain their geometry, and the isolation check found no copper crossing the defined module barriers. [Connector cut checks](primary-cut.json) · [Plane comparison](plane-review.json) · [Isolation](isolation-midlines.json)

KiCad reproduced the copper fills and confirmed both intended pad-group joins. The power board has 380 open connections, zero geometry or schematic-parity violations, and two inherited ERC warnings. Operation under load and physical assembly remain unverified. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Mask and paste](openings.json)
