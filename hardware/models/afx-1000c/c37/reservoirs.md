# C37 · Capacitor fit and wiring

**Unpowered work only.** Disconnect W.J1 and check discharge. Do the [loose harness tests](TEST.md#loose-harness-acceptance) before fitting the cable capacitor. Request the supplier’s prefit record for any harness delivered with the capacitor installed. Use the [second meter sheet](fit-record.html) after fitting it.

![Power board detail and cable tap polarity](reservoirs.svg)

## Part selection

These are candidates for one unit. All three are polarised electrolytics with ±20% tolerance. The 10 V markings in the earlier lists and W.C7 design are minimum ratings. Higher voltage ratings keep the original capacitances. The [order list](orders.csv) includes the full minimum quantities at the first distributor price break. Recheck stock, price and drawings before ordering.

| Location and listing | Series drawing | Maximum body diameter × length | Lead pitch | Ripple current at 105 °C | Lot cost incl GST |
| --- | --- | --- | --- | --- | --- |
| W.C7 · [LKMB0901V470MF](https://www.lcsc.com/product-detail/C442859.html) | [Ymin LKM pp. 99–100](https://datasheet.lcsc.com/datasheet/pdf/14f2a501fb50c2dc936073b196e7e91a.pdf) | 5.5 × 10 mm | 2 mm | 345 mA at 100 kHz | 10 for NZ$1.61 |
| W.C8 · [50PX220MEFC10X12.5](https://www.lcsc.com/product-detail/C88723.html) | [Rubycon PX](https://datasheet.lcsc.com/datasheet/pdf/1f06f8929b144e399833f605cc15b596.pdf) | 10.5 × 14 mm | 5 mm | 360 mA at 120 Hz | 5 for NZ$1.30 |
| P.J4 cable · [16ZLH470MEFC8X11.5](https://www.lcsc.com/product-detail/C109066.html) | [Rubycon ZLH](https://datasheet.lcsc.com/datasheet/pdf/50f3a841f85dfb5d88741d8067095ef9.pdf) | 8.5 × 13 mm | 3.5 mm | 945 mA at 100 kHz | 5 for NZ$1.28 |

The frequency matters. Apply each manufacturer's ripple multipliers to the measured spectrum and check startup, ringing, dissipation, temperature and life at actual load. The 56 mΩ figure for ZLH is an impedance limit at 100 kHz and 20 °C. It cannot establish inrush current or low-frequency ESR. Verify the cable loop with the display switching and the audio insert running. Keep the vent clear.

## Dry fit before soldering

Use the front of W with the USB socket at the rear. All X coordinates below are measured in mm from the left PCB edge. These are assembly limits to check on the first unit. KiCad verifies the hole layout. Placement, lead tolerances and wire movement still need inspection.

1. Check finished holes against actual leads. C7 has 0.8 mm holes and 0.50 ±0.05 mm leads. C8 has 1.0 mm holes and nominal 0.6 mm leads. Confirm 0.75 mm finished holes for the PH header against the [JST drawing](https://datasheet.lcsc.com/datasheet/pdf/6324c8615b21464c92f0a46fe6f6545c.pdf). Reject any part needing forced insertion. Measure assembled heights from the PCB surface, including lead standoff.
2. Fit [A1](https://www.pololu.com/product/5588) component side up with its body extending left of the pins. Confirm VIN at W.A1.1 by the board legend. The manufacturer's dimension photo shows the **bottom**. For C7 centred at X 85 allow 0.25 mm displacement toward A1 and 2.75 mm radius. Keep A1 inside X 81.5 for at least 0.5 mm separation. Check actual clearance along the full body and keep C7 upright.
3. Fit J24 and C8 together. The header begins at X 87.3. C8 centred at X 80.5 leaves 1.8 mm to that wall at nominal diameter. The original 6 × 9 mm plug envelope extends farther left to X 86. A can at maximum diameter leaves only 0.25 mm there, before placement error. **Keep the mated housing and wires at X ≥86.75 alongside C8.** With the can displaced 0.25 mm right its outer edge reaches X 86.0. Confirm at least 0.75 mm separation throughout insertion, withdrawal and lid movement. Route the pair away from C8, keeping the original 18 mm height limit above W. If the wires spring back or the gap closes, stop and revise the routing.
4. Check the height and clearance after soldering. The installed height limits for C7 and C8 leave 2 mm above the maximum catalogue body lengths for seating variation. Trim tails to ≤2.5 mm below W. Inspect the underside after trimming.

## Fit the display reservoir last on the loose cable

- Request four 170 mm 22 AWG leads with XHP-4 at P and bare tails at W. Keep 1 and 2 as the Seed pair. Mark the 3 and 4 pair from the connector drawing. Leave the crimp terminals alone. A single crimp takes one wire.
- After the [meter sheet](harness.html) passes, use two individually insulated branch joints near P.J4 on the continuous display wires. Slide sleeves on from the open W ends first. Stagger the stripped windows, reject nicked strands and keep the joints outside the flexing section. Use the shortest practical leads from positive to 3 and striped negative to 4. Inspect before covering. Support the body against the insulated bundle with a soft restraint. Keep heatshrink and strain relief clear of the vent. Use a harness shop if the joints cannot be made reliably. Quote that work separately.
- With both ends still clear of boards, recheck four paths at ≤34.2 mΩ including uncertainty and the other five XHP-4 isolation pairs at ≥1 MΩ. **Do not apply the bare-wire insulation rule across 3 and 4 after fitting the capacitor.** Inspect polarity against the labelled pins and check 376–564 µF at 120 Hz with a suitable meter under the manufacturer's test conditions. Preserve both records. Recheck for shorts and verify leakage separately on an approved fixture. Rework requires repeating the affected tests from the bare-wire stage.
- Lay the capacitor horizontally along the cable to the left of P.J4 with the vent facing left and terminals toward the plug. Reserve a **28 × 19 × 15 mm** space for the restrained body and taps. Viewed from above with the rear at the top, use X 117–145 mm from the left edge, Y 36–55 mm from the rear and Z 8–23 mm above the outside bottom of the tray, excluding feet. Keep the other cables clear of this space.
- The [tray check](../c36/mechanical/fit.json) adds 2 mm around this volume during straight lid insertion. It leaves 1.9 mm below panel tails with a 2.5 mm trim limit and assumes rear components project at most 5 mm left of their leftmost pad centre. Check wire bends, restraint, plug access and actual motion independently.
- Anchor the W end and dry-close the lid. Confirm full seating, vent clearance, no pinching against the Seed, panel tails or tray, and removal by the housing without loading a solder joint. Record photographs and measured gaps. Return to the [release record](TEST.md).
