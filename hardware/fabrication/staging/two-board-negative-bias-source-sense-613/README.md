# Negative 12 V bias source sense

N_R80 now samples PWR_N12_SOURCE through a 10.26 mm sensing branch. The other pad connects to the existing N12_BIAS_SENSE group through a 0.14 mm trace. The move removes nine segments from the former resistor connection. The nearest modeled body is 0.66 mm away. [Placement](component-placement.json) · [Layout](layout.json) · [Courtyard clearances](courtyard-proof.json)

The branch picks up the negative source rail at N_C36 pin 2 on the back of the board. Its through-via clears the other existing source conductors. The new through-via has a bonded ground return 1.54 mm away. The filled ground planes cover both traces outside terminal clearances. A cut test restores the previous source pad groups. [Branch contacts](source-branch.json) · [Ground return](ground-corridor-0.json) · [Sense trace](ground-corridor-1.json) · [Cut test](monitor-cut-0.json)

Across both mesh pitches the largest modeled change in supply-terminal resistance was 0.00 µΩ. All tested terminal pairs retained their sampled widths. [Supply widths](all-supply-widths.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 308 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. An independent refill reproduces the saved copper. Negative-rail startup performance, housing fit and manufacturing qualification still require verification. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
