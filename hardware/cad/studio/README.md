# AFX-1000 · CAD gallery and LED preview

[Download the interactive gallery](viewer.html) and open the HTML file locally. It includes its own images and runs offline. The **LEDs** tab lets you try button backlights, set the meters and tempo, select a bank, and change the Scene FX ring. Select an individual output under **Test individual outputs** to identify its driver and connector pin. **Example** restores the illustrated state. The gallery also includes a low-light view, a five-layer exploded view and the earlier fit models.

[![Assembled concept with example lighting](../../../docs/assets/hardware/afx1000-lights.jpg)](../../../docs/assets/hardware/afx1000-lights.jpg)

## How the LEDs are wired

The example shows 128 BPM, input and output levels of 16 and 12 steps, and bank 1. The four [TLC5947 drivers](../engineering-06/bench.html) supply 96 current sinks. [The source map](../../electronics/led_driver/generated/channel-map.csv) uses local reference names. The gallery uses the corresponding S06 references D_U3001–D_U3004 and D_J3002–D_J3005. The builder checks each channel against both S06 pad nets and the four panel wiring tables, including their common anode connections.

| Outputs | Function | Treatment in the preview |
| --- | --- | --- |
| [0–24](../two_board_controls_04/button_follow_on/wiring.csv) | 25 green button indicators | Translucent caps. TAP, NUDGE ± and BANK have no light source. |
| [25–64](../two_board_controls_04/led_follow_on/wiring.csv) | Two green 20-step meters | Each bar has an independent output. |
| [65–68](../two_board_controls_04/led_follow_on/wiring.csv) | Four green bank indicators | One above each drum pad. |
| [69–92](../two_board_controls_04/display-wiring.csv) | Three yellow digits | Seven segments and a decimal point per digit. |
| [93–95](../two_board_controls_04/ring_follow_on/wiring.csv) | Eight shared RGB emitters | One red, one green and one blue output for the entire ring. |

The colors represent the selected emitter families. The render approximates light passing through translucent parts. The viewer overlays indicators on an unlit orthographic render. Its channel test can show arbitrary combinations independent of firmware. The printed X-Pad scale has no lighting channel. Check diffusion, contrast, LED current sharing, heat and brightness on hardware.

## LED driver assembly on the S06 baseline

[![Front view of the four TLC5947 footprints with 21 drill positions, exposed copper and paste apertures](driver-pads.svg)](driver-pads.svg)

Each driver has a 5.2 × 11 mm ground land under pad 33. The central 3.04 × 3.74 mm mask opening contains four 1.3 × 1.6 mm stencil windows. Together they cover 73.2% of that opening. The [21 thermal via drills](../engineering-06/signal/lands.json) cross the copper. The closest approach to a front mask opening is 0.96 mm at D_U3001, beside a lead. The [plotted paste openings](../engineering-06/signal/openings.json) also clear those 21 drills by at least 0.96 mm. These numbers apply only to the selected drivers.

Review the [via treatment, stencil and inspection plan](../engineering-06/qualification.md#four-led-driver-exposed-pads) with the assembler. Check solder transfer, voiding under pad 33 and temperature rise on a prototype. An all-on pattern in the viewer is a visual reference and establishes no safe hardware current or duty cycle.

## S7R and P06-T4

The **PCBs** tab shows the [trial pair](../engineering-07/preflight/README.md) from both sides. The next three frames center on the new clock return, right DAC return and P_C254 supply via. Select **Mark via** to toggle the circle around the new drill. The close-ups show drilled boards before filling and capping. Use **Baseline** to compare [S07 and the earlier P06 contact trial](../engineering-07/README.md). Click a view to zoom.

[![S7R and P06-T4 front copper and pads](../../../docs/assets/hardware/afx1000-s7r-t4-front.jpg)](../../../docs/assets/hardware/afx1000-s7r-t4-front.jpg)

The renderer extracts the outlines, drills, mask, silkscreen and outer copper from the checked KiCad files. The trial pair has 1,739 signal and 3,459 power drills. The baselines have 1,737 and 3,458. The gallery checks the source hashes embedded in each board image. Chassis images also carry the identity of the T4 shell and cooling kit.

## Codec trial close-ups

The **Codec** tab places all 49 selectable pads over the bare copper using the camera projection from Blender. Select a pad to see its schematic function and net. The S07 check compares all 49 assignments against the [original pin mapping](../ess9292_trial/review.json).

The three close-ups use A_U201 and a 44 mm square of S07, including the outer copper, mask, silkscreen and drilled geometry. The molded body, laser marking, pin 1 dot, solder, open bores and nearby passive bodies are illustrative. The [mechanical proxy](../ess9292_trial/README.md) and via treatment remain unqualified.

[![Codec trial with illustrative component bodies](../../../docs/assets/hardware/afx1000-codec-mounted.jpg)](../../../docs/assets/hardware/afx1000-codec-mounted.jpg)

[The independent screen](codec-review.json) found intervening saved ground fill at all 26 overlapping digital and analog net/layer pairs in the selected net set. This uses the same projection as the [S06 comparison](../pcb_review_06/README.md). The screen includes 10 digital paths. It does not establish crosstalk or return impedance.

| From the codec to the resistor | Planar length, mm | Length outside projected reference fill, mm | Signal via to nearest ground via, mm |
| --- | ---: | ---: | ---: |
| Bit clock to A_R214 | 6.374 | 2.024 | 0.850 |
| Word select to A_R215 | 5.645 | 3.832 | 1.874 |
| ADC data to A_R216 | 7.899 | 1.090 | 1.820 |

Lengths sum trace centerlines and exclude travel through vias. For these three routes the screen compares F.Cu with In1 ground and B.Cu with In6 ground. It counts antipad gaps and ignores more distant planes. Review the missing adjacent reference coverage, especially word select, and the long DAC data route before hardware release.

## Mechanical scope

[![Exploded view of the six main groups](../../../docs/assets/hardware/afx1000-exploded.jpg)](../../../docs/assets/hardware/afx1000-exploded.jpg)

| Group, top to bottom | Geometry |
| --- | --- |
| Removable controls | Keycaps, knobs, selector tabs and lever handle |
| Faceplate | Lid, light guides, display window, mounting hardware and proposed artwork |
| Controls | Guide, carriers, switch mechanisms and selector supports |
| Main PCBs | S7R at 6.75 mm and P06-T4 at 7.90 mm above the housing datum, before view separation |
| Chassis | Cooling shell, rear panel, cooling frames, lever and sensor assembly |
| Cooling kit | Aluminium plate and fins, ceramic posts, adhesive, interface material and feet |

The renders use the [installed mechanical roles](../assembly_workflow/verification/main-fasteners-r2/registry.json), the [housing control coordinates](../two_board_print_01/captured.scad) and the [S7R and T4 trials](../engineering-07/preflight/README.md). The exploded view moves the groups vertically for visibility. It does not establish a removal sequence. The closed views omit concealed carriers. The illuminated panel, control legends, fastener details, rear connectors, fans and screen wires include illustrative geometry. The open views omit screen wires, probe leads and the air guide. Front-side electronic bodies use the candidates’ courtyard bounds, pad positions and package categories. Heights and details are approximate. The open assembly views show the provisional ESS package and omit rear component bodies and loose wiring.

The [r6 housing](../two_board_print_01/README.md) and [r5 lever](../two_board_print_03/README.md) stills preserve the earlier unpowered prototype designs. They are distinct from the current integrated concept. The rendering process uses temporary visual meshes, including a non-manifold warning on the combined button mechanism export in OpenSCAD 2021.01. Use the original sources for engineering. The archived housing clearance checks predate S06/P06. These illustrations give no new fit, fabrication, thermal or power-up approval.

## Reproduce

Use a full checkout. The reference environment used OpenSCAD 2021.01, DejaVu Sans Bold, Inkscape, KiCad 10.0.8 Python bindings, NumPy and Shapely 2.1 or later. Rendering used a separate Python 3.11 environment with the Blender 4.3.0 Python package, NumPy 1.26 and Open Image Denoise. The scripts share the Cycles setup, geometry and materials in [the bare-board renderer](../pcb_review_06/render.py).

Run from the repository root with a KiCad-capable Python. Set BLENDER_PYTHON to the Python executable in the Blender environment. Avoid adding the KiCad library directories to that environment.

~~~sh
studio=hardware/cad/studio
work=$(mktemp -d)
assets=docs/assets/hardware
python "$studio/export.py" "$work/mesh"
python "$studio/boards.py" "$work"
render_board() {
  "$BLENDER_PYTHON" hardware/cad/pcb_review_06/render.py -- "$work" "$1" "$2" 32 "$assets/afx1000-$3.jpg"
}
render_board pair 2400 s07-p06-front
render_board pairback 2400 s07-p06-back
render_board s07detail 1550 s07-detail
render_board pairbackdetail07 1550 p06-contact-detail
render_view() {
  "$BLENDER_PYTHON" "$studio/studio.py" -- "$work" "$1" "$2" "$3" "$assets/afx1000-$4.jpg"
}
render_view panel 1860 8 panel
render_view front 1900 12 cad-front
render_view rear 1460 12 cad-rear
render_view open 1460 12 cad-open
render_view lever 1460 12 cad-lever
python "$studio/codec_check.py"
python "$studio/codec_mesh.py" "$work"
render_codec() {
  "$BLENDER_PYTHON" "$studio/codec_render.py" -- "$work" "$1" "$2" "$3" "$assets/afx1000-codec-$1.jpg"
}
render_codec mounted 1900 12
render_codec lands 1550 9
render_codec back 1550 9
cp "$work/codec-pins.json" "$studio/"
~~~

For the trial renders, restore both projects separately and build the [T4 cooling meshes](../engineering-07/cooling/t4/README.md) using the same installed origins. Run shoulders.py in the CAD environment. The restored projects go in a separate directory to keep the original board mesh files intact.

~~~sh
e=hardware/cad/engineering-07
trial="$work/trial"
mkdir "$trial"
ln -s "$work/mesh" "$trial/mesh"
python "$e/preflight/returns.py" --restore "$trial/S7R"
python "$e/cooling/t4/project.py" --restore "$trial/T4"
python "$e/cooling/t4/shoulders.py" "$work/mesh" "$trial/kit"
python "$studio/boards.py" --trials "$trial"
python "$studio/via_tiles.py" "$trial"
for side in front back; do
  view=pair
  if [ "$side" = back ]; then view=pairback; fi
  "$BLENDER_PYTHON" hardware/cad/pcb_review_06/render.py -- "$trial" "$view" 2600 28 "$assets/afx1000-s7r-t4-$side.jpg"
done
for site in s7r-clock s7r-dac t4-feed; do
  side=front
  if [ "$site" = t4-feed ]; then side=back; fi
  "$BLENDER_PYTHON" "$studio/via_render.py" -- "$trial/$site" "$side" 1420 18 "$assets/afx1000-$site.jpg"
done
render_trial() {
  "$BLENDER_PYTHON" "$studio/studio.py" -- "$trial" "$1" "$2" "$3" "$assets/afx1000-$1.jpg" --trials
}
render_trial complete 2048 10
render_trial exploded 1512 12
render_trial installed 1920 10
render_trial ports 1830 9
render_trial lights 1930 10
python "$studio/viewer.py" "$work" "$assets" "$studio/viewer.html"
python "$studio/driver_pads.py"
python "$studio/test_studio.py"
~~~
