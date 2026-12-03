# Servo negative-rail bulk bypass

The 1 µF P_C62 capacitor sits beside the 100 nF P_C61 bypass at the servo amplifier. They share the existing supply and ground vias. The P_C62 supply trace is 1.47 mm long and its ground trace is 0.68 mm long. Moving the capacitor eliminated one ground via at its former location. All fifteen RAW_N22 pads now share copper. [Connected pads](raw-negative-rail.json) · [Layout](layout.json)

The closest component body clears P_C62 by 0.255 mm and the nearest courtyard clears it by 0.265 mm. [Mechanical envelopes](component-placement.json) · [Courtyard check](courtyard-proof.json)

KiCad reports 338 open connections and zero geometry or schematic-parity violations. Independent refill reproduced the saved copper. Cutting the new supply trace restores the former RAW_N22 pad groups. Cutting the new ground trace isolates only P_C62 pin 2. The two existing ERC warnings concern the negative-source isolators. [Connectivity](connectivity.json) · [DRC](drc.json) · [Ground cut](capacitor-ground-cut.json)
