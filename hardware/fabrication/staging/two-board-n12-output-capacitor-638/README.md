# Negative 12 V output capacitor to the rail header

The copper connects E_C16 pin 2 to E_J3 pin 5 along five sections with four 0.30 mm plated transfers. The protected MOSFET output remains a separate pad group. Removing these sections and transfers restores the parent pad groups and zone fills. [Layout](layout.json) · [Cut and refill](reverse.json)

At 70 µm copper and 85 °C the 0.05 mm mesh estimates 11.80 mΩ between the front annuli of the capacitor and header. The two routes that reuse more of the existing copper modeled at 94.68 and 103.95 mΩ under the same conditions. The model uses 1.6 mm board thickness, uniformly spaced layers and 25 µm barrel plating. Header contact resistance, capacitor ESR, actual copper thickness, thermal performance and transient behavior still need verification. [Resistance comparison](feed-comparison.json)

The shorter four-transfer trial modeled at 9.16 mΩ and removed adjacent ground beneath E28_ANA_FOLLOW and an existing −12 V trace. This layout preserves that ground on both traces. The ground region counts match the parent on every affected layer, and all 24 sampled supply-plane width checks retain their previous contact pairs. [Direct trial](../n12-output-feed-trials-01/four-transfers/fill-effects.json) · [Ground coverage](fill-effects.json) · [Supply-plane widths](all-supply-widths.json)

KiCad reports 283 opens, zero geometry violations, zero schematic-parity issues and two existing ERC warnings. An independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Plane changes](fill-effects.json) · [Mask and paste](openings.json)
