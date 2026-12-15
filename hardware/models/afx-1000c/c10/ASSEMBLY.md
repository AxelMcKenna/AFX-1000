# C10 · Assemble the lid as one module

[Parts and checks](README.md) · [Full-size artwork](mechanical/legends.svg) · [Print counts](mechanical/print.csv) · [Cable map](loom.csv)

**Prototype fit guide.** Start with the small fit piece. Hold the board order and powered tests until the part drawings, factory preview, supply protection and clearances have been reviewed. Keep the power supply and USB unplugged for every step here.

![Top layout of C10](mechanical/assembly.svg)

## 1 · Check the feel before printing the case

Print one `fit`, two `keycap` parts, the lever and the keeper from [chassis.scad](mechanical/chassis.scad). These can be used again. Check the 2.55 mm pilots with an M3 screw. Try the caps 13 mm apart under a scrap of the actual skin. They must move independently without scraping. Check the bearing with the return loop in place. Adjust the printer fit on the coupon first.

Use the [print list](mechanical/print.csv) for the remaining parts. The largest half is 186 × 157 mm. Leave room for the brim and support the lever posts. Bond the two empty lid halves on a flat surface, then bond the two tray halves separately. Centre the floor splice at (186, 54) mm. Keep adhesive out of the pilots and the lid removable. Never use the circuit board to straighten a bowed lid.

## 2 · Finish the panel at the bench

Use a panel with the [163 top placements](controller/assembly-bom.csv) already fitted. The eight E pads are part of the PCB. Leave them covered by solder mask. Leave the Seed out until the sockets are soldered and inspected.

| Face | Parts to fit | Check before soldering the remaining pins |
| --- | --- | --- |
| Front | S30 and S31 two-position, S32 six-pin bypass, S33 three-position | Match the staggered pin on S33. Test the contacts against the table below. |
| Front | DS1–DS3 | Decimal points all lower right. Both anode pins must be soldered. |
| Front | P1–P10 | Seat the metal tabs flat. Tack one pin per part and try the lid without caps. |
| Back | Four vertical JST XH headers | Match 2, 4, 5 and 6 ways to the outlines. Keep solder out of the housings. |
| Back | Two 20-way female strips for A1 | Use straight unpowered header strips as a jig. Pin 1 is beside USB. |

There are **153 through-hole joints on the panel**, including the pot tabs. A bare Seed adds 40 header joints. Trim protruding leads where necessary and inspect both sides. The insert and power assembly are separate work.

![Socket-side orientation and plugs](underside.svg)

## 3 · Load the lid face down

1. Check the artwork's 100 mm ruler. Cut out the white openings and the **76 × 17 mm strip**. Apply the strip as a single thin insulated film directly over E1–E8 with 1/16 on the left. A film spanning the opening at lid height leaves too much air. Keep the main skin clear of every moving edge.
2. Insert the lever from the front. Bond the 6 × 2 mm **diametrically magnetised** disc flush in the keeper, then bond the keeper to the shaft only. The magnet faces U16. Keep the rotating joint free. Fit a 0.9 mm return loop over the two posts. It must return to the upper stop. Check the magnet gap throughout travel before closing.
3. Support the lid face down on two padded blocks clear of the controls. Drop all 29 caps into the holes from inside, wide flange towards you. Use three matching slide caps on S30, S31 and S33 and the taller `dry` cap on S32. Match each pocket to the position of its switch.
4. Lower the PCB with the components facing the caps and the sockets facing you. Seat the shafts and switch fins together. If the board rocks, lift it out and find the obstruction. Start the 18 M3 × 6 screws loosely and snug them in opposite pairs working outwards. Stop if the board bows.
5. Fit the Seed with USB facing the rear edge. Turn the lid over. Fit four large knobs at LOW, MID, HIGH and DEPTH, then the six small knobs. Align each index with its actual mid-travel position. Confirm all keys spring back and that turning a knob never rubs the skin.

## 4 · Prepare the base once

The easiest route for a new builder is a preassembled and tested base. The estimate assumes you can assemble it yourself. A paid assembly service for the base needs a separate quote.

Fit the [C08 insert](../c08/README.md) at (222, 33) with four M3 × 6 screws. Follow **only the Power and RCA rows** of the [base schedule](base.csv) and the C08 design limits. Check the protected 5 V star, external sealed supply, fuses, low-voltage switch, reverse protection, controlled inrush, current-limited boost and filtered 24 V return. Keep the boost wiring clear of the audio loom. Use the VBUS-blocked service cable. Keep the 24 V pair in the base.

Buy four keyed JST XH housings with precrimped leads, one of each pin count. Start with 200 mm tails, dry fit and trim for a small service loop. The XH ends plug into the lid. Solder the free ends to the marked insert holes or protected supply nodes. The insert's 2.54 mm holes are not XH sockets. Anchor the leads in the tray. Follow pin numbers, even if the wire colours differ.

| Lid plug | Pin order from the square pad | Base termination |
| --- | --- | --- |
| J2 · DRY | Manual request, 3.3 V | J_BYP1 pins 1–2 |
| J4 · DC | Seed 5 V, return, display 5 V, return | Separate pairs to the protected 5 V star. Fit 470 µF / 10 V across pins 3 and 4 close to the plug, positive to 3. |
| J5 · AUDIO | ADC L, ADC R, DAC L, DAC R, ground | J_AUD1 pins 1–5. Keep short and shielded. |
| J6 · RELAY | Heartbeat, ready, permission, range, 3.3 V, ground | J_BP2 pins 1–6 |

## 5 · Check before closing

With cables unplugged and the Seed removed, use continuity mode. A1 numbers refer to the socket. Check J2 separately with the base disconnected.

| Action | Expected |
| --- | --- |
| DRY | J2 pins open. A1 pin 1 connects to ground. |
| FX | J2 pins connect together. A1 pin 1 opens. **Never ground J2 pin 2.** |
| SEND then MAIN | A1 pin 32 closes to ground then opens. |
| USER then DEF | S30 closes K29 to ground then opens. |
| SPIN, ECHO, VINYL | S33 grounds K30, neither, then K31. |
| J4 and harness | No sustained short from either 5 V feed to ground. Verify every tail against [all 17 positions](loom.csv). |

Reinstall the processor after checks. Mate the four plugs by the housings. Lower the lid without tightening it and check cable bends and clearance over K1, the capacitors, rear sockets and power modules. No wire should cross a screw post. Use eight M3 × 10 perimeter screws only after the lid sits flat. To reopen, lift slightly and unplug the four housings. Leave the entire control assembly in the lid.
