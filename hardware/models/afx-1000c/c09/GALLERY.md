# AFX-1000C · C09

[Project](../../../../README.md) · [Playability and fit checks](QUALITY.md) · [Engineering notes](README.md) · [Panel lighting viewer](viewer.html) · [Print list](mechanical/print.csv) · [One-unit costs](orders.csv)

[![Assembled C09 with three isolator knobs, two arcs of scene keys, the X-Pad and orange release lever](renders/complete.jpg)](renders/complete.jpg)

The C09 fits the controls into the project's original **334 × 157 mm** outline. The orange lever on the right still has continuous travel. Select Back Spin, Echo or Vinyl Brake on the slide above it, then pull the lever to vary the effect.

These are CAD renders. Select any image to see the full resolution. The printed parts use the [OpenSCAD design](mechanical/chassis.scad). Finishes, markings, component bodies and lighting are illustrative. **Prototype review only. Hold fabrication and power-up.**

## Controls and lighting

[![Dim room view of the two level meters, tempo at 128 and illuminated effect selectors](renders/lights.jpg)](renders/lights.jpg)

| Isolator and X-Pad | Scene and Release FX |
| --- | --- |
| [![Four pads, pitch and level controls above the lower edge of the panel](renders/sampler.jpg)](renders/sampler.jpg) | [![Ten scene selectors around the depth dial and the release lever on the right](renders/scene.jpg)](renders/scene.jpg) |

C09 uses 72 discrete amber indicators and three red digits. The four banks contain drums generated on startup. There is no card reader or removable WAV import.

[Download the interactive viewer](viewer.html) and open the saved HTML file locally. Try the round keys, drag the depth knob and the spring-return lever, adjust the meters or select any of the 96 light channels to find its two connector pins. This is a lighting and motion preview. It has no audio engine.

[![Straight-on panel artwork showing all controls and indicator positions](mechanical/assembly.svg)](mechanical/assembly.svg)

[Keycap decals](mechanical/caps.svg) · [Fit template](mechanical/fit.svg) · [Full-size overlay](mechanical/legends.svg) · [Channel map](panel.csv) · [Wire lengths](cuts.csv)

## Exploded assembly

[![Top to bottom, the caps and lever, printed lid, panel electronics, two circuit boards with modules, and base](renders/exploded.jpg)](renders/exploded.jpg)

The printed keycaps, ten knobs and lever sit above the lid. The next layer shows the switches, pots, display, indicators and the lever's magnetic sensor assembly. Two 100 mm square boards flank the processor and power modules in the tray. The hand wiring, cable restraints and some small hardware are omitted so the mounting positions remain visible.

## Inside the case

[![Open tray with the matrix controller on the left, processor and breakouts in the middle, and stereo insert on the right](renders/installed.jpg)](renders/installed.jpg)

The centre modules show proposed mounting areas. Check the actual modules, low-voltage protection, wire bends and clearances before ordering parts. The [harness schedule](loom.csv) identifies the connections.

[![Rear openings and illustrative ports for analogue audio, service, power switch and low-voltage supply](renders/ports.jpg)](renders/ports.jpg)

The rear view looks from behind the player. The RCA pairs are on the left in this view. The low-voltage supply, power switch and service port use provisional cutouts.

## Routed boards

[![Component sides of the two-layer controller at left and the four-layer audio insert at right](renders/front.jpg)](renders/front.jpg)

[![Solder sides of the controller and stereo insert shown in the same board order](renders/back.jpg)](renders/back.jpg)

Both views use the outer faces exported from KiCad. The controller scans the panel and reads the keys. The [C08 stereo insert](../c08/audio/insert.kicad_pro) retains the two analogue ranges and the dry bypass relay.

| Matrix driver | Exposed footprint |
| --- | --- |
| [![LP5866 driver on the C09 control PCB](renders/driver.jpg)](renders/driver.jpg) | [![Same area showing the pad pattern and routed traces](renders/lands.jpg)](renders/lands.jpg) |

[![Detail of the audio insert with the line stages, radial capacitors and relay area](renders/audio.jpg)](renders/audio.jpg)

Use the [controller PCB](controller/matrix.kicad_pcb) and [insert PCB](../c08/audio/insert.kicad_pcb) for dimensional inspection. Top and bottom images omit inner copper. The component illustrations do not establish land pattern accuracy or solderability.
