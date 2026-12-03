# Negative bias overvoltage monitor divider

M_R68 now connects REF_2V5 to NBIAS_R_OV_REF_BASE. Its 5.90 mm divider-output trace reaches the M_R69 group through a single via. Its other pad has a 7.88 mm pickup from the existing reference network. Removing that pickup isolates only M_R68 pin 1. [Layout](layout.json) · [Output cut](monitor-cut-0.json) · [Reference pickup cut](bias-supply-cut.json)

At the former resistor site, 2.95 mm of 0.30 mm front-layer copper connects the three existing reference branches. Their continuity previously depended on the resistor land. The new output via has a bonded ground return 1.82 mm away. The adjacent ground covers each new route outside terminal antipads. [Placement](component-placement.json) · [Output ground return](ground-corridor-0.json) · [Reference junction](ground-corridor-2.json)

The divider via displaces 0.79 mm² of DC input copper on each of In2 and In3. Its antipad covers one original perimeter probe. The remaining 0.5 mm and 1.0 mm local corridors stay connected, all tested supply-terminal pairs retain their original paths, and the largest modeled pair-resistance change is below 0.071%. [Local probes](all-local-widths.json) · [Surviving corridors](plane-corridors.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 304 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. An independent refill reproduces the saved copper. Threshold accuracy, housing fit and manufacturing qualification still require verification. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
