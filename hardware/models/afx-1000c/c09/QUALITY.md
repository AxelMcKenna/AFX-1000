# AFX-1000C C09 · Playability and fit

[Panel](mechanical/assembly.svg) · [Lighting viewer](viewer.html) · [Gallery](GALLERY.md) · [Engineering notes and costs](README.md)

![Updated C09 control layout](mechanical/assembly.svg)

**Prototype review only.** The intended use is a stereo insert for home DJing. The current work addresses unintended changes while mixing, legibility and mechanical interference. Physical control feel and sound remain unverified. Keep fabrication of the complete unit, flashing and powered operation on hold.

## What changes under your hands

| Control | Expected behaviour |
| --- | --- |
| Scene FX | Press a scene key to engage it immediately. Press the selected key again to cancel. While off, DEPTH must move about 1.5% of its full travel to engage. Once on, it retains the normal fine adjustment. An unlit depth bar means off. A dim first dot means on at minimum. |
| TIME | Eight settings. A change requires crossing the boundary by 1% of the knob's full range. This reduces chatter when the knob is parked on a boundary. |
| X-Pad | The eight labels give the default roll lengths in beats. A held finger crosses an extra eighth of one zone before changing division. Lifting resets that margin so a new touch can select a neighbouring zone immediately. |
| INPUT and OUTPUT | The middle 2% of electrical travel gives exactly 0 dB digital gain. The endpoints remain −24 and +12 dB. Check actual centre alignment during knob fitting. Hardware loopback calibration is separate. The meters use 2 dB steps with 0 dBFS at the right. |
| Isolator | The active mode lights its key. All four lights go out when disabled. |
| REC and HOLD | Holding REC alone for 0.7 s clears the sequence. Holding HOLD alone for 0.7 s toggles sampler mute. The HOLD light flashes while muted. |
| Swing release | The three-position slide selects Back Spin, Echo or Vinyl Brake. Lever position sets the amount continuously. The band returns the lever to the upper stop. |

The [C09 mapping](firmware/Controls.h) runs in the control loop. The shared effects engine, audio insert and converter path are unchanged. The [viewer](viewer.html) previews lighting and movement. Drag DEPTH vertically, then pull the orange lever and let go. Tap BANK to cycle the viewer's example lights. On the hardware, hold BANK and press a pad to select its bank.

## What the software test proves

The [host test](firmware/controls_test.cpp) plays two seconds at 48 kHz with different tones in each channel. The reference uses the previous mapping with stationary centred knobs. Two other runs add alternating ±0.8% of full scale to INPUT, OUTPUT, TIME and DEPTH after ADC filtering, once per millisecond. The synthetic pattern stresses the switching thresholds. It does not estimate the actual noise of a potentiometer.

| Mapping with simulated noise | Scene at end | Samples differing from the stationary reference |
| --- | --- | ---: |
| Previous | On | 191,904 of 192,000 |
| Revised C09 | Off | 0 of 192,000 |

The new output matched every reference float bit for bit. Counts include both channels. A difference count alone says nothing about audibility. The test also checks slow intentional movement, immediate key operation, centre gain, all seven zone boundaries, default beat assignments, release recovery and light states. Run the full-engine CMake target `full_c09_controls` with assertions enabled. These measurements stop at the DSP output in the host build.

## Check the feel before committing to the case

[Fit template at actual size](mechanical/fit.svg) · [Cap decals](mechanical/caps.svg) · [OpenSCAD](mechanical/chassis.scad) · [Print quantities](mechanical/print.csv)

![88 by 55 mm fit template with two key openings and lever mounting points](mechanical/fit.svg)

The optional 88 × 55 mm test piece uses the same key sockets, pivot, stops and bridge mounts as the lid. It consumes about 17 g of solid PLA. Use two keycaps, the lever, keeper and bridge from the build set for the test. Dry-fit the parts before bonding. The adhesive face and decals fit on the unused area of one A3 sheet alongside the full panel.

1. Check the printed template measures 88 × 55 mm at 100% scale. Cut out the white areas. Use the intended overlay thickness and the same print orientation, supports and slicing settings as the right lid.
2. Seat two [B3F-1000 switches](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3f.pdf) against the socket shoulders. Keep the cap pegs centred on the plungers. Press each at the centre and edge, then press both together. Check continuity and return with the unit disconnected. Reject binding, missed closures, double operation or a neighbouring cap moving.
3. Seat the magnet flush in the keeper and centre a compatible AS5600 module in the bridge recess. Keep the 21 × 21 mm board, wiring and mounting adhesive clear of the rotating keeper. Verify no rubbing with light downward pressure throughout the sweep. Check the actual chip height and magnetic alignment before fixing the module.
4. Fit the return loop under the lips of both posts. Start with 0.9 mm round elastic and enough preload to return without slack. The calculated centreline length varies from 56.23 to 73.31 mm. Select the relaxed length by testing the material. Stop if it slips, drags or makes the lever stiff. Try 100 slow and fast pulls, including partial releases. Check for wear, loosening and repeatable return.

### Model checks and limits

| Check | Result and assumptions |
| --- | --- |
| Key travel | The old nominal gap was 0.45 mm. The revised 3.10 mm peg gives 1.60 mm. Allowing 0.20 mm switch variation, 0.45 mm stroke, 0.30 mm overlay and 0.20 mm seating and print error leaves 0.45 mm. Confirm with the actual switch body. |
| Sensor clearance | A 0.90 mm recessed seat gives a nominal 1.52 mm gap between the magnet and package using a 1.6 mm board and 1.28 mm package. Modelled axial play gives 1.02 to 1.92 mm before tolerances. Magnetic field strength still needs measurement. |
| Stop contact | The tapered arm contacts the stop before the round tip. Tangent geometry gives ±19.18°, about 437 counts over the sweep on a 12-bit encoder. Calibrate the actual endpoints. |
| Band path | With a 0.9 mm loop the previous geometry predicted 1.48 mm interference at the upper stop. The revised posts leave 2.15 mm minimum nominal gap at 1,001 sampled angles. This is a planar clearance check with straight tensioned spans. |

## Remaining risks

The highest audio risk is interference from the display and boost converter through the hand-wired assembly. Before electrical release, review branch protection, connector fit, cable routing, relay behaviour and the bootloader. After that review, compare an external loopback reference, dry bypass and processed unity in both line ranges. Measure channel balance, frequency response, noise and spurs with the LEDs dark and fully loaded, THD+N, clipping, latency and switching transients. Listen at matched levels. Check actual knob jitter against the margins above, X-Pad response through the overlay and encoder return while the display is active. Record the results before making audio-equivalence claims.
