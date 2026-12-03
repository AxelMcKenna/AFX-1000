# Isolator supply and protection reference

A 15.29 mm branch connects the 2.5 V auxiliary rail to E_U3 and its 100 nF bypass capacitor E_C9. The regulator now reaches 228 of 230 assigned pads. Modeling the added traces with 18 µm copper at room temperature gives 56.3 mΩ and a 0.96 mV drop at 17 mA. The estimate covers the new traces only. The signal-via clearance holes reach the edges of the E_C13 and E_U3 supply pads on the reference layer. Each pad retains at least 94% ground coverage. [Pad edge review](terminal-clearance.json) [Supply model and source groups](aux-load.json) · [Skyworks Si8751 supply specifications](https://www.skyworksinc.com/-/media/Skyworks/SL/documents/public/data-sheets/Si8751-2.pdf)

The protection reference runs 50.04 mm from N_J1 pin 8 to the N_R29 pin 1 group. Its back-layer approach to N_R29 clears the pass-gate copper by at least 1.65 mm. The reference and isolator branches each use two signal vias and one ground stitch. [Route geometry](layout.json) · [Gate clearances](switching-clearance.json) · [Return path at N_R29](ground-corridor-1.json)

KiCad reports 344 opens and zero geometry or schematic parity violations. Two existing ERC warnings remain on the negative-source isolators. On In3, two refill edge changes outside the 5 mm via neighborhoods stay within 0.005 mm of the new DC input copper. Local width probes retain their connections. [DC input copper](remote-plane-edge.json)

Separate cut tests restore the previous pad groups. Loaded performance and manufacturing qualification remain open. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
