# AFX-1000

[![Build](https://github.com/AxelMcKenna/afx-1000/actions/workflows/build.yml/badge.svg)](https://github.com/AxelMcKenna/afx-1000/actions/workflows/build.yml)
![macOS 12+](https://img.shields.io/badge/macOS-12%2B-222222?style=flat-square&logo=apple&logoColor=white)
![Standalone / AU / VST3](https://img.shields.io/badge/Standalone-AU_%2F_VST3-222222?style=flat-square)
![C++20](https://img.shields.io/badge/C%2B%2B-20-167d8d?style=flat-square)
![Standalone hardware development](https://img.shields.io/badge/Hardware-Standalone_development-d69a36?style=flat-square)

**Proprietary — all rights reserved.** Original project code, firmware, PCB and housing designs require a separate written license for reuse, builds, manufacture or redistribution. Public access and build instructions do not grant that permission. Third-party licenses and GitHub's applicable platform permissions remain in effect. See [LICENSE](LICENSE) and [dependency notices](THIRD_PARTY_NOTICES.md).

**AFX-1000** is an RMX-1000-inspired effects processor built around a shared C++20 audio engine, available as a native Mac app, AU and VST3. The standalone hardware design uses **Daisy Seed 3 and two main custom PCBs**—signal and power/protection—in a proposed custom housing.

Use it with rekordbox through app capture or an audio interface. The effects and factory drums are original implementations. Matching the reference unit's sound, timing and full feature set is still work in progress.

[![AFX-1000 assembled concept with the effect controls, meters and release lever](docs/assets/hardware/afx1000-complete.jpg)](docs/assets/hardware/afx1000-complete.jpg)

*Assembled CAD concept with proposed finishes and panel artwork.* [Exploded view](#assembled-and-exploded-views) · [Panel lighting](#panel-lighting) · [Codec close-ups](#ess-codec-routing-trial) · [PCB layouts](#current-hardware-two-main-pcbs)

## What's in it

- **Scene FX:** BPF Echo, Echo, Noise, Spiral Up, Reverb Up, HPF Echo, LPF Echo, Crush Echo, Spiral Down and Reverb Down.
- **Isolate FX:** three bands, with Isolator, Cut/Add, Trans/Roll and Gate/Drive modes.
- **X-Pad:** four internal drums and four sample banks, 16 bank variants, WAV import, pitch, rolls, hold and overdub.
- **Release FX:** Back Spin, Echo and Vinyl Brake.

Auto BPM, tap tempo, quantized rolls, assignable X-Pad divisions including triplets, MIDI learn, soft takeover and DAW automation are included.

Loop tempo and pitch have separate playback controls. AUTO can follow detected beat phase, and MIDI clock supports Start, Stop, Continue and Song Position Pointer. See [sync](docs/synchronization.md) and [sample stretching](docs/sample-stretching.md) for the implementation limits.

Overdub runs a four-beat pattern. Each bank holds 16 seconds of audio; slot 1 supports BPM-tagged loops. Sample editing includes trim, reverse, normalization and BPM/loop settings. Pad one-shots trigger immediately.

### Latest sound pass

Rebuilt kick, snare, clap and hat voices, with independent gain, decay and envelope choices. Noise now has a resonant filter sweep, shaped modulation and a damped echo return. Faster pitched playback uses a band-limited reader; a linked stereo peak limiter catches output overshoots.

Pitch travel has separate up/down ranges from 1 to 24 semitones. The extra range is a project extension. These changes are implemented, but have not been matched against recordings of an RMX-1000. [DSP notes](docs/dsp-model.md) cover the details and limits.

## Assembled and exploded views

The exploded view separates the control surface into three groups. From the top down, the knobs and keys sit above the faceplate, then the guide and control carriers. The long signal board nests inside the C-shaped power board. The tray carries the lever mechanism and cooling hardware.

[![Exploded CAD view with the controls, faceplate, guide, two main PCBs and base separated vertically](docs/assets/hardware/afx1000-exploded.jpg)](docs/assets/hardware/afx1000-exploded.jpg)

| Inside the chassis | Rear connections |
| --- | --- |
| [![S07 and the P06 contact trial in the open tray, with simplified components and the lever on the right](docs/assets/hardware/afx1000-installed.jpg)](docs/assets/hardware/afx1000-installed.jpg) | [![Rear panel with illustrative audio, service and power connectors](docs/assets/hardware/afx1000-ports.jpg)](docs/assets/hardware/afx1000-ports.jpg) |

These renders combine the [mechanical assembly](hardware/cad/assembly_workflow/README.md) with the [S07 signal board and P06 contact trial](hardware/cad/engineering-07/README.md). The open views show a provisional ESS package. Component bodies, connectors, markings and finishes are illustrative. Wiring is omitted. The exploded spacing is for visibility.

### Panel lighting

[![Low-light concept with green button indicators and meters, a blue Scene FX ring and the yellow BPM display reading 128](docs/assets/hardware/afx1000-lights.jpg)](docs/assets/hardware/afx1000-lights.jpg)

[Interactive panel and CAD gallery](hardware/cad/studio/viewer.html) · [LED channel map](hardware/electronics/led_driver/generated/channel-map.csv) · [Panel wiring](hardware/cad/two_board_controls_04/panel_electrical/README.md) · [LED driver thermal pads](hardware/cad/studio/driver-pads.svg)

Download the HTML file and open it locally. Toggle individual buttons, adjust the two meters, select a bank, set the tempo or change the ring color. The channel test shows the driver output and header pin for each of the 96 channels.

The example uses green LEDs behind 25 translucent keys, two 20-step meters and four bank indicators. TAP, NUDGE ± and BANK remain unlit. Three yellow digits display the tempo. All eight Scene FX emitters share one RGB setting. The X-Pad markings are printed. Brightness, diffusion and color balance still need prototype testing.

## ESS codec routing trial

**[S07 engineering candidate](hardware/cad/engineering-07/README.md)** · [Reference routing comparison](hardware/cad/engineering-07/references.svg) · [KiCad project](hardware/cad/engineering-07/signal/signal_main.kicad_pro)

S07 moves nine codec capacitors. The ADC1 path to its 100 nF capacitor falls from 86.3 to 3.2 mm. The S07 renders show the 1 µF reference capacitors beside the codec on the front and the 100 nF parts on the back. ESS package confirmation and prototype measurements are still pending.

[![CAD close-up of A_U201 on S07 with its pin 1 marker and 48 perimeter connections](docs/assets/hardware/afx1000-codec-mounted.jpg)](docs/assets/hardware/afx1000-codec-mounted.jpg)

| Front · Exposed pad and nine thermal vias | Back · Reference capacitors and clock resistors |
| --- | --- |
| [![Bare codec footprint, signal traces and nine thermal via holes](docs/assets/hardware/afx1000-codec-lands.jpg)](docs/assets/hardware/afx1000-codec-lands.jpg) | [![Underside of the codec area showing the ground pour, vias and nearby components](docs/assets/hardware/afx1000-codec-back.jpg)](docs/assets/hardware/afx1000-codec-back.jpg) |

The [reopened S07 layout](hardware/cad/engineering-07/signal/reload.json) has zero open connections, design-rule violations or schematic mismatches. The [offline gallery](hardware/cad/studio/viewer.html) lets you select any of the 49 pads in the **Codec** tab to see its pin function and net.

**Hold fabrication.** These CAD renders use the trial board’s copper, holes, solder mask and silkscreen. Component bodies, markings and finishes are illustrative. The trial combines the [ES9292QPRO pinout](https://www.esstech.com/wp-content/uploads/2026/08/ES9292_DS_v0.1.pdf#page=12) with unconfirmed dimensions from the [ES9291Q drawing](https://www.esstech.com/wp-content/uploads/2026/10/ES9291_DS_v0.3.1.pdf#page=173). The archived S06 project retains the original codec reservation.

## Current hardware: two main PCBs

The **S07 signal board** carries the audio circuits, controls, LED drivers and a 40-pin socket for the Daisy Seed 3. The C-shaped **P06 power and protection board** wraps around it. These two main boards replace the earlier eight-board layout. Panel boards and bought-in modules are additional.

[![Front of the bare boards with the long S07 signal PCB inside the C-shaped P06 power PCB](docs/assets/hardware/afx1000-s07-p06-front.jpg)](docs/assets/hardware/afx1000-s07-p06-front.jpg)

*Front of S07 and the P06 contact trial. The S07 KiCad layout still carries the inherited “SIGNAL S06” front silkscreen. These bare-board renders preserve that label. Colors and finishes are illustrative. Select any view for full resolution.*

**Hold fabrication and power-up.** See the [S07 and P06 fabrication review](hardware/cad/engineering-07/qualification/README.md) for the proposed stackups, pad exceptions and thermal gaps. Confirm the ESS land pattern, stencil and exposed-pad via process before releasing S07. The P06 rear contacts need insulation and pressure checks. Both boards still need manufacturing, electrical, thermal and installed fit checks.

### Heatsink and thermal contacts

The [P06-T4 cooling assembly](hardware/cad/engineering-07/cooling/t4/README.md) uses a 294 × 172 mm aluminium heatsink with 49 rows of 18 mm fins. Ten ceramic posts carry heat from the power board to the plate. Wider bases under U102 and U11 lower their modeled contact temperatures by about 9 °C with full gel coverage. [Review the contact drawings and fabrication limits](hardware/cad/engineering-07/cooling/t4/review.pdf).

[![Underside of the aluminium heatsink with 49 interrupted fin rows and openings for mounting hardware](hardware/cad/engineering-07/cooling/t4/fins.jpg)](hardware/cad/engineering-07/cooling/t4/fins.jpg)

| Exploded underside | Board-side contacts |
| --- | --- |
| [![Four feet and the heatsink lifted away from the inverted T4 enclosure](hardware/cad/engineering-07/cooling/t4/exploded.jpg)](hardware/cad/engineering-07/cooling/t4/exploded.jpg) | [![Ceramic posts for U20, U102 and U101 with the offset U102 base in the centre](hardware/cad/engineering-07/cooling/t4/contacts.jpg)](hardware/cad/engineering-07/cooling/t4/contacts.jpg) |
| The four feet leave 8 mm below the fins when installed. | From left to right, U20, U102 and U101. Teal shows the insulating gel. |

*P06-T4 CAD renders. Finishes are illustrative. The exploded view omits the internal electronics and clamp screws. Select any image for full resolution.*

The T4 power board adds a filled, copper-capped via at the analog output capacitor. It retains the two masked U20 caps from [T2](hardware/cad/engineering-07/cooling/README.md) and the two ground openings from [T3](hardware/cad/engineering-07/cooling/windows/README.md). Use the [T4 via schedule](hardware/cad/engineering-07/cooling/t4/via-treatment.csv) with the matching shell and heatsink kit. Fabrication and power-up remain on hold.

### Current PCB layouts

| Candidate shown | Functions | Overall size | Checked routing status |
| --- | --- | --- | --- |
| [S07 signal main](hardware/cad/engineering-07/signal/signal_main.kicad_pro) | Audio, converter interface, Daisy processor, controls and LED drivers | 268 × 63 mm | 8 layers, 0 opens, provisional ES9292QPRO footprint |
| [P06 contact trial](hardware/cad/p06_contact_trial/power/power_protection.kicad_pro) | 12 V supply, inlet, rail protection, monitoring, negative-rail startup and fan health | 320 × 181.1 mm | 10 layers, 0 open connections, zero geometry/parity/ERC errors, two retained isolated-reference ERC warnings |

The [S07 routing review](hardware/cad/engineering-07/README.md#routing-tradeoffs) found intervening ground fill at all 26 selected digital and analog copper overlaps. The bit clock still runs 165 mm through five vias. Verify timing and return paths on a prototype.

The ten-layer power option closes all 193 original opens. Thirteen power-board keepouts protect the main washer areas. P_U22 now senses the output at P_C254 through a dedicated trace. Six original thermal windows still overlap 30 rear component courtyards. Two new center layers distribute the analog 5 V supply and feed the fan input. Verify the stackup, return paths, external links and loaded rail performance before use. [Power checks](hardware/cad/engineering-06/README.md) · [Supply construction](hardware/cad/engineering-06/qualification.md) · [Eight-layer alternative with 3 opens](hardware/cad/power_completion/native-routes-3/README.md)

[![Underside of S07 and the P06 contact trial with exposed pads and routing visible through the solder mask](docs/assets/hardware/afx1000-s07-p06-back.jpg)](docs/assets/hardware/afx1000-s07-p06-back.jpg)

*Back of both boards, flipped left to right. Their closest edges are [1.60 mm apart in the layout](hardware/cad/engineering-06/pair.json). Both boards are shown flat for comparison.*

| S07 · Codec routing, front | P06 · Rear contact trial |
| --- | --- |
| [![S07 bare copper around A_U201 and the relocated reference capacitors](docs/assets/hardware/afx1000-s07-detail.jpg)](docs/assets/hardware/afx1000-s07-detail.jpg) | [![P06 rear pads and traces near P_U101 and P_U22](docs/assets/hardware/afx1000-p06-contact-detail.jpg)](docs/assets/hardware/afx1000-p06-contact-detail.jpg) |

The [P06 contact trial](hardware/cad/p06_contact_trial/README.md) shown here moves P_C101, P_C241 and P_R241. At ±0.15 mm placement error, rectangular insulators now fit all ten modeled thermal windows, up from [eight on the original P06](hardware/cad/pcb_review_06/contacts.svg). Both new contacts sit off center. The P_U22 contact spans two traces with no rear ground fill beneath it. Check insulation, heat transfer and installed clearances before adoption.

#### Earlier S06 and P06 designs

[Signal S06 and power P06 review](hardware/cad/engineering-06/README.md) · [Copper and clock comparison](hardware/cad/engineering-06/review.html) · [Searchable component and pin map](hardware/cad/engineering-06/bench.html)

[Etch review coordinates](hardware/cad/engineering-06/etch-review.csv) · [Clock routing](hardware/cad/engineering-06/signal/clock.svg) · [LT3045 sense, P01](hardware/cad/power_completion/kelvin-01/power.svg) · [Rear thermal contact options](hardware/cad/engineering-06/power/contact-options.svg) · [OpenSCAD fit study](hardware/cad/engineering-06/power/fit-review.scad) · [Portable checks for both review projects](hardware/cad/engineering-06/test_engineering.py)

<details>
<summary>Outer copper plots and earlier design checks</summary>

These S06 and original P06 copper plots use the front viewpoint, including the back layers. Select a plot for its native SVG.

**Signal main** · [Front copper](hardware/cad/engineering-06/signal/plots/signal_main-F_Cu.svg) · [Back copper](hardware/cad/engineering-06/signal/plots/signal_main-B_Cu.svg)

[![Signal board, front copper](hardware/cad/engineering-06/signal/plots/signal_main-F_Cu.png)](hardware/cad/engineering-06/signal/plots/signal_main-F_Cu.svg)

**Power and protection** · [Front copper](hardware/cad/engineering-06/power/plots/power_protection-F_Cu.svg) · [Back copper](hardware/cad/engineering-06/power/plots/power_protection-B_Cu.svg)

[![Power and protection board, back copper](hardware/cad/engineering-06/power/plots/power_protection-B_Cu.png)](hardware/cad/engineering-06/power/plots/power_protection-B_Cu.svg)

The earlier TBP73 AUX survey found 78 of 87 capacitor ground pins connected and 72 of 81 IC supply pins still awaiting regulator connections. Those counts describe TBP73. [TBP73 evidence](hardware/fabrication/staging/two-board-power-aux-local-distribution-native-03/final-review.json) · [AUX inventory](hardware/fabrication/staging/two-board-aux-distribution-survey-07/inventory.json)

The earlier r125 housing has **86 modeled roles and 169 scoped clearance checks**. Those results predate the current PCB layouts. It includes the detailed touch module, revised touch fasteners, full nominal main-board screw/washer/nut stacks, removable lever handle and nine receiving panel-input routes. The D101 receiving envelope clears A_C105 by 0.37 mm in the updated model. Assembly process tolerances remain unqualified. See the [current mechanical evidence](hardware/cad/assembly_workflow/pcb_updates/r125/README.md). The main-mount copper audit found two SDA tracks and an LED via beneath the nominal D_H4 bearing area; the selected r107 repair clears it and adds native keepouts. See the [repair evidence and preview](hardware/cad/assembly_workflow/pcb_updates/r107/README.md). Full physical fit, printed tolerances, mounting retention and service access remain unqualified; see the [assembly workflow](hardware/cad/assembly_workflow/README.md).

</details>

### Housing and fabrication status

The [housing comparison](hardware/cad/engineering-06/power/mechanical-freshness.json) shows that placements have changed since the r125 capture. Update the model and repeat the 169 assembly checks before relying on the earlier clearances.

The [combined assembly checks](hardware/cad/two_board_integrated_07/README.md) now include control carriers, populated sensor, revised lever and cooling. The corrected sensor ribbon and connector receiving envelopes now pass their combined checks. Use the [unified assembly workflow](hardware/cad/assembly_workflow/README.md) for the selected scene, KiCad freshness and incremental clearances. Complete wiring, actual-part receiving and fabrication qualification remain open.

For the earlier sealed unpowered prototype, start with the [print-first kit](hardware/cad/two_board_print_02/TBH01-r6-print-first-kit.zip) and [print order](hardware/cad/two_board_print_02/README.md): test the four core coupons, then print the tray before the lid. The minimum case uses three one-piece parts or twelve split pieces.

The sealed [TBH01 r6 housing package](hardware/cad/two_board_print_01/README.md) is available for an **unpowered fit prototype**, with 67 checked STL designs, actual PCB supports, a removable lid and bolted split parts. [Download the print package](hardware/cad/two_board_print_01/TBH01-r6-print-package.zip). This sealed r6 archive is a historical fit-prototype snapshot; it does not include the latest selected touch mounts or removable lever. The largest split part is **175 × 192.4 × 43.6 mm**, before brim. Printer compatibility and print duration require the actual printer and material.

**Sealed r6 housing CAD renders** show the earlier unpowered fit prototype from the delivered STL files. Controls and fasteners are omitted.

[![Assembled r6 housing with control-panel apertures, viewed from the front](docs/assets/hardware/afx1000-cad-front.jpg)](docs/assets/hardware/afx1000-cad-front.jpg)

| Rear connector panel | Open shell and PCB supports |
| --- | --- |
| [![Rear view of the r6 housing and removable connector panel](docs/assets/hardware/afx1000-cad-rear.jpg)](docs/assets/hardware/afx1000-cad-rear.jpg) | [![Open r6 housing showing the internal mounting posts](docs/assets/hardware/afx1000-cad-open.jpg)](docs/assets/hardware/afx1000-cad-open.jpg) |

[Housing and two-board placement overview](hardware/cad/two_board_print_01/preview-r6.png)

For the lever, use the [TBH03-r5 retention add-on](hardware/cad/two_board_print_03/TBH03-lever-retention-r5.zip) and its [assembly instructions](hardware/cad/two_board_print_03/README.md). Its replacement bracket and removable bearing cap replace the original r6 lever bracket and provide a checked rigid assembly path. Fourteen delivered STLs, fifteen clearance/assembly checks and four retention/stop checks pass independent review. The housing and lever arm remain unchanged.

[![R5 lever CAD assembly with replacement bracket, removable bearing cap and thrust shims](docs/assets/hardware/afx1000-cad-lever.jpg)](docs/assets/hardware/afx1000-cad-lever.jpg)

The newer selector/display/LED/sensor carriers and lever spring/magnet assemblies have modeled verification. Complete harness integration, actual-part receiving and operating cooling remain unfinished. The CAD supports use the TBP61 placement snapshot; TBP62–66 preserve those board outlines, mounts and component positions. The eight-layer signal layout and ten-layer power option use provisional manufacturing stacks.

Remaining work includes full routing and current returns, approved ESS package/land/stencil inputs, loaded power and startup checks, AUX distribution, installed thermal and assembly qualification, exact BOM and reviewed manufacturing outputs. The [latest power-board review](hardware/fabrication/staging/two-board-overvoltage-reference-657/README.md) records the current checks; the [fabrication inventory](hardware/fabrication/README.md) retains detailed engineering history.

The [standalone firmware candidate](hardware/firmware/full_engine/README.md) builds the shared DSP engine with 152 parameters, bounded SDRAM storage and control-fault recovery. Full-unit hardware operation remains to be qualified.

## Run it

Requires macOS 12+, Xcode Command Line Tools and CMake 3.24+. The default native app needs no third-party SDK. Ableton Link is optional and disabled by default.

```sh
git clone git@github.com:AxelMcKenna/afx-1000.git
cd afx-1000
./build-app.sh
open build/RMX.app
```

**Cmd+,** opens audio setup. Pick an input and output, then start audio.

Audio setup remembers devices, channel pairs and buffer size. A previously active route can resume on launch when its devices are available. **Stop Audio** disables that automatic resume.

**Space** bypasses. **Esc** resets the effects. **T** taps tempo. **1-4** trigger the pads. Hold **Shift** while dragging for fine adjustments.

### With rekordbox

On macOS 14.2+, select **rekordbox - direct app capture** as the RMX input and choose your speakers or headphones as the output. Start audio, approve macOS capture access if prompted, then play a track in rekordbox.

The capture route mutes duplicate dry playback while active. Stopping it restores normal rekordbox playback. The AU/VST3 versions are for plugin hosts; rekordbox integration uses audio routing.

For an FLX4 or FLX6 with an audio interface:

```text
FLX master RCA -> Interface inputs -> RMX -> Interface outputs -> Speakers
rekordbox cue  -> FLX headphones
```

Physical FLX routing and cue separation still need testing. BlackHole and mixer send/return setups are covered in the [routing guide](docs/routing.md).

## Repository layout

| Directory | Purpose |
| --- | --- |
| `src/`, `include/` | Shared audio engine, public headers and native/plugin adapters |
| `firmware/`, `hardware/` | Embedded targets, electronics, mechanics and qualification evidence |
| [`tools/`](tools/README.md) | Audio tools grouped by effect, C++ probes, command-line utilities and packaging |
| [`tests/`](tests/README.md) | Separate core, audio, hardware, packaging and tooling suites |
| `research/` | Investigations, experiment sources and recorded measurements |
| `docs/`, `assets/`, `prototypes/` | Guides and review records, product assets and earlier UI prototypes |

Former source paths are listed in the [migration index](docs/path-migrations.json). Build outputs and large local artifacts remain under ignored `build*/` directories.

## Build

### Python tooling

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run from the repository root:

```sh
uv sync --locked
uv run --locked python -m unittest discover -s tests/tooling
uv run --locked python -m unittest discover -s tests/hardware -p 'a*_integration_tests.py'
```

uv uses Python 3.12 from `.python-version` and creates an ignored `.venv/`. The root `pyproject.toml` declares NumPy, Pillow, SciPy, Shapely and trimesh; `uv.lock` pins the resolved environment. Run Python tools with `uv run --locked python ...`. Use `uv add <package>==<version>` to change a pinned dependency, and commit both project metadata and the lockfile.

Configure CMake through `uv run --locked cmake ...` so its Python tests use this environment. An existing CMake build may retain a previously selected interpreter; use a fresh build directory or explicitly set `-DPython3_EXECUTABLE=/absolute/path/to/.venv/bin/python` when reconfiguring.

The six hardware `requirements.txt` files remain frozen dependency snapshots referenced by historical source hashes. New development and CI use the root uv project. OpenSCAD, KiCad and the ARM toolchain remain separate native dependencies; checks that need KiCad's `pcbnew` module still use KiCad's own Python interpreter.

<details>
<summary>AU, VST3 and JUCE standalone</summary>

```sh
cmake -S . -B build-plugins \
  -DCMAKE_BUILD_TYPE=Release \
  -DRMX_BUILD_PLUGINS=ON
cmake --build build-plugins --parallel 4
```

Fetches JUCE 8.0.6. Use `-DRMX_JUCE_PATH=/path/to/JUCE` for a local checkout. Outputs are in `build-plugins/RMXPlugin_artefacts/Release/`.

For a universal Mac build, use a fresh build directory and add `'-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64'`. Distribution signing and notarization need your Apple credentials. The native build script signs ad hoc for local use.

JUCE's license applies to distribution of the plugin builds.

</details>

<details>
<summary>Core, checks and offline rendering</summary>

The core builds on macOS and Linux, independently of the UI.

```sh
uv run --locked cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 4
ctest --test-dir build --output-on-failure
./build/rmx_benchmark
./build/rmx_render input.wav output.wav "assets/presets/Spiral Build.rmx"
```

The renderer's preset argument is optional. Benchmarks measure DSP time, not physical audio latency.

To render 21 drum/pitch/roll and Noise audition clips without opening an audio device:

```sh
cmake --build build --target rmx_sound_preview --parallel 4
./build/rmx_sound_preview build/sound-audition
```

Choose a new output directory each time. These clips use the current engine; they are not recordings of the original hardware.

</details>

## Status

| Area | Current state |
| --- | --- |
| Native Mac audio | Direct rekordbox capture and speaker output have worked in a live session. The latest saved-route/restart behavior still needs a live check. |
| AU / VST3 | Build locally. Earlier universal artifacts include Apple Silicon and Intel slices; the latest sound review builds are arm64. Full DAW validation and Intel runtime checks remain open. |
| Engine and firmware | F06 records 16 passing host groups and clean ARM builds for onboard and external-converter profiles. The source snapshot also records five focused sanitizer groups. Actual MCU timing and hardware operation remain unverified. |
| Synchronization | AUTO, tap, host transport and MIDI clock are implemented. Optional Link builds and controlled local peer tempo/phase checks pass; live rekordbox and audio-loopback alignment remain unverified. See [sync](docs/synchronization.md). |
| Sound matching | Latest drum/Noise changes are ready for listening. No reference-unit comparison or claim of identical effects. |
| Live use | Physical FLX4/FLX6 routing, cue separation, a live two-hour soak and measured round-trip latency remain open. |

The engine uses stereo floating-point audio and preallocated processing buffers. The core audio callback does no allocation, locking, file I/O or UI work. Signal checks cover 44.1, 48, 88.2 and 96 kHz. Results belong to the revisions and configurations documented in [validation](docs/validation.md); they do not establish MCU deadlines or hardware-equivalent specifications. See [specifications](docs/specifications.md) for the remaining measurements.

### Earlier hardware variants

The [B1 5 V budget prototype](hardware/budget/README.md) and [A0.2 higher-headroom carrier](hardware/electrical/README.md) are separate, earlier designs. Their board layouts, enclosure files, cost estimates and draft fabrication outputs apply only to those variants. The current two-main-board design is described above; earlier development checkpoints remain in the [fabrication inventory](hardware/fabrication/README.md).

**No hardware has been ordered or assembled.** Audio performance, relay fault timing, power/thermal behavior, card I/O and physical fit remain unmeasured. Draft fabrication files are not a production release. Start with the [hardware guide](hardware/README.md) and [clone roadmap](docs/clone-roadmap.md).

```sh
./build/rmx_memory_budget
uv run --locked python tools/generate_hardware.py --check
./build/rmx_card_export Performance.rmx /path/to/new-card-folder
```

The exporter writes the project's card layout. `--settings-only` exports User settings without needing audio files; `--samples-only` exports samples. Original RSD/SD interoperability, USB MIDI, live card insertion and complete lighting feedback remain unfinished. See the hardware guide for supported formats and calibration instructions.

## Reference

[Controls](docs/controls.md) / [Routing](docs/routing.md) / [Specifications](docs/specifications.md) / [Validation](docs/validation.md) / [Hardware](hardware/README.md) / [Roadmap](docs/clone-roadmap.md)

[Mac packages](docs/release.md) / [Reference captures and runtime checks](docs/reference-validation.md) / [Engineering update](docs/engineering-update-2026-10-22.md)

The historical browser prototype is kept in `prototypes/web/`. Its guide is [here](docs/legacy-prototypes.md). The retired Swift prototype is available in Git history.

## Assets and licensing

Original project material is covered by the [AFX-1000 Proprietary Rights Notice](LICENSE), copyright 2026 Axel McKenna, all rights reserved. It covers the project's original software, firmware, legacy prototypes, PCB and mechanical design files, documentation and assets to the extent the owner holds the relevant rights. Reuse, personal builds, manufacture and redistribution require separate written permission, subject to the exceptions in the notice.

Factory drums and the current panel artwork are made by this project. The native and plugin interfaces use a panel generated from [drawing code](tools/assets/generate_panel.mm), with no manufacturer photograph in current builds. Third-party software, footprints and other supplied material retain their own terms. JUCE and optional Link need a compatible licensing route for distribution; the project notice does not override their copyleft obligations. See [source and dependency notices](THIRD_PARTY_NOTICES.md).
