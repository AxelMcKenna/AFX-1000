# C48B · Rotary controls

**Unpowered trial only.** Replace both earlier C48B and C47B knob and dial files. The C48B pushbuttons also have new flat-backed caps. The new caps keep the original grip and pointer groove. The D socket turns a quarter turn relative to the groove and now has a depth stop and a printed spring. No glue, screws or electronics changes are needed.

| Print at 100% in mm | Positions | Diameter × height | First trial | More if accepted |
| --- | --- | --- | ---: | ---: |
| [Small knob](rotary/knob.stl) | P1, P2, P7–P10 | 19.6 × 14 mm | 1 | 5 |
| [Large dial](rotary/dial.stl) | P3–P6, LOW, MID, HIGH and DEPTH | 29.6 × 14 mm | 1 | 3 |

## Try one of each

1. Use a loose Alps RK09K1130AAU. Print the card on A4 at actual size. Check the 100 mm ruler. Only the trial circle and pin pattern are life size. In the full kit the card is in `review/rotary.pdf`.
2. Look down the shaft with the terminal row on the left. Gently find both stops and split the angle. There is no centre detent. The flat should face left at half travel. Stop if the part differs.
3. Slice both caps as supplied, pointer face down and socket up. Check the preview for a clear spring gap, continuous spring walls and a clean bridge over the pointer groove. Keep supports out of the socket. Reject fused gaps, cracks, sag or a damaged first layer.
4. Support the metal body with terminals free. At mid travel put the index at twelve and slide the cap on gently by hand. Stop if it binds. Never force the shaft against a stop, press on a PCB or heat the socket. Check a smooth sweep down to the left and down to the right with no slipping or backlash. Check that normal fingertip use cannot lift the cap off.
5. Repeat with the intended lid and film on an unpowered fitting sample. Check a visible gap around the skirt through the full sweep. Recheck retention after repeated sweeps and again after leaving it seated overnight. Reject rubbing, whitening, split layers, looseness or pointer drift. Record the part lot, printer settings, gap and observations for both sizes before making the rest. Keep trial caps only if undamaged.

![Rotation, printed section and full-size trial](rotary.svg)

## Why the pointer moved

The [Alps drawing on pages 2–3](https://datasheet.lcsc.com/datasheet/pdf/038830e86a5fd7cf612cc52a3b663a4b.pdf) shows the shaft at full counterclockwise with the terminals below. The flat's outward normal is 40° clockwise from twelve. The PCB turns that view clockwise 90°, placing pin 1 at the top of the left row. Half the nominal 280° travel adds 140°. The normal now points left (270°), so the earlier pointer opposite the flat would have pointed right. The new pointer points up. Allow for the specified ±5° total travel tolerance. Check electrical centre separately during calibration.

The controller checks cover 30 terminal drills, their ground, wiper and reference nets, 20 plated mounting slots and ten shaft openings in the printed lids. The smallest nominal planar gap from a rotating grip to a screened feature is 2.14 mm at P2 beside a light opening. These checks do not prove the snap tabs fit actual plated slots or account for print distortion and lateral play.

## Fit and tolerance

The shaft projects 20 mm from the PCB. Subtract the 10 mm lid stack and 9 mm socket depth for **1 mm nominal skirt clearance before film**. The old 12.4 mm recess allowed contact with the lid. The new key starts 3.2 mm inside the skirt, leaving 5.8 mm engagement on the 7 mm flat.

The Ø6 mm shaft measures 4.50 mm across the D. The unloaded spring leaves 4.35 mm. A simple cantilever estimate uses a 10.1 mm arm, 3.8 mm width, 1.8 mm thickness and an illustrative 1.5–3 GPa effective modulus. Positive error means a tighter fit.

| Net dimensional error | Deflection | Estimated transverse force | Nominal surface strain |
| ---: | ---: | ---: | ---: |
| −0.15 mm | 0 mm | 0 N | 0% |
| 0 mm | 0.15 mm | 1.21–2.42 N | 0.40% |
| +0.10 mm | 0.25 mm | 2.02–4.03 N | 0.66% |
| +0.20 mm | 0.35 mm | 2.82–5.65 N | 0.93% |

This calculation cannot predict insertion force, pull-off force, layer adhesion, root stress, fatigue or creep. A small dimensional error can remove preload entirely. Check real samples before committing to the fit. Scaling the whole cap also changes the stop and grip dimensions.
