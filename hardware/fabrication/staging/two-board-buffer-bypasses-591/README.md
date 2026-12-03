# Negative-rail buffer bypass capacitors

N_C71 now shares the front layer with N_U32. Its supply pad is 2.44 mm from the buffer supply pad, down from 12.39 mm. The supply and ground branches each meet at a common tap on the front layer. Two nearby ground traces also touch the N_C71 ground land, preserving ground when its dedicated branch is cut. The interstage connection between pins 3 and 6 stays on the front. The nearest component envelope clears N_C71 by 0.21 mm. [Placement](component-placement.json) · [Copper paths](local-pairs.json) · [Eight branch cut tests](bypass-cuts.json)

N_C88 is 4.69 mm from the N_U49 supply pad, down from 43.43 mm. Its supply branch shares the buffer supply via. Its ground branch uses a separate via in the same ground region. The local ground-return geometry is recorded for load-step qualification. [Bypass distances](neighbor-placement-reviewed.json) · [Layer transitions](nearby-return-bonds.json)

KiCad reproduces the saved copper fill and pad groups with 331 open connections, zero geometry and parity violations and two existing ERC warnings. The signal board still has ten open connections and a missing codec footprint. Both boards remain in layout. [Connectivity](connectivity.json) · [DRC](drc.json) · [Assembly openings](openings.json)
