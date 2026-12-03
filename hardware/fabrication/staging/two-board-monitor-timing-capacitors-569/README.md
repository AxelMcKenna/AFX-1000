# Watchdog timing and undervoltage reference capacitors

N_C99 now connects to watchdog timing input N_U56 pin 5, and M_C10 connects to comparator reference input M_U2 pin 4. Both capacitors sit on the rear side with a local ground via. The nearest component bodies are 0.34 mm and 0.59 mm away, respectively. [Layout](layout.json) · [Placement](component-placement.json)

Both routes have a continuous ground reference outside the terminal antipads. The new timing via clears the reference plane under one edge of its own terminal, N_U56 pin 5. Ground remains under 78% of the pad and under its center. All previously connected ground regions remain intact. The largest modeled port-pair resistance change in the affected supply planes was 108.8 µΩ across the two mesh resolutions. [Ground coverage](pad-review.json) · [Supply plane model](dc-plane-comparison.json)

KiCad reports 357 open connections, zero geometric or schematic parity violations and two inherited ERC warnings on the negative-source isolators. An independent refill reproduced the saved copper. Removing either signal via restores that net’s original pad groups. Full routing, enclosure fit and manufacturing qualification remain open. [Connectivity](connectivity.json) · [Design rules](drc.json) · [Electrical rules](erc.json)
