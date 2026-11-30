# Negative 19 V source and post-filter distribution

The 0.65 mm trace on In5.Cu connects the negative-rail supervisor branch at N_U20 and N_U21 to the source network at N_U17 pad 6. It runs 30.83 mm from an existing via to the converter’s plated terminal. A separate 1.00 mm trace on In2.Cu connects the N_C14/N_C15 return branch to the N_C21/N_C22 and N_Q1 branch of PWR_N19_POST_NF. It runs 44.18 mm between existing vias. [Route geometry](layout.json)

KiCad verified exactly two pad-group joins, leaving 682 open connections. The traces have continuous adjacent ground coverage outside the plated-terminal clearances. The board passes geometry and schematic-parity checks. The surveyed isolation-package midlines remain clear. [Connectivity](connectivity.json) · [Copper checks](plane-review.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json)

The power schematic retains two isolated-reference ERC warnings. The power and signal board placements match the enclosure capture. Loaded rail performance and full housing fit remain unverified. [ERC](erc.json) · [Placement](placement.json)
