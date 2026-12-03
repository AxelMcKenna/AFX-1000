# 17 V rectifier to regulator supply

The RAW_P17 trace connects the P_D3 rectifier and reservoir capacitors to the P_U8 regulator input and its local bypass capacitors. The 0.80 mm wide trace runs 48.27 mm across F.Cu, In2.Cu and B.Cu. Both layer changes use 0.60 mm vias with 0.30 mm drills. Cutting the new trace restores the two previous pad groups. [Copper layout](layout.json) · [Cut test](monitor-cut-0.json) · [Plotted copper](rail-artwork.json)

The front and In2 sections share the In1 ground plane. An added ground fill under the front trace joins that plane. At the transition to the back, the nearest ground via joining In1 to In6 is 1.35 mm away. The closest screened switching conductor on the route layers or either neighboring layer is 1.10 mm away. [Refilled ground](ground-corridor-0.json) · [Switching clearance](switching-clearance.json)

At the project’s modeled steady load of 156.3 mA, the new track alone drops 9.03 mV assuming 18 µm copper at 20 °C. Via barrels and joints add resistance. Finished copper thickness, load transients and thermal performance still need manufacturing or bench verification. [DC estimate](rail-resistance.json)

KiCad reports 294 open connections, zero geometry or schematic-parity violations and two existing ERC warnings. An independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
