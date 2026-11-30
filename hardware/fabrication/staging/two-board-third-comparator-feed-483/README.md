# Third rail-monitor comparator supply and bypass

M_U3 pin 3 and M_C39 pin 1 now share the regulated 5 V branch from M_J2 pin 6 and M_U1 pin 3. Moving the 100 nF capacitor to the back of the board reduces its planar pad-to-pin distance from 36.86 mm to 0.93 mm. The two local supply traces total 3.11 mm. The capacitor ground trace runs 0.87 mm to a plated via contacting both adjacent ground planes. [Bypass measurements](bypass-loop.json) · [Placement measurements](monitor-bypass-placement.json)

The 0.40 mm supply feed runs 18.05 mm on In5.Cu. The front-side P19_OV_OK trace moves locally to clear the new supply via. Its parallel overlap with N19_OV_REF_BASE remains 4.895 mm and the copper gap increases from 0.258 to 0.291 mm. [Route geometry](layout.json) · [Adjacency](adjacency.json) · [Copper review](plane-review.json)

The nearest component body at the installed height is M_C18, 2.85 mm away. The capacitor envelope clears the nearest mounting hole edge by 3.63 mm. The minimum drill-edge gap across the four plotted mask and paste layers is 0.120 mm. The largest modeled DC-input sheet change across 253 contact pairs at two mesh pitches is 0.04 µΩ. [Component envelope](component-placement.json) · [Paired placement](placement.json) · [DC sheet comparison](dc-plane-comparison.json)

KiCad reports 514 power-board opens, down from 516. A fresh fill reproduces the saved copper and all named pad groups match the intended joins. Geometry and schematic parity pass. The two existing isolated-reference ERC warnings remain. The signal board has 21 opens. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
