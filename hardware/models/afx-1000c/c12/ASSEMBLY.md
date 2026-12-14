# C12 · Assemble the lid as one module

[Parts and checks](README.md) · [Full-size artwork](mechanical/legends.svg) · [Print counts](mechanical/print.csv) · [Cable map](harness.csv)

**Fabrication hold.** Verify a loose SS13D07VG4 from the intended lot before committing to copper. Looking from the actuator side, identify the staggered pin 1 and use a continuity meter. The common must be 2, making contact with 1, then 3, then 4 from SPIN to VINYL. Stop on any discrepancy.

**Prototype fit guide.** Start with the small fit piece. Hold the board order and powered tests until the part drawings, factory preview, supply protection and clearances have been reviewed. Keep the power supply and USB unplugged for every step here.

![Top layout of C12](mechanical/assembly.svg)

## 1 · Check the feel before printing the case

Print one `fit`, two `keycap` parts, the lever and the keeper from [chassis.scad](mechanical/chassis.scad). These can be used again. Check the 2.55 mm pilots with an M3 screw. Try the caps 13 mm apart under a scrap of the actual skin. They must move independently without scraping. Check the bearing with the return loop in place. The key stem is 9 mm in a 10 mm opening. Allow for shrinkage, burrs and film. The 11.4 mm flange should stay captive even at full lateral displacement. Verify 0.8 mm nominal vertical clearance with a 5 mm switch on a PCB whose top is 7.6 mm below the lid underside. Reject binding, preload or a cap that escapes. Check the 1.55 mm nominal sensor gap and both stops on the complete assembly.

Print the four interface samples in the same orientation and material as the final parts. Keep these separate from the case. They are cropped from the working openings.

| File stem | Test before making the case |
| --- | --- |
| digitsFit | Hold three displays at 15 mm pitch. Test the skin too. The bodies must clear without pushing the thin webs aside. |
| powerFit | Use a 1.6 mm dummy board on the single test boss at x 16, y 6.7 in tray coordinates. Its rear edge is 2.7 mm inside the back. Check full USB-C insertion and both switch stops. |
| rcaFit | Dry fit one jack, insulators and cable. Check barrel reach and that plugging in does not shift the saddle. |
| serviceFit | Check the actual VBUS-blocked extension and strain relief through the service opening. Allow for the 22.62 mm horizontal offset to the processor in the full tray. |

Use the [print list](mechanical/print.csv) for the remaining parts. The largest half is 186 × 157 mm. Leave room for the brim and support the lever posts. Bond the two empty lid halves on a flat surface, then bond the two tray halves separately. Centre the floor splice at (186, 54) mm. Keep adhesive out of the pilots and the lid removable. Never use the circuit board to straighten a bowed lid.

## 2 · Finish the panel at the bench

Choose a single placement option before quoting. For [162 factory placements](controller/assembly-bom-owner.csv), fit the one loose AS5600-ASOT on the panel you use. Solder U16 before fitting bulky parts. Match the dot to pad 1, tack opposite corners, inspect alignment, solder the remaining pins, then check for bridges under magnification. Pins 1 and 2 share 3.3 V by design. Pins 4 and 8 share ground. Check that the body stays centred under the magnet. With [163 factory placements](controller/assembly-bom.csv), inspect the installed U16 and skip that step.

The eight E pads are part of the PCB. Leave them covered by solder mask. Leave the Seed out until the sockets are soldered and inspected.

| Face | Parts to fit | Check before soldering the remaining pins |
| --- | --- | --- |
| Front | S30 and S31 two-position, S32 six-pin bypass, S33 three-position | Match the staggered pin on S33. Test the contacts against the table below. |
| Front | DS1–DS3 | Decimal points all lower right. Both anode pins must be soldered. |
| Front | P1–P10 | Hold tabs flat using the lid as a jig. The longer slots may not snap tight. Tack one pin per part and try the lid without caps. |
| Back | Four vertical JST XH headers | Match 2, 4, 5 and 6 ways to the outlines. Keep solder out of the housings. |
| Back | Two 20-way female strips for A1 | Use straight unpowered header strips as a jig. Pin 1 is beside USB. |

There are **153 through-hole joints on the panel**, including the pot tabs. A bare Seed adds 40 header joints. Trim protruding leads where necessary and inspect both sides. The insert and power assembly are separate work.

![Socket-side orientation and plugs](../c10/underside.svg)

## 3 · Load the lid face down

1. Check the artwork's 100 mm ruler. Cut out the white openings and the **76 × 17 mm strip**. Apply the strip as a single thin insulated film directly over E1–E8 with 1/16 on the left. A film spanning the opening at lid height leaves too much air. Keep the main skin clear of every moving edge.
2. Insert the lever from the front. Bond the 6 × 2 mm **diametrically magnetised** disc flush in the keeper, then bond the keeper to the shaft only. The magnet faces U16. Keep the rotating joint free. Fit a 0.9 mm return loop over the two posts. It must return to the upper stop. Check the magnet gap throughout travel before closing.
3. Support the lid face down on two padded blocks clear of the controls. Drop all 29 caps into the holes from inside, wide flange towards you. Use three matching slide caps on S30, S31 and S33 and the taller `dry` cap on S32. Match each pocket to the position of its switch.
4. Lower the PCB with the components facing the caps and the sockets facing you. Seat the shafts and switch fins together. If the board rocks, lift it out and find the obstruction. Start the 18 M3 × 6 screws loosely and snug them in opposite pairs working outwards. Stop if the board bows.
5. Fit the Seed with USB facing the rear edge. Turn the lid over. Fit four large knobs at LOW, MID, HIGH and DEPTH, then the six small knobs. Align each index with its actual mid-travel position. Confirm all keys spring back and that turning a knob never rubs the skin.

## 4 · Build and wire the base

The tray coordinates start at the left rear, looking down with the RCA sockets away from you. P is the panel, W the new power board and A the stereo insert. Use 26 M3 × 6 screws in total for the three boards and eight M3 × 10 for the case. Confirm screw engagement on scrap before use. The new tray and keycaps go with the C12 lid.

**Dry fit first.** Place W at (12, 2.7) mm and A at (222, 33) mm, four screws each. Verify W's USB-C centre at x 35.5 and switch at x 63.5. Check the actual plug fits through the wall, latches fully and can be removed without loading the PCB. Try both switch positions with the lid fitted. Verify the blocked-VBUS service cable reaches the processor through the centre opening. Check the four actual AV-5 jacks in the insulating saddles. Orient left input, right input, left output, right output in increasing x and label externally. Wire the two inputs to J_IN1 and J_IN2, outputs to J_OUT1 and J_OUT2, each tip to 1 and isolated shield to 2.

**Power module.** The estimate assumes skilled owner assembly of W and A. W.U1 is a 2 mm RPW0010A package with two long power lands and four L-shaped corners. Use a reviewed stencil, controlled reflow and joint inspection or obtain an assembly quote. Inspect J1's tongue, tabs, slots and both CC paths. Check F1 and Q1 orientation and part numbers. Use the pin 1 mark at U1. Pin 9 sets current through R15. Check the D1 stripe faces pad 1, the STAR5 side. Confirm U2 is the active-high TPS2553DBVR with no -1 suffix. Check C7 and C8 positive to pad 1 and maximum heights 12 and 16 mm. W.A1 is a Pololu U3V9F24, component face up, body projecting left from the three short soldered posts. Confirm markings VIN, GND and VOUT match pads 1, 2 and 3 before soldering. Check underside clearance and insulate as needed. Never substitute a pin-compatible module by appearance.

**Harness.** Use precrimped leads and verify contact, wire and housing ratings. Start with 200 mm for each lid lead and 250 mm for the two longer base pairs. Route around posts, allow enough slack to unplug and trim in place. Anchor and insulate the 2.54 mm insert solder tails. Keep each power pair together and separate from the shielded audio bundle. Both ends of J4 are XH4. Unplug the four XH leads at the lid to remove the controller. Leave the two PH plugs and all 24 V wiring in the tray.

| Plug | Order from pin 1 | Other end |
| --- | --- | --- |
| P.J2 XH2 | Manual loop, 3.3 V | A.J_BYP1 pins 1–2 |
| P.J4 XH4 | Seed 5 V, return, display 5 V, return | W.J4 straight through. Anchor an insulated 470 µF / 10 V capacitor near P.J4, positive to 3 and negative to 4. |
| P.J5 XH5 | ADC L, ADC R, DAC L, DAC R, ground | A.J_AUD1 pins 1–5 |
| P.J6 XH6 | D13 heartbeat, D26 ready, D28 permission, **D14 range**, 3.3 V, ground | A.J_BP2 pins 1–6. Use D14 for SEND. |
| W.J3 PH2 | 5 V, ground | A.J_PWR1 pins 1–2 |
| W.J24 PH3 | 24 V, **empty**, ground | A.J24 pin 1 from W pin 1 and pin 2 from W pin 3 |

Do not follow the older base power schedule. Check both ends of every wire by pin number. A flipped view from the mating side can mirror the order. Never apply 24 V to the lid or PH2. SW1 controls the logic only. Remove both external leads and verify all rails are discharged before handling.

## 5 · Check before closing

With cables unplugged and the Seed removed, use continuity mode. A1 numbers refer to the socket. Check J2 separately with the base disconnected.

| Action | Expected |
| --- | --- |
| DRY | J2 pins open. A1 pin 1 connects to ground. |
| FX | J2 pins connect together. A1 pin 1 opens. **Never ground J2 pin 2.** |
| SEND then MAIN | A1 pin 32 closes to ground then opens. |
| USER then DEF | S30 closes K29 to ground then opens. |
| SPIN, ECHO, VINYL | S33 grounds K30, neither, then K31. |
| J4 and harness | No sustained short from either 5 V feed to ground. Verify every tail against [all 21 positions](harness.csv). |

Reinstall the processor after checks. Mate the four plugs by the housings. Lower the lid without tightening it and check cable bends and clearance over K1, the capacitors, rear sockets and the converter and both power harnesses. No wire should cross a screw post. Use eight M3 × 10 perimeter screws only after the lid sits flat. To reopen, lift slightly and unplug the four housings. Leave the entire control assembly in the lid.

Use the [inspection and test plan](TEST.md) before proceeding to powered evaluation.
