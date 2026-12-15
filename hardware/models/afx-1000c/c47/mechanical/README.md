# C47B · Unpowered assembly trial

**Hold PCB orders, fabrication, flashing and power.** Start with samples, loose parts and dummy boards. Disconnect both USB leads and verify discharge before handling hardware. The RUN switch leaves circuitry live. This guide covers the [C47B insert, C45B S2 power and C21 panel](../README.md) with the C20 tray and C36 slider. It supersedes older case wiring instructions.

[Rear audio guide](leads.svg) · [Four trial cords](leads.csv) · [Print list](print.csv) · [Left sheet](left.svg) · [Right sheet](right.svg) · [Fastener locations](mounts.csv) · [Cable reach](reach.csv) · [Model results](fit.json)

![Orientation map of the four disposable plates and pin 1 recesses](trial.svg)

## 1 · Try the small parts

Existing C46-M1 and C45B trial prints have the same geometry. Reuse them if they pass the dimensional checks. Use the C47B drawings and assembly map. The insert plate omits the small resistor bodies.

Use the **trial** column first. Print in mm at 100% and centre each STL on the bed individually. Some meshes carry their assembled offset. Use the intended material and process. Inspect the sliced layers for missing walls, first-layer spread and unsupported spans.

| Trial pieces | What to try before committing to the shell |
| --- | --- |
| fit, 2 keycaps, lever, keeper | Use two 5 mm high keys 13 mm apart and the intended skin. Both caps must return freely. Try the pivot and both stops. Test a 2.55 mm pilot with the actual screw on the coupon. |
| digitsFit | Try three displays at 15 mm pitch, with the skin. The webs must stay straight. |
| powerFit, runGauge, runFrame, runPaddle, runKeeper | Use the [RUN trial](../../c36/mechanical/README.md) with a loose JS202011AQN and a short screw. Test both detents. Keep the frame removable. |
| rcaFit, jackKey | Try one AV-5, a real RCA plug and the proposed cable. Follow the [jack trial](../../c20/README.md#start-with-a-single-jack). Check barrel engagement, retention and the bend under the key. |
| serviceFit | Check the actual VBUS-blocked service lead through the 14 × 8 opening. Check the full 22.62 mm lateral offset to the module separately. |

The first 14 pieces cover the small trials above. Next print **trialW, trialA, trialPL and trialPR**. Check the large flat plates for shrinkage before spending time on the shell. All four are disposable. No electronics or purchased PCBs are needed to check the plate outlines.

**18 trial pieces, 50 more after fit.** Reuse the two caps, lever, keeper and three RUN parts if undamaged. The five jack keys include a dedicated trial key. The complete plan has 26 distinct meshes, 57 installed pieces and eleven trial-only pieces. At 1.24 g/cm³ it models 712.2 g solid PLA or 854.7 g including a 20% allowance. Check support, purge and failed-print consumption in the slicer against the one paid 1 kg spool.

### Orient the four plates

1. Print flat at 100% with the raised blocks facing up. Keep the sockets away from you as in the drawing. Check both axes and the nominal 1.6 mm plate thickness. Open any blocked cord holes carefully on the plastic only. Discard warped plates. Never modify a PCB to fit a print.
2. The two small plates sit on the tray. The rectangular block on W stands in for the boost converter. On A, the tall narrow block near the right edge represents K1. Seven columns represent capacitors. Keep their vents and the two relay bodies clear.
3. Attach PL and PR to the **empty lid** with no caps, knobs, touch film or lever fitted. The underside has the pin 1 recesses and faces the tray. The split at X 168 is offset from the shell joint at X 186. Leave the plates separate. The real panel is one piece. Check the full span against the paper template to catch cumulative error.
4. Use soft cord up to 1 mm in the 1.4 mm wire holes. The wider mouth marks pin 1. SW1 has 1.2 mm holes for the loose switch. The long parallel rows mark the Seed socket. Use a dummy module and actual unplugged housing shapes for a realistic bend test. The plates omit most small parts and the control cutouts. They cannot confirm solder fit, switch feel, module access or final clearance.

### C45B power board

Identify the **C45B** trialW by the straight 8 mm spacing from J24 pin 1 to H4. The earlier plate has an offset row and a 12 mm front-to-back spacing. Looking down from above, measure from the rear left corner of W. X increases to the right and Y toward you. The board is 94 × 58 mm. Its rear left corner sits at (12, 2.7) in the tray.

| Part | Pin 1 on W in mm | Physical check |
| --- | --- | --- |
| C7 | 86.25, 18 | Positive at the rear. Allow a 5.5 mm can centred at (86.25, 19), height ≤12 mm. Keep A1 left of X 81.5. |
| C8 | 78, 36 | Positive at left. Allow a 10.5 mm can centred at (80.5, 36), height ≤16 mm. |
| J24 | 90, 46 | Pin 1 faces you. Leave cavity 2 empty. Ground at (90, 42). Confirm 4 mm between the two outer pins. |
| H4 | 90, 54 | Check straight driver access within Ø8 mm with J24 mated and the lid off. |

The trial plate places C7 0.25 mm left and C8 0.25 mm right and forward to use up the assumed assembly tolerance. Bound the plug and rising wires beside C8 within X 86.75–93.25 and Y 39.25–48.75. These limits include 0.25 mm motion on each side of the 6 × 9 mm envelope. Route the free leads toward the insert above the PCB edge. The nearest corner of that envelope is 6 mm right and 3 mm forward of the displaced C8 centre. Subtracting the 5.25 mm radius leaves 1.458 mm. Confirm real dimensions, wire bends and removal by the housing. The STL holes are oversized for cord.

## 2 · Check the shell and screws

Print both sheets on A4 at actual size. Check both rulers on each page. Align the targets against light, then tape across the back. The drawing looks down through the panel with the sockets away from you. For the underside of the inverted lid view the sheet from behind. The grey rectangle is the floor splice. The outline in blue is the controller. Use the paper to catch gross offsets only.

The largest half is 186 × 157 mm before brim. Print trays floor down. Turn the smooth left lid outer face onto the bed. For the right lid and fit sample, plan supports for the roof between bosses and check the lever posts. Inspect the lever overhang and cap flanges in the slicer. Remove supports and check flatness and openings. Dry-align halves at X 186 on a flat surface. Check the board positions before bonding. Bond each pair separately, with the 16 × 60 splice inside the tray centred at (186, 54). Keep the lid removable.

| Seats | Screws | Nominal penetration | Blind depth | Space left |
| --- | --- | ---: | ---: | ---: |
| Four W and four A | 8 × M3 × 6 | 4.4 mm | 4.8 mm | **0.4 mm** |
| Panel P to lid | 18 × M3 × 6 | 4.4 mm | 5.8 mm | 1.4 mm |
| Lid to tray | 8 × M3 × 10 | 7.6 mm | 13.6 mm | 6.0 mm |

- Sort by length under the head. Use flat-bearing insulating screws on the boards, heads ≤Ø5.5 × 2.5 mm. Check the eight case heads within Ø6 × 2.5 mm. Test the thread on a coupon before trying the shell. An insulating screw may require a prepared thread. Reject a weak or slipping joint. Confirm actual price and availability within the screw allowance. The table assumes 1.6 mm boards and a 2.4 mm lid. Never put a long screw through a PCB.
- Measure **usable depth + actual clamped thickness − actual screw length**. Stop if the remaining space is less than or equal to measurement uncertainty. Check every lower seat. Never tighten against the bottom of a blind hole.
- A 3 mm shank in a 3.2 mm finished hole has 0.10 mm radial play at nominal size. A 0.1% scale error over 300 mm shifts the far hole by 0.30 mm with one end fixed. Try all screws loosely before tightening any. Reject offset, pulled threads, bow, rocking or cracks. Correct the print process before proceeding.
- The model reads hole centres and pad rectangles from KiCad. It tests the exported pilots, surrounding material, blind ends, head envelopes against the case, and all eight lid clearances. The nearest pad rectangle starts 5.056 mm from a screw axis at A.F1. On the head side, the closest routed copper edge is +5 V at A.H1, 3.20 mm from centre. A 5.5 mm head leaves 0.45 mm before eccentricity and tolerance. The distance includes traces and vias, excludes copper pours and gives no insulation credit for solder mask. Check component bodies, solder fillets and tool access separately.

## 3 · Rehearse the six cables

Use [the 21-wire schedule](../../c33/wires.csv). Mock up all six with cord, housings and dummy strain relief at the specified **finished** lengths. Keep the two USB cables disconnected. Use the [wiring card](wiring.html) for pin order and the [C47B map](../assembly.html) for actual faces. Meter the [loose harnesses](harness.html) before fitting the display capacitor or soldering the tails.

| Start → end | Leads | Length each | Smallest remaining length in the model |
| --- | --- | ---: | ---: |
| P.J2 → A.J_BYP1 | 2 × 26 AWG | 200 mm | 83.0 mm |
| P.J4 → W.J4 | 4 × 22 AWG | 170 mm | **39.9 mm** |
| P.J5 → A.J_AUD1 | 5 × 24 AWG | 150 mm | 55.3 mm |
| P.J6 → A.J_BP2 | 6 × 24 AWG | 200 mm | 54.4 mm |
| W.J3 → A.J_PWR1 | 2 × 24 AWG | 250 mm | 83.0 mm |
| W.J24 → A.J24 | 2 × 24 AWG | 250 mm | 74.7 mm |

The model subtracts the straight 3D pad-to-pad span from each wire length with P lifted parallel by 40 mm and both base boards fixed. This is a trial position only. Bends, anchors, connector exits, solder, twists and obstacles consume the remainder. Verify access with actual cables before fixing any anchor. Stop if any lead takes strain. Changing lengths requires another voltage-drop check.

**P.J4 has one XH plug at the lid.** The other end solders directly to W.J4. Keep 1/2 together for the Seed and 3/4 together for the display. Follow the [display capacitor procedure](display.md) for the 470 µF capacitor, positive to 3 and negative to 4. Reserve X 117–145, Y 36–55, Z 8–23 mm for the restrained assembly with the vent left. Leave 2 mm extra around it during closing. Keep power clear of the shielded audio cable. W.J24 uses cavities 1 and 3 to A.J24 pins 1 and 2. Leave its middle cavity empty.

## 4 · Route the four rear audio pairs

![C47B rear audio routes and output lead side view](leads.svg)

These four shielded leads are separate from the 21 wires above. Keep each sleeve with its own centre conductor all the way to the insert. The [trial lengths](leads.csv) include at least 40 mm extra for handling. They are for soft cord only. Leave real cable uncut until you have checked the route, both breakouts, insulation, restraint and service access. For the jacket test, use a flexible dummy of the intended diameter. Run only the thin cord ends through the plates.

1. Leave the insert plate out. Working from the DJ position, install in order from left to right. At X 235, 259, 294 and 318 mm the jacks are input L, input R, output L and output R. Identify the tabs by continuity to a loose plug. With each lead isolated from the boards, check the tip to pin 1, sleeve to pin 2 and no cross-connection. Label both ends. Verify all eight terminations against the [assembly map](../assembly.html). An installed board can connect returns internally.
2. Follow the C20 sample for the cradle, split pair, key and plug. Use the upward bend on this sheet in the full tray. All heights start at the outside bottom, excluding feet. The jacket begins at Y 16.6 and Z 8 mm. Keep the insulated breakout within 5.2 mm across and between Z 3.9 and 9.25 mm under the key. Raise the jacket on a 7 mm centreline radius starting at Y 16.65. Use flexible cable of at most 2.5 mm outside diameter that permits a 6.5 mm bend or tighter. Never bend a solder joint.
3. Start the jack 10.1 mm toward you from its seated position. Lower, slide toward the rear wall and insert its key. Keep the right output lead over the rear screw support. A delayed bend can catch it. The left output lead leans left around P.J2. Fit all four without pulling the tabs. Leave the ends free.
4. Move the free ends aside to lower trialA. Confirm a straight tool path above each fastener. Then route at Z 23.8 mm along the high runs. Turn down toward the middle of each pad pair, with the jacket ending 6 mm above A. Keep the other six cables, vents, screw heads and actual terminal insulation clear. Check the closing motion with all cables in place. Photograph the routing before closing. Reject pinched cable, spring pressure on a jack, interference or witness marks. Confirm a practical assembly and removal order with mock terminations before soldering anything.

The [geometry check](../../c47_rca.py) follows the jackets between splits. It checks each jack's 30 mm descent and 10.1 mm slide against the printed tray and earlier jackets. The installed paths clear the trialA columns, a Ø8 mm driver at each A screw, jack bodies, keys, the assumed dry plug and the 2.5 mm panel tail limit. The drawing shows the installed shape. Starting the right output jacket at Z 5.65 mm and delaying its bend by 1 mm caused a collision in the model. At Z 8 mm the same 1 mm delay clears a 1.5 mm offset around the rear right support during the slide. This reserve applies only to that support. The 6.2 mm channel still has only 0.5 mm per side with a centred 5.2 mm breakout.

The model excludes cable stiffness, terminations, strain relief, other moving wires, small components and the free-end movements needed to lower the board. The old sideways bend check in the rear coupon report covers the sample only. The full-tray check uses the upward paths above. Measure real clearance, especially around J2, K1 and the right rear support. Leave all hardware unpowered.

## 5 · Rehearse closing and service

Use the printed substitutes first. Reserve the checks on the populated lid for a separately approved prototype.

1. Fit the four jacks before A. From the left rear corner, X 235, 259, 294 and 318 are input L, input R, output L, output R. Check tip to pin 1 and isolated sleeve to pin 2. Slide each jack into place, then drop in its key. Check relief and actual cable bend before placing A at (222, 33).
2. Keep the RUN slider out, PH plugs free and W.J4 tails away from the screws. Start W 1.2 mm toward the DJ. Lower to 0.8 mm above the seats, slide back, then lower to (12, 2.7). A straight drop at the final position catches the switch. Fit the slider from outside after seating. Mate the two PH plugs.
3. Check ≥1.5 mm between W.A1 and C7 and ≥1.4 mm between the mated J24 wires or housing and C8 throughout insertion and withdrawal, including measurement uncertainty. Check R7 and the H4 screw head separately. Limit the dressed assembly to 18 mm above W. At 2.5 mm maximum panel tails only 0.9 mm nominal space remains above it. Check lower-board tails ≤2.5 mm, including all four USB stakes.
4. Use [the lid sequence, sections 2 and 3 only](../../c12/ASSEMBLY.md) with the full 163-placement panel. Check the 29 keys, all four slide caps, ten knobs, displays, insulated touch film, magnet gap and lever return. Confirm the Seed faces the rear. Check the service lead bend around the rear posts, restraint and withdrawal without loading the module.
5. Support the lid independently, mate the four XH housings and check the capacitor pocket, anchors and wires as the lid descends. The lid must seat under gentle hand pressure with no screws. Reopen and inspect both sides for witness marks. For removal release the service lead restraint first, raise only as far as free cable allows and unplug P.J4, J2, J5 and J6 by the housings. Leave both PH plugs in the tray. Remove the slider before moving W.

Record actual screw margins, lid lift, cable bends, plug gaps, photographs and any binding against the unit serial. The mesh checks cannot certify real tolerances, plug access, cable motion, material strength or powered performance.

## Rebuild

From the model directory with the repository root on PYTHONPATH, use Python 3.12, NumPy, trimesh 5.2.5, manifold3d 4, OpenSCAD 2021.01, KiCad 9 pcbnew, Inkscape, pdfunite and sha256sum. Set PCB_PYTHON if the KiCad interpreter differs from /usr/bin/python3. Use a fresh output name.

```sh
python3 verify_c47_fit.py --archive /tmp/AFX-1000C-C47B-C45B-FIT.zip
```
