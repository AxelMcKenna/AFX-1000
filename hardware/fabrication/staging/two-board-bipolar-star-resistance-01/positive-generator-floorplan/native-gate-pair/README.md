# Positive disconnect gate pair

Both MOSFET gates are connected in the saved native preview. The 11.50 mm connection uses 0.25 mm copper and two conventional 0.60/0.30 mm through-vias with a trunk on In3.Cu. The minimum measured clearance between the trial’s local routing and foreign fixed copper is 0.216 mm. The drill screen finds zero SMD-land intrusions or drill edges within 0.10 mm of a land. KiCad reports 299 opens after refilling the 14 rail zones. [Gate geometry](gate-pair.json) · [Native pad connectivity and copper clearance](route-audit.json) · [Via and solder lands](lands.json) · [Refill result](native-refill.json)

At 70 µm copper, 85 °C and 0.075 mm mesh, the generator-to-switch copper measures 0.51958 mΩ, the common-source bridge 0.07466 mΩ and the protected output 0.33217 mΩ. Their total is **0.92640 mΩ**, compared with 0.89991 mΩ before the gate clearance was introduced. The 22 Ω damping resistor, 20 MΩ gate bleed and isolated gate driver still require connections. The driver loop, loaded turn-off time and the actual fabricated stack remain unverified. [Resistance by physical terminal](resistance.json)

Apply this incremental patch to the preceding relay-and-bypass preview. The replay reproduces the saved PCB byte for byte in both directions. [Previous preview](../native-relay-and-bypass/README.md) · [Board patch](gate-pair.patch) · [Replay hashes](patch.json)
