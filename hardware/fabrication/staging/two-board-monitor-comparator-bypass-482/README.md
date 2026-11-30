# Rail-monitor comparator input bypass

M_C37, the 100 nF bypass assigned to M_U1, now connects to the comparator’s supply pin 3 and the M_J2 pin 6 supply branch. Previously its supply pad shared an isolated copper connection with M_C39, 43.48 mm from M_U1. The new backside placement puts the pad 2.61 mm from pin 3 in plan view. Two 0.30 mm trace segments totaling 2.66 mm meet at a through via. Both segments have adjacent ground copper outside the via clearance. [Bypass measurements](bypass-loop.json) · [Route geometry](layout.json)

The capacitor ground trace is 2.01 mm long and uses the same plated via as the existing ground trace from M_U1 pin 12. The supply and return via centers are 4.77 mm apart. M_C39 pin 1 remains open and still needs its own local connection to M_U3. All other named pad groups match the parent layout. [Native connectivity](connectivity.json) · [Remaining bypass placements](monitor-bypass-placement.json)

The nearest overlapping-height assembly envelope is M_C1, 3.04 mm away. The minimum drill-edge clearance to the plotted mask and paste openings exceeds 0.10 mm. The two contiguous DC-input sheets have a maximum modeled change of 32.45 µΩ (0.058% maximum relative change across 253 contact pairs per sheet at two mesh pitches). [Component placement](component-placement.json) · [Paired placement](placement.json) · [Copper review](plane-review.json) · [DC sheet comparison](dc-plane-comparison.json)

KiCad counts 516 native open connections on the power board. A repeat fill reproduces the saved copper. DRC reports zero geometry and schematic parity findings. The two existing isolated-reference ERC warnings remain. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
