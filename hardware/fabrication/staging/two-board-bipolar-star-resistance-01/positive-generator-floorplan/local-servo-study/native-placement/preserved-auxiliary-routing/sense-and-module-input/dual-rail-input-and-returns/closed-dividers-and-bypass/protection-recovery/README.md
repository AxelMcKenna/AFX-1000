# Protection and regulator supply recovery

Twenty short same-layer routes restore earlier physical pad groups in the dual-regulator placement. KiCad reopened the board at 298 unconnected items, down from 318 immediately before these routes. The partition check covers all 3,481 numbered physical lands. Each new segment lands in the intended group on its assigned net and has no dangling endpoint.

The RAW_P22 rectifier and regulator banks previously ended 0.882 mm apart on the back. A 0.950 mm trace retains the 0.8 mm width of both incoming conductors. The saved board now places P_D1 pin 1, all four rectifier reservoir and bypass capacitors, P_U7 input pins 5, 7 and 8, P_U5 pin 4, P_C59 and P_C60 in one physical group. The remaining joins include control signals, the 2.5 V auxiliary supply, fan logic and local returns. No new via is used.

The patch applies directly to the paired-disconnect layout named in its path. It reconstructs the 298-open study including both regulator loops, the component relocations and all twenty recovered routes. The 258-open paired-disconnect parent still contains connections requiring recovery after those relocations. This study remains outside the fabrication selection.

The feedback loop screen in the parent directory uses the physical divider branches and connector returns on the 318-open predecessor. Across 768 electrical model corners per rail the minimum phase margins are 57.44° on +19 V and 56.37° on +12 V. Each response has one downward unity-gain crossing. The model uses an ideal connector ground, simple distributed interconnect and a two-pole amplifier. It does not include capacitor ESR/ESL, measured parasitics, thermal behavior or hardware response.
