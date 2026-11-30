# Rail monitoring and negative startup

Five traces close connections on the existing power board. Each route stays on one layer and uses existing pads or vias for its endpoints. [Route geometry](layout.json)

| Net | Endpoints on the new trace | Layer | Width | Length |
| --- | --- | --- | ---: | ---: |
| PWR_N12 | E_C16 pad 2 to M_R104 pad 1 | Back | 0.45 mm | 15.31 mm |
| N19_ISO24 | N_R56 pad 1 to converter N_U17 pad 4 | Front | 0.50 mm | 16.09 mm |
| PWR_N19_SOURCE | N_C27 pad 2 to converter N_U17 pad 6 | In2.Cu | 0.65 mm | 18.69 mm |
| N12_INTVCC | Existing via on the N_U24 supply to N_U23 pad 22 | Front | 0.20 mm | 21.65 mm |
| PWR_P12 | E_R24 pad 1 to E_C12 pad 1 | Front | 0.20 mm | 19.77 mm |

The N_U17 secondary output and return retain their local bypass capacitor N_C5. The narrow PWR_P12 branch feeds a 47 kΩ resistor. KiCad verified the five pad-group joins and preserved all other pad groups, leaving 684 open connections. Geometry and schematic parity checks pass. Each trace has ground coverage on an adjacent layer outside plated-terminal clearances. The revised copper clears the surveyed isolation-package midlines. [Connectivity](connectivity.json) · [Copper checks](plane-review.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json)

The power schematic retains two isolated-reference ERC warnings. Component placements match the enclosure capture. Full housing fit and loaded rail behavior remain unverified. [ERC](erc.json) · [Placement](placement.json)
