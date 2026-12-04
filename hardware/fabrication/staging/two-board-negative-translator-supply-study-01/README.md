# Three raw 5 V connections at the negative startup translators

The existing plated N_J1 pin 3 supplies N_U16 pin 8, N_U27 pin 1 and N_U27 pin 5 in this layout study. KiCad finds 264 opens on the study and 267 on its parent. Removing the final branch at each receiver in turn restores one open and preserves both other branches. [Native pad groups](native-partitions.json) · [Independent branch cuts](independent-branches.json)

N_U16 and N_U27 share the feed from N_J1. The paths to their supply lands are 18.53 mm and 26.32 mm long. Their four through vias use 0.60 mm lands with 0.30 mm drills. The source-side ground stitch is 3.29 mm from the first layer change. The extra 5 V branch to N_U27 pin 5 adds a fifth supply via. The auxiliary 2.5 V connection beside it preserves its 0.40 mm width, with a 0.82 mm tap replacing a 1.92 mm segment. [Routes](routes.json) · [Supply clearances](supply-clearances.json) · [Direction and auxiliary clearances](direction-clearances.json)

The negative 12 V source plane has ten contacts in the analyzed back-copper field. The geometric check on the three supply connections and the new ground stitch preserves the reachable contact pairs at twelve widths from 0.25 through 5.00 mm. The saved native fill and the fabrication checks for this study are pending. [Contact-width comparison](negative-source-widths.json)

The patch applies to the power PCB whose SHA-256 is `dca1747f762a432c48cdf95ff5a6bc69927ca11a271ae7cc2c4791cbcb47c759`. Use `git apply --unidiff-zero raw-supply.patch` from a working directory containing that board as `power_protection.kicad_pcb`. The resulting study SHA-256 is `d324e54ea1eb1c1a5757d4fddc270da6074e54898036e9bbeb68286ead836f05`. [Layout patch](raw-supply.patch)
