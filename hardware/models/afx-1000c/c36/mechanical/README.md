# C36 rear RUN slider

**Unpowered fit trial only.** The original 1.5 mm switch fin sits about 2 mm inside the rear opening. This removable slider gives it a larger grip. The rocker on the DJ surface, power board, tray cutout and wiring stay unchanged. SW1 controls RUN only. **Unplug both USB leads and verify discharge before service.**

![Rear slider assembly, gauge orientation and the two switch positions](guide.svg)

## Five small prints

Print one of each at 100% in the supplied orientations without supports. Try a 0.4 mm nozzle, 0.15–0.20 mm layers and solid fill. Check the slicer preserves the two fork tips, three keys, six switch holes and the two feet. Remove first-layer spread. Never force the fin into a tight fork.

| File | Check after printing |
| --- | --- |
| [powerFit](powerFit.stl) | 68 mm wide. Reuse the C12 sample if available. Rear edge has two openings. |
| [runGauge](runGauge.stl) | 63 × 10 mm board substitute, 1.6 mm web. Flip after printing so both feet sit on the floor. |
| [runFrame](runFrame.stl) | 22 × 14 mm face. Two keys above the channel, one below. |
| [runPaddle](runPaddle.stl) | 2.0 mm clear gap between the two tips. Check the printed gap against the actual fin. |
| [runKeeper](runKeeper.stl) | Align two upper notches and one lower notch with the frame. |

Use one loose [C&K JS202011AQN](https://datasheet.lcsc.com/datasheet/pdf/facc684708fd3febef29363c3f43748d.pdf) and one M3 × 6 screw. No PCB, power source or soldering is required. The full trial is about 8.41 g of solid PLA. Only 3.05 g is additional to a print set that already includes powerFit. The three slider parts together weigh about 1.47 g. The existing spool, fastener and adhesive allowances cover the modelled quantities. Confirm material compatibility and actual costs.

## Try the switch first

1. Place the coupon open side up, wall away from you. Set the gauge on the single screw boss with the six small holes to the right. Start the screw loosely. Centre the gauge by setting its rear edge 0.3 mm from the inside wall, parallel to it. Snug the screw without bending the web.
2. Seat the loose switch from above with its fin facing the wall. Verify that it sits flat. The six holes allow some play. Hold the body in position, never bend the leads for retention. Lift out the gauge if needed to reach the contacts. Establish the two detents and contact pairs by continuity before adding the slider.
3. Set the frame face down. Pass the single thumb through its narrow slot. The fork faces you. Seat the keeper over the fork with the three notches aligned. Hold the two fixed parts together by their edges. Slide the paddle freely left and right, then gently push and pull it. It must remain captured.
4. Set both controls to the same side. From outside the wall, align the fork around the fin and push the frame straight in by its edges. Hold the flange flush, centre the 17.4 × 10.4 mm register in the 18 × 11 mm opening and verify both detents. Do not push the switch back with the fork. Check that the paddle has no tendency to spring back or lift the switch.
5. With the loose switch, pin 2 must connect to pin 1 at one end and pin 3 at the other. Identify the ends by measurement before labelling. On W these pins are RUN, PROTECTED and ground respectively. Pin 1 is at the larger case X coordinate. Check [placement](../assembly.html) before assembly. **OFF leaves parts of W live.**
6. After the dry trial, remove the module and secure only the stationary keeper to the frame at the outer lands by the keys. Use tiny dots of compatible non-wicking adhesive. Keep the channel, fork and switch clean. Let it cure outside the case. Repeat the test. For the fit trial use removable tape across the outer flange edges, clear of the opening and paddle. Leave the module removable. Permanent retention and wear still need validation.

## Install and remove W

Work with the lid off, the slider out, cables free and PH plugs unmated. Keep the pre-soldered W.J4 leads out of the screw path. **Do not lower W vertically at its final position.** The fin catches the wall above the window.

1. Start W level about 1.2 mm towards the DJ from its final seat. Lower until the underside is roughly 0.8 mm above the four bosses. Keep it level while sliding the fin through the opening. Move the board back 1.2 mm and lower onto all four seats. Final board origin is (12, 2.7) mm from the left rear, viewed from above. Check position and fit before tightening the four M3 × 6 screws.
2. Check full USB plug engagement with the actual disconnected adapter. The case window clears a modelled centred 16 × 9 mm plug body. Shoulder shape, strain relief and socket reach still matter. Refit the slider from outside only after the board is seated.
3. Check W.J24 and C8 before closing. A 6 × 9 mm PH3 envelope centred on pin 2 has only **0.5 mm nominal clearance** to a 10 mm capacitor. At the selected maximum can diameter this drops to 0.25 mm. Follow the [wiring limits](../reservoirs.md) and require ≥0.75 mm actual separation by keeping the plug and wires farther right. Check jacket bulge, plug latch and withdrawal access. Keep the middle cavity empty. Do not lean the capacitor to make space.
4. Measure plugs and dressed leads above W. With a maximum 18 mm height and 2.5 mm panel tails, nominal clearance is **0.9 mm**. Check actual solder, wire bend radius, insulation, case flex and tolerance. Never clamp a wire with the lid. Check W solder projections at most 2.5 mm below the board, leaving 1.5 mm above the floor. Preserve proper joints.
5. **For removal, disconnect everything and pull the entire slider assembly straight out first.** Lift W just clear of its bosses, shift it towards the DJ until the fin clears the wall and lift out. Do not lever against the USB socket or pull on the paddle.

## Qualification limits

The [mesh checks](fit.json) use the printed shapes, C36 pad locations, the original left tray and a simplified switch. They check the board insertion path, 26 underside joint envelopes, a continuous ±1.65 mm slider stroke, corner fit, keeper orientation, fork contact and capture. The 32 cases combine the detent side, 1.45 or 1.55 mm fin width, ±0.25 mm lateral offset, ±0.15 mm paddle depth and ±0.25 mm vertical float. Maximum calculated half travel is 1.525 mm. That leaves just **0.125 mm** within the swept test range. The switch projection, body placement, fin centre height and rail clearances need measurements. The simulation covers rigid geometry only.

On the sample and final case record actual dimensions, detent feel, register position, wear, adhesive condition and ten removal cycles. Repeat continuity over 100 complete strokes. Reject any binding, missed contacts, unintended state change, switch movement, loose parts or damage. Verify final retention after thermal and handling trials. Check wire dress separately. No physical test has been recorded.

[Slider and gauge CAD](switch.scad) · [C12 tray source](../../c12/mechanical/chassis.scad) · [C36 test record](../TEST.md)
