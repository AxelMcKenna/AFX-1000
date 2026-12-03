# Rail-monitor gate supply

The 100 nF bypass capacitor M_C46 now sits 2.09 mm from the gate supply pad, down from 12.29 mm. Its supply land touches the new feed. Its ground branch reaches the ground via in 0.47 mm. The nearest component courtyard clears it by 0.28 mm. [Capacitor connectivity](decoupling.json) · [Placement](component-placement.json) · [Courtyard](courtyard-proof.json)

M_U10 pin 14 now connects to the 3.3 V I/O supply through a 3.14 mm front-layer trace. Opening the trace between M_U10 and M_C46 restores the previous pad groups while leaving the capacitor connected to the supply. [Cut test](monitor-cut-0.json) The undervoltage status signal retains its connection between M_R79 and M_U10 through In5.Cu. Its two layer transitions have bonded ground connections 1.49 mm and 1.48 mm away. [Routing](layout.json) · [Ground return](ground-corridor-1.json)

The three via holes constrict local 2 mm and 3 mm paths on the two DC-input planes. All previously connected plated contact pairs remain reachable at the sampled widths from 0.5 mm to 8 mm. Across both nominal meshes the largest increase in pair resistance is 108.1 µΩ, or 0.54 mV at 5 A. The largest modeled sheet current per unit width in the reviewed area rises from 1.13 to 1.88 A/mm. Input drop and temperature at load still require hardware measurements. [Sheet calculations](supply-current.json) · [Local copper widths](all-local-widths.json)

KiCad reports 326 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. [DRC](drc.json) · [Connectivity and refill](connectivity.json)
