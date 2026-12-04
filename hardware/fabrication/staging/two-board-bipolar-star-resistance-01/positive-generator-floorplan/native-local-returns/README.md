# Positive generator local returns

The saved KiCad preview measures **0.8991 mΩ** between the generator and fixed +19 V output at 70 µm copper and 85 °C. On the finest 0.075 mm mesh, the regulator-to-switch copper contributes 0.5190 mΩ, the common-source bridge 0.0724 mΩ and the protected output 0.3077 mΩ. The separate output-capacitor path measures 0.2109 mΩ. The previous preview measured 0.8923 mΩ end to end. [Per-leg mesh results](resistance.json)

R23 stays near the servo amplifier. Nine local connections restore ground to the regulator, its capacitors and the fan circuitry. Moving P_C35 and replacing the ground via beneath the fan regulator clear both previous solder-land conflicts. All 1,946 through-via drill edges clear the surface-mount lands by more than 0.10 mm. [Board changes](setup.json) · [Via and land measurements](lands.json) · [Placement verification](placement-verification.json)

The regulator retains 47.19 mm² of contiguous backside output copper inside its 48 mm² allocation. Thirteen power-transfer centers fall inside this area. A 385 W/(m·K) copper-only model gives 21.86 K/W from the exposed pad to the backside collector, or 2.68 °C at the allocated 0.122 W. The collector is isothermal in this calculation. Package resistance, board-to-air resistance and enclosure cooling require separate assessment. [Thermal geometry and mesh convergence](thermal.json)

KiCad reports 311 opens after refilling the 14 new rail zones. The previous preview had 317 opens and its revision 640 source had 282. Relay, control and rail connections still require routing and a complete board refill. This preview is an unselected engineering trial. [Native connectivity](native-refill.json) · [Saved zone geometry](serialized-zones.json)

Apply the previous takeoff patch to its revision 640 source, then apply the local-returns patch in the same isolated worktree. Forward replay reproduced the exact saved KiCad file and reverse replay recovered the prior preview. [Previous patch](../native-takeoff-preview/positive-takeoff-preview.patch) · [Local-returns patch](local-returns.patch) · [Replay hashes](patch.json)
