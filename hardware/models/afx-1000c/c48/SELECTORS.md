# C48B · Try the four slide switches

**Unpowered fit and continuity check.** This 64 × 48 mm fixture reproduces the four lid openings and the 7.6 mm space above the controller board. Use loose samples from the intended lot and a continuity meter. No controller, power source, solder or full-size lid is needed. The swing release stays in place. S33 selects its effect.

[Print the A4 card](selectors.svg) at 100% and check the 100 mm scale. The pin view reverses left and right. The ZIP includes a PDF.

| Print | Quantity | Orientation |
| --- | ---: | --- |
| [switchPlate](selector-fit/switchPlate.stl) | 1 | Flat, 1.6 mm thick. Holds loose switches. |
| [switchDeck](selector-fit/switchDeck.stl) | 1 | Flat face on the bed, four posts up. |
| [slide](selector-fit/slide.stl) | 3 | Wide flange on the bed. Use on S30, S31 and S33. |
| [dry](selector-fit/dry.stl) | 1 | Wide flange on the bed. Taller 9.2 mm part for S32 only. |

Use the intended material, layer height and print settings. Check both 64 mm edges and the 48 mm depth. Keep the sockets in the caps clear of support and first-layer bulging. The two disposable pieces use about 15.8 g of solid PLA. Reuse the four caps if undamaged. The four M3 × 6 screws can come from the existing allocation. Check the 2.55 mm pilots with a spare screw first.

![Actuator side, pin side and continuity pairs](selectors.svg)

## Fit without solder

1. Lay the plate flat with the notch along the far edge, **left of centre**. From left to right in the rear row fit S30, S31 and S32. S33 sits nearer you. The 4 mm gap between pins 1 and 2 goes on the **left** when looking at the actuators. The two end slots are for the frame tabs.
2. Check the contact pairs on the card before fitting caps. Test each position from both directions. Place each switch square against the plate. The relief holes give room for print error, so centre each switch and hold it still during the check. Use removable tape on the body if needed. Never bend a terminal to make it fit.
3. Push the caps lightly over the fins. Lower the deck over them with both notches aligned, posts toward the switch plate. All four posts should seat without screws. Support both plates, turn over left to right and fit the four screws from the pin side. Tighten only until seated. Stop if a pilot splits, the plate bows or the caps bind.
4. Check the same contacts again at every detent. The taller dry cap must reach both stops. The release selector must settle positively in its middle position. Test with the intended overlay thickness. Reject rubbing, a cap lifting off its fin, lost travel, a displaced switch, a switch that will not stay selected or intermittent contact. Record the supplier, lot, observed pairs and any fit problems before releasing the PCB footprint.

## What the meter should show

These pin numbers refer to the C48B footprint. Use the illustrated pin view when probing. The table applies to **loose switches**. Every pair omitted at a detent should be open. Check both poles of S32 independently, including isolation between rows. Do not apply power or short the board connector to simulate a switch.

| Switch | Left stop | Centre | Right stop |
| --- | --- | --- | --- |
| S30 | USER closes 1–2, grounding K29 | — | DEF closes 2–3 |
| S31 | SEND closes 1–2, grounding D25 | — | MAIN closes 2–3 |
| S32 | DRY closes 1–2 and 4–5. MANUAL_N is disconnected from +3V3 and D0 goes low. | — | FX closes 2–3 and 5–6. MANUAL_N connects to +3V3 and D0 opens. |
| S33 | SPIN closes 1–2, grounding K30 | ECHO closes 2–3. Neither input is grounded. | VINYL closes 2–4, grounding K31 |

**S33 pin 2 must be common.** Pin 3 is an unused throw. A switch with a different common can make two positions indistinguishable in software. The [SS13D07VG4 drawing, page 4](https://datasheet.lcsc.com/datasheet/pdf/39fcef34462917ff9922c33e708581d0.pdf) shows a four-hole layout but uses a linked pair in its schematic without numbering the four physical terminals. The asymmetric pitch identifies the intended orientation. Confirm the actual contact sequence with a sample. Do not infer it solely from the drawing.

## What the geometry establishes

| Order item | Terminal centres | Frame slots | Stroke | Minimum remaining X / Y clearance per side |
| --- | --- | --- | ---: | ---: |
| [S30, S31 · C2939726](https://datasheet.lcsc.com/datasheet/pdf/fc00332c0260ee59766ae41ede0b2943.pdf) | 2 + 2 mm | 8.3 mm apart | 2 mm | 0.190 / 0.140 mm |
| [S32 · C431542](https://datasheet.lcsc.com/datasheet/pdf/257b9c94564ec11493db9cf754f9732e.pdf) | 2.5 + 2.5 mm, rows 3.4 mm apart | None | 2 mm | 0.175 / 0.150 mm |
| [S33 · C2681578](https://datasheet.lcsc.com/datasheet/pdf/39fcef34462917ff9922c33e708581d0.pdf) | 4 + 2 + 2 mm | 12.4 mm apart | 4 mm | 0.190 / 0.140 mm |

The C48B verifier compares all 16 plated holes and six unplated slots against the controller drill files. It checks the full translating cap envelope against the exported right lid and fixture. With the body seated, a 2 mm square fin in a 2.32 mm pocket has 0.16 mm side play. S32 has 0.15 mm with a 1.5 mm fin in a 1.8 mm pocket. The table includes that play. Even with the flange against the lid, calculated fin engagement is 3 mm on the three standard caps and 1.25 mm on S32. These are nominal dimensions. Tilt, switch centring, mould tolerances, print shrinkage, wear and film registration can consume the remaining space.

**The printed plate does not certify the PCB holes.** Its bores are 1.30 mm and the tab reliefs are 1.50 × 2.40 mm rectangles. The PCB calls for 0.95 mm plated holes and 1.10 × 2.00 mm rounded unplated slots. Check actual pin sections, tab geometry, finished hole tolerances and alignment with the supplier. Recheck the completed unpowered lid before closing the case.
