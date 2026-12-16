# C53 Home 129k · Four-wire lid trial

**Unpowered mock-up only. Leave the actual wires uncut.** Use the [A4 guide (PDF)](trial.pdf) with the [129k review kit](../precision/README.md). This tests whether the controller lid can lift far enough to unplug J4 by its housing. The other cables can limit the lift sooner.

The purchase schedule assumes four equal 170 mm leads. The earlier `fit/bundle.svg` already needed different lengths for its 30 mm trial. Neither drawing establishes that the scheduled leads fit. C26 sits on the back of the controller, so the new trial removes the extra bend once reserved for a cable splice. It tests a direct run with four different lengths and a **40 mm maximum lift**. Use one drawing throughout a trial.

![Marking lines and two plan views of the four cords](trial.svg)

## Try it with the printed blanks

1. Print the PDF on A4 at actual size. Measure the horizontal 100 mm and vertical 20 mm bars. If either is off, use a ruler for the marks and the sheet for orientation only.
2. Use the `fit/` parts from the matched 129k boot review ZIP. Check `print.csv` and `mounts.csv`. Fit `trialW` in the tray and `trialPL` and `trialPR` under the supported lid. Fit `plugPJ4` and [position capFit at C26](../../c48/polarity.svg). Include the adjacent gauges. Keep the rear sockets away from you.
3. Use four loose, non-stretch soft cords up to 1 mm in diameter so they slide through the 1.4 mm gauge holes. Mark the distance between faces from the table. Allow tails beyond both marks. Match the flared pin 1 holes. Looking down through the lid, pin 1 is on the left at W and on the right at P. Both returns connect to common ground.
4. Place one mark at the wire exit of the P plug and the other at the top of W. Secure the tails outside the span. Leave 2 mm straight below the plug and 5 mm above W. Turn both ends toward you, 20° inward from straight ahead, with a 6 mm centreline bend radius. Follow the two plan views. The drawings show projected paths, so measuring along a curve on the paper gives the wrong length.
5. Support the lid independently. Lift vertically and stop at the first tug, snag, sideways shift or 40 mm, whichever comes first. Record the first height at which you can grip the plug housing. Close slowly. Check for moved marks, crossed cords, scuffs, a trapped cord or interference with the lever. If the plug stays inaccessible, record a failed trial. Never lift by a wire.

| Matching pins | Circuit at P | Marks on soft cord |
| --- | --- | ---: |
| 1 → 1 | Seed VIN5 | 166 mm |
| 2 → 2 | GND | 155 mm |
| 3 → 3 | +5 V for LEDs and C26 | 144 mm |
| 4 → 4 | GND | 133 mm |

Before adopting this route, repeat with actual 22 AWG samples, the connector, tray anchor, remaining harnesses and full assembly. Confirm insulation diameter, allowed bend radius, housing access, strain relief, and repeatability during opening and closing. Soft cord cannot establish any of these. The trial does not change the BOM. The [one-unit estimate](../purchasing/README.md) still includes an unquoted NZ$5.36 for the combined XHP lead sets. Confirm usable stock length and price before committing to a harness.

## What the model establishes

[Positions](poses.csv) · [Electrical comparison](results.json) · [Startup risk](../startup/README.md)

- The solver keeps each span constant and moves one bend as the lid rises. At 81 heights from 0 to 40 mm in 0.5 mm steps it checks each pair with independent −1, 0 and +1 mm length errors. The 4,374 pair checks leave at least **0.423 mm between wires** after allowing for curved segments and 1.9 mm insulation. The earlier 30 mm model gave 0.239 mm with ±0.5 mm errors. Neither figure is a guaranteed physical clearance or a gap to the case.
- The screen includes the tray, board blanks, C26, mounting heads, adjacent plug exits, rear audio routes and a 3 mm component allowance past the W row. It checks prescribed shapes at discrete positions. A real wire can spring sideways or pull on a terminal. The first pair overlaps in this route with equal 170 mm leads or a 10 mm stagger with opposing 1 mm errors.
- For resistance only, the model adds 10 mm inside the P plug and 4.1 mm at W. Pin 1 consequently needs about 10 mm more than the scheduled length. Across 192 loaded cases at 4.845 V input for each of 17 trial length sets, the largest additional Seed drop was **0.4123 mV**. Minimum Seed voltage was 4.4783 V. This is a DC comparison. It cannot establish audio quality.
- In 1,224 static startup comparisons the sign of the available current margin never changed. The marginal 1.7 V Seed / 1.9 V other-load case still had just 0.054–0.164 mA left at 1.9 V with 40% current availability. The adverse all-1.7 V case still stalls in the model. Startup timing, temperature and noise need physical tests.

From the model directory with the repository root on PYTHONPATH, run `python3 verify_c53_cord.py /path/to/AFX-1000C-C53-129K-BOOT-REVIEW.zip`. The check uses the existing mechanical and DC dependencies plus SciPy and PyMuPDF. It checks the archive mesh inventory, assembly drawing, stored results, SVG, A4 page size, scale bars and all four PDF marking lines. Add `--save` to regenerate the files with Inkscape.
