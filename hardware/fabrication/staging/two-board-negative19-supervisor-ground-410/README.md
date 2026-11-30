# Negative 19 V startup supervisor ground

N_U52 pad 2 now connects to the common ground network through a 1.44 mm front trace and one 0.65 mm via with a 0.30 mm drill. Two segments on the conditioned arm input were replaced with a 4.47 mm detour so ground could escape the supervisor package. Both traces have continuous In1.Cu ground coverage. [Route coordinates](layout.json) · [Ground coverage and replaced segments](plane-review.json)

KiCad verified that only the supervisor ground pad joined a new group. The power board has 659 open connections. Geometry and schematic parity checks passed, the saved zones reproduce on refill, and the isolation-package midlines remain clear. The schematic retains two isolated-reference ERC warnings. [Pad connectivity](connectivity.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json) · [ERC](erc.json)

N_C91 is the 100 nF bypass capacitor specified for N_U52. Its ground pad remains open. The component placements match the enclosure capture, and loaded startup behavior remains unverified. [Placement check](placement.json)
