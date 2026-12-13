# AFX-1000C · C09 engineering review

[Playability and fit checks](QUALITY.md) · **[Render gallery](GALLERY.md)** · [Panel viewer](viewer.html) · [Controller](controller/matrix.kicad_pro) · [Audio](../c08/audio/insert.kicad_pro) · [Harness](loom.csv) · [Order lots](orders.csv) · [Cost checks](cost-check.json)

C09 uses the classic rounded layout and a progressively controlled swing lever. The controller, adhesive legends and housing share one set of coordinates. It reuses the C08 insert, full-memory Seed3 and 48 kHz effects engine. The control surface keeps the 29 keys, ten pots, release selector, eight-zone touch strip, two 20-step meters and three-digit tempo display. One controller replaces four C08 tiles.

**Hold fabrication, flashing and power-up.** These are prototype design files. There has been no physical assembly, listening test or powered measurement.

## One complete DIY build in New Zealand

| Cost in NZD including GST | C09 |
| --- | ---: |
| Processor, sensors and carrier materials | 120.70 |
| Stereo insert parts | 73.18 |
| Matrix components | 12.83 |
| Panel, printed shell, jacks and hardware | 69.32 |
| Power, protection and filtering | 53.64 |
| Both bare board lots, five copies of each | 46.98 |
| Wiring, interconnect and assembly consumables | 51.77 |
| Delivery allowance across suppliers | 117.45 |
| Minimums, fees and spare parts reserve | 85.42 |
| **Estimated delivered total** | **631.29** |

This leaves **NZ$18.71** below NZ$650, a saving of NZ$154.25 against C08. Printer access is free. The estimate buys a complete NZ$23.99 spool. If filament is also supplied, the total falls to **NZ$607.30**. Owner labour, tools and prototype respins are excluded. All paid quantities are charged to one build.

Supplier lists cover NZ$202.15. Project prices cover NZ$12.29 and NZ$416.85 remains allowances. USD entries use NZ$1.856944 per US dollar with 15% GST including freight. NZD prices include GST. With all other costs held fixed, combined freight must stay below NZ$136.16. A 10% rise in allowances gives NZ$672.98. A 10% currency move against the NZ dollar gives NZ$672.14. Confirm delivered checkout totals before relying on the target.

## Trade-offs for home use

Removing the microSD card and breakout saves NZ$15.47 and frees the rear opening. The C09 build skips card access and generates all 16 bank slots and four internal drums before starting audio. Banks, pitch, rolls and overdub remain available. Changing samples now requires a firmware change. Card-based presets and user WAV import are unavailable. The mode switch still selects the compiled settings.

The printed caps operate short-travel tactile switches. The discrete amber lights replace the original coloured lighting. Three amber indicators show depth when Scene FX is on. The touch strip uses eight foil electrodes beneath a 76 mm recess. Check strip sensitivity, adjacent pad response, brightness and cap wobble with the actual overlay.

## Assembly and interfaces

- [Housing](mechanical/chassis.scad) and [print quantities](mechanical/print.csv) use millimetres. The top-left origin is the rear left viewed from above. The 186 × 157 and 148 × 157 mm halves join at x = 186. The panel top sits at 41 mm and the tallest dial at about 56 mm before feet. A complete solid print is about 540 g of PLA before waste. The optional 17 g fit coupon brings the total to about 557 g. Allow extra bed area for brims and support. Use the [fit coupon and test procedure](QUALITY.md) before committing to the case.
- Bond the tray halves with the splice centred near (186, 54) on the floor. Bond the lid halves separately. Keep the lid removable. Check the 2.55 mm pilot holes and screw engagement on a coupon. Nominal screws are M3 × 10 for the lid and sensor bridge, M3 × 8 for the controller and carrier, M3 × 6 for the insert. Board underside heights are 8.4 mm for the controller and 6.4 mm for the insert. Trim solder leads to maintain clearance. Check capacitors and K1 beneath the sensor bridge.
- Fit the panel controls from below. Fit four large dials on LOW, MID, HIGH and DEPTH, six small knobs elsewhere. Confirm the pot shaft, B3F stem height, adhesive, LED flange, digit pinout and slide switch travel before printing the full lid. Place eight isolated foil strips about 8 × 13 mm, centred at x = 77.5 + 9i and y = 135 for i = 0 through 7. Insulate them under continuous film.
- Fit the lever through the bearing at (292, 78). Secure the keeper below it with its 6 × 2 mm diametric magnet facing down. Keep adhesive clear of the bearing. Centre the AS5600 beneath it. Check the air gap and return band from the moving post to (304, 53). Stops give about 38.37° of motion, nominally 437 counts. Verify monotonic travel, reliable return and endpoint calibration before permitting audio. The swing mechanism has no button substitution.
- Use the [C09 harness](loom.csv), [channel locations](panel.csv) and [cut list](cuts.csv) together. There are 264 panel connections totalling 25.893 m including slack, packable into 26 one-metre conductors. Keep remaining wire for logic and separate shielded pairs and heavier wire for audio and power. Use low-profile soldered tails where a header would foul the panel. The controller at (12, 33) and insert at (222, 33) are separate designs. The centre carrier and breakout mounts require final part checks.
- D9 now reads the shift chain. D14 drives the range relay, D27 is VSYNC and D7 controls the shared active-low select and parallel load. The LP5866 MISO remains disconnected. J3 carries switched anodes. Do not strap them to 5 V. The final shift register must read 0x5A. Use the C09 firmware and loom together.
- The [TI driver](https://www.ti.com/lit/ds/symlink/lp5866.pdf) uses six rows of sixteen sinks. One row is uploaded per foreground poll and VSYNC commits the completed frame. The 15 mA peak setting allows 240 mA on an all-on row, about 2.35 mA average per light including blanking. Verify current, heat, legibility, timing and interference, especially around the approximately 19.6 kHz scan repetition. Inspect the 0.4 mm pitch exposed-pad package, stencil, return paths and clock edges.
- Follow the [C08 power and level analysis](../c08/README.md) with the C09 wiring. The isolated external supply, USB-C sink, inrush limiting, branch fault protection, filtering and separate returns require review and bench tests. Check all connector bodies and the boost and protection module dimensions. J_BYP1 pin 2 carries 3.3 V. Keep the second DPDT pole isolated from it. Keep service VBUS isolated.
- Use a series insert. The [C08 level estimates](../c08/levels.json) give 20.38 dB headroom at −10 dBV and 14.62 dB at +4 dBu. Confirm gain, THD+N, crosstalk, clipping, interference with all lights active, latency, range changes, loss of power and dry bypass on hardware. The [trim](firmware/Trim.h) starts at unity. After electrical review, use the C07 four-pair measurement procedure and run `python3 -m c09.firmware.calibrate measurements.csv` from the model directory.

## Reproduce the checks

From `hardware/models/afx-1000c`, set `PYTHONPATH` to the repository root. Run `python3 verify_c09.py` with KiCad 9 and a C++20 compiler. Native ERC, DRC, connectivity and schematic parity passed on both boards. The script checks the 149 fitted references, matrix encoding, simultaneous keys, sentinel errors, bus transactions, projected control spacing, cut lengths and order totals. Layout masters are the routed KiCad files. The controller generator builds the schematic and parts files.

The 18 full-engine host tests passed, including a cardless start using 36,739,584 of 62,914,560 arena bytes. The four simulated loopback trims are numerical checks. Target timing, stack, boot and acoustic performance remain unverified.

Build [full_engine](../../../firmware/full_engine/Makefile) with `make PROFILE=c09 LIBDAISY_DIR=/path/to/libDaisy` using the built libDaisy revision `f715e4875b2d28445d0c11a0a17f064a248f69d0`. The recorded ARM GCC 14.2.1 build linked at 410,720 of 491,520 SRAM bytes and 63,193,476 of 67,108,864 SDRAM bytes. Review linker warnings for the SRAM executable segment and newlib stubs. The original simple file-size check does not cover this split layout.

The complete 832,900-byte BIN targets QSPI at 0x90040000. The first 480 KiB is the SRAM boot region. On startup the firmware validates and copies 120,832 bytes of reverb data from file offset 0x80000 to D2. The slot CRC is at 0x9fffc. Packed kernels start at 0xa0000. Verify the installed bootloader's copy behaviour before any flashing. Do not program the intermediate HEX or ELF. With ARM binutils on PATH, run `python3 c09/firmware/check_image.py path/to/afx_1000c_c09.elf` alongside its BIN to reproduce the [section and checksum check](firmware/build-check.json).

## Regenerate the gallery

Run these commands in the model directory. The mesh files and KiCad textures live in a separate work folder. Use OpenSCAD ASCII STL, KiCad 9 Python bindings and CLI, ImageMagick, Inkscape and Blender 5.3 with Cycles and Open Image Denoise. The viewer embeds the SVG and channel data so it runs locally.

```sh
python3 c09_mechanical.py
python3 c09_face.py
python3 c09_costs.py
mkdir -p /tmp/c09-cad
for part in baseL baseR lidL lidR splice keycap knob dial lever keeper bridge fit
do
    openscad -D "part=\"$part\"" -o "/tmp/c09-cad/$part.stl" c09/mechanical/chassis.scad
done
python3 c09/mechanical/measure.py /tmp/c09-cad
# Optional A3 artwork requires PyMuPDF and Inkscape
python3 c09/mechanical/sheet.py /tmp/c09-cad/AFX-1000C-C09-A3.pdf
/usr/bin/python3 c09/render_inputs.py /tmp/c09-cad
blender -b -P c09/studio.py -- /tmp/c09-cad complete lights ports scene sampler installed exploded front back driver lands audio
```

The render script also runs with the Blender Python package. Set `STUDIO_SCALE`, `STUDIO_SAMPLES` and `STUDIO_OUT` for resolution, sample count and destination.
