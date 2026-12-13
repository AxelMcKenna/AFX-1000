# AFX-1000C · C10

[Project](../../../../README.md) · [C10 design and cost](README.md) · [Assembly guide](ASSEMBLY.md) · [Plug map](underside.svg) · [Print list](mechanical/print.csv) · [C09 gallery](../c09/GALLERY.md)

[![Assembled C10 with three isolator knobs, a recessed beat strip, ten scene selectors and the orange swing release](renders/complete.jpg)](renders/complete.jpg)

C10 keeps the **334 × 157 mm** outline and the continuous swing release. Under the lid, a single controller board carries the controls, display and processor. **Four keyed plugs** connect it to the base.

Select any image for the full resolution. These are CAD renders of a prototype. Finishes, illumination and component bodies are illustrative. Physical fit and audio performance remain unverified.

## Controls and lighting

[![Dim-room view with amber meters, selected effects and a red 128 BPM display](renders/lights.jpg)](renders/lights.jpg)

| Isolate FX and X-Pad | Scene and Release FX |
| --- | --- |
| [![Three band controls above the four sampler keys and eight beat divisions](renders/sampler.jpg)](renders/sampler.jpg) | [![Scene selectors around the depth dial beside the swing lever and its return loop](renders/scene.jpg)](renders/scene.jpg) |

The eight beat divisions sit on a continuous film over the touch electrodes. On the right, select Back Spin, Echo or Vinyl Brake with the slide, then pull the orange lever to vary the effect. The return post partly hides the **SPIN** label from the angle shown in the close-up. The overhead view shows all three labels.

[Panel layout](mechanical/assembly.svg) · [Full-size overlay](mechanical/legends.svg) · [Keycap markings](mechanical/caps.svg)

## Exploded assembly

[![Five layers showing the controls, printed lid, full-width controller, power and audio assemblies, and lower tray](renders/exploded.jpg)](renders/exploded.jpg)

The printed lid captures the button and slide caps. The **326 × 149 mm** board underneath spans both lid halves. The stereo insert and power modules stay in the tray when you lift off the lid. Wiring and some small hardware are omitted to show how the parts line up.

## The removable controller

[![Component side of the controller with the pots, keys, display, meters and touch strip in place](renders/front.jpg)](renders/front.jpg)

The upper face carries ten pots, 29 push switches, four slides, three digits and 72 indicators. The angle sensor sits directly below the lever pivot.

[![Underside of the lid with the Seed 3 and four white connectors visible](renders/back.jpg)](renders/back.jpg)

With the lid turned over and the rear edge at the top, the two-pin bypass header is at the upper left. The other three surround the processor.

[![Detail of the Seed 3 between the six-pin relay, five-pin audio and four-pin power headers](renders/sockets.jpg)](renders/sockets.jpg)

| Header | Pins | Connection |
| --- | ---: | --- |
| J2 | 2 | Manual bypass |
| J4 | 4 | Processor and display power |
| J5 | 5 | Stereo audio in and out, with ground |
| J6 | 6 | Relay control and supply |

[Connector locations](underside.svg) · [All 17 conductors](loom.csv) · [Assembly sequence](ASSEMBLY.md)

## Inside the base

[![Open tray with the two power assemblies in the centre and the square stereo insert at the right](renders/installed.jpg)](renders/installed.jpg)

The left side is open because the controller now travels with the lid. The two small boards illustrate the space reserved for the protected 5 V supply and 24 V converter. The **100 × 100 mm** stereo insert on the right carries over from C08.

[![Rear panel showing the low-voltage openings, switch and two pairs of RCA jacks](renders/ports.jpg)](renders/ports.jpg)

## Circuit boards

[![Unpopulated component side of the routed C10 panel with eight touch electrodes along the lower edge](renders/copper.jpg)](renders/copper.jpg)

The eight rectangular electrodes are part of the controller PCB. Solder mask covers them beneath the touch film.

[![Close-up of the C08 stereo insert with the analogue stages, capacitors and relays](renders/audio.jpg)](renders/audio.jpg)

[Controller PCB](controller/panel.kicad_pcb) · [Stereo insert PCB](../c08/audio/insert.kicad_pcb) · [Base connections](base.csv)

<details>
<summary>Rebuild the renders</summary>

Run from <code>hardware/models/afx-1000c</code> with OpenSCAD, Inkscape, ImageMagick 7, KiCad 9 with its Python bindings and Blender 5.3.

```sh
/usr/bin/python3 c10/render_inputs.py /tmp/c10-gallery
blender -b -P c10/studio.py -- /tmp/c10-gallery complete lights sampler scene ports exploded front back sockets installed copper audio
```

[Prepare the meshes and KiCad views](render_inputs.py) · [Blender scene](studio.py) · [Printed parts](mechanical/chassis.scad)

Pass individual view names to render a subset. Set `STUDIO_OUT` to write previews elsewhere. `STUDIO_SCALE` and `STUDIO_SAMPLES` override image size and sample count.

</details>
