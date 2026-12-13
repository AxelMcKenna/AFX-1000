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

*S7R and P06-T4 concept with the finned heatsink and feet installed.* [Exploded view](#assembled-and-exploded-views) · [Panel lighting](#panel-lighting) · [PCB layouts](#current-hardware-two-main-pcbs) · [Heatsink](#heatsink-and-thermal-contacts) · [Run it](#run-it)

## What's in it

- **Scene FX:** BPF Echo, Echo, Noise, Spiral Up, Reverb Up, HPF Echo, LPF Echo, Crush Echo, Spiral Down and Reverb Down.
- **Isolate FX:** three bands, with Isolator, Cut/Add, Trans/Roll and Gate/Drive modes.
- **X-Pad:** four internal drums and four sample banks, 16 bank variants, WAV import, pitch, rolls, hold and overdub.
- **Release FX:** Back Spin, Echo and Vinyl Brake.

Auto BPM, tap tempo, quantized rolls, assignable X-Pad divisions including triplets, MIDI learn, soft takeover and DAW automation are included.

Loop tempo and pitch have separate playback controls. AUTO can follow detected beat phase, and MIDI clock supports Start, Stop, Continue and Song Position Pointer. See [sync](docs/synchronization.md) and [sample stretching](docs/sample-stretching.md) for the implementation limits.

Overdub runs a four-beat pattern. Each bank holds 16 seconds of audio; slot 1 supports BPM-tagged loops. Sample editing includes trim, reverse, normalization and BPM/loop settings. Pad one-shots trigger immediately.

<details>
<summary>Drum voices, Noise and pitch controls</summary>

Rebuilt kick, snare, clap and hat voices, with independent gain, decay and envelope choices. Noise now has a resonant filter sweep, shaped modulation and a damped echo return. Faster pitched playback uses a band-limited reader; a linked stereo peak limiter catches output overshoots.

Pitch travel has separate up/down ranges from 1 to 24 semitones. The extra range is a project extension. These changes are implemented, but have not been matched against recordings of an RMX-1000. [DSP notes](docs/dsp-model.md) cover the details and limits.

</details>

## Assembled and exploded views

The six groups show the removable controls, faceplate, control carriers, two main boards, tray and cooling kit. The ceramic posts on the heatsink meet the underside of the power board through openings in the tray.

[![Exploded CAD view with the controls, faceplate, guide, two main PCBs, tray and finned heatsink separated vertically](docs/assets/hardware/afx1000-exploded.jpg)](docs/assets/hardware/afx1000-exploded.jpg)

| Inside the chassis | Rear connections |
| --- | --- |
| [![S7R and P06-T4 in the open tray, with simplified components and the lever on the right](docs/assets/hardware/afx1000-installed.jpg)](docs/assets/hardware/afx1000-installed.jpg) | [![Rear panel with illustrative audio, service and power connectors](docs/assets/hardware/afx1000-ports.jpg)](docs/assets/hardware/afx1000-ports.jpg) |

These renders combine the [mechanical assembly](hardware/cad/assembly_workflow/README.md) with the [S7R signal and P06-T4 power trials](hardware/cad/engineering-07/preflight/README.md). The open views show a provisional ESS package. Component bodies, connectors, markings and finishes are illustrative. Wiring is omitted. The exploded spacing is for visibility.

### Panel lighting

[![Low-light concept with green button indicators and meters, a blue Scene FX ring and the yellow BPM display reading 128](docs/assets/hardware/afx1000-lights.jpg)](docs/assets/hardware/afx1000-lights.jpg)

[Interactive panel and CAD gallery](hardware/cad/studio/viewer.html) · [LED channel map](hardware/electronics/led_driver/generated/channel-map.csv) · [Panel wiring](hardware/cad/two_board_controls_04/panel_electrical/README.md) · [LED driver thermal pads](hardware/cad/studio/driver-pads.svg)

Download the HTML file and open it locally. Toggle individual buttons, adjust the two meters, select a bank, set the tempo or change the ring color. The channel test shows the driver output and header pin for each of the 96 channels.

The example uses green LEDs behind 25 translucent keys, two 20-step meters and four bank indicators. TAP, NUDGE ± and BANK remain unlit. Three yellow digits display the tempo. All eight Scene FX emitters share one RGB setting. The X-Pad markings are printed. Brightness, diffusion and color balance still need prototype testing.

## Current hardware: two main PCBs

The long signal board fits inside the C-shaped power board. A 40-pin socket on the signal board carries the Daisy Seed 3. Separate panel boards connect the controls and indicators.

**Hold fabrication and power-up.** The ES9292QPRO footprint uses provisional dimensions from the ES9291Q. Confirm the package, land pattern, stencil and exposed-pad via process with ESS and the board shop before releasing either signal layout. Both boards still need [electrical, thermal and mechanical qualification](hardware/cad/engineering-07/qualification/README.md).

[![Front of the S7R and P06-T4 bare boards in their installed XY positions](docs/assets/hardware/afx1000-s7r-t4-front.jpg)](docs/assets/hardware/afx1000-s7r-t4-front.jpg)

*The [S7R and P06-T4 trials](hardware/cad/engineering-07/preflight/README.md) add two ground vias on the signal board and one supply via on the power board. The KiCad projects below are the baselines.*

### Current PCB layouts

| Baseline KiCad project | Main functions | Size | Layers |
| --- | --- | --- | ---: |
| [S07 signal](hardware/cad/engineering-07/signal/signal_main.kicad_pro) | Audio, codec, processor, controls and LED drivers | 268 × 63 mm | 8 |
| [P06 contact trial](hardware/cad/p06_contact_trial/power/power_protection.kicad_pro) | 12 V input, rail protection, monitoring, startup and fan health | 320 × 181.1 mm | 10 |

KiCad reports zero open connections on both layouts. Two warnings remain on the power board’s isolated ground references. The [S07 routing review](hardware/cad/engineering-07/README.md#routing-tradeoffs) covers clock timing and return paths. The [P06 contact study](hardware/cad/p06_contact_trial/README.md) identifies where the thermal contacts need electrical isolation.

[![Rear copper, solder mask and contact areas on the S7R and P06-T4 trials](docs/assets/hardware/afx1000-s7r-t4-back.jpg)](docs/assets/hardware/afx1000-s7r-t4-back.jpg)

| S07 · Provisional ESS codec | T4 · Supply via at P_C254 |
| --- | --- |
| [![CAD close-up of A_U201 on S07 with its pin 1 marker and 48 perimeter connections](docs/assets/hardware/afx1000-codec-mounted.jpg)](docs/assets/hardware/afx1000-codec-mounted.jpg) | [![Rear of P_C254 showing the via near one end of pad 1 before filling and capping](docs/assets/hardware/afx1000-t4-feed.jpg)](docs/assets/hardware/afx1000-t4-feed.jpg) |

*The T4 close-up shows the drill location before filling. The finished land requires a flat, solderable copper cap.*

[Codec routing and capacitor placement](hardware/cad/engineering-07/README.md#ess-codec-routing-trial) · [Interactive pad map](hardware/cad/studio/viewer.html#codec) · [Board spacing](hardware/cad/engineering-06/pair.json)

### Heatsink and thermal contacts

The [P06-T4 cooling assembly](hardware/cad/engineering-07/cooling/t4/README.md) uses a 294 × 172 mm aluminium heatsink with 49 rows of 18 mm fins. Ten ceramic posts carry heat from the power board to the plate. Wider bases under U102 and U11 lower their modeled contact temperatures by about 9 °C with full gel coverage. [Review the contact drawings and fabrication limits](hardware/cad/engineering-07/cooling/t4/review.pdf).

[![Underside of the aluminium heatsink with 49 interrupted fin rows and openings for mounting hardware](hardware/cad/engineering-07/cooling/t4/fins.jpg)](hardware/cad/engineering-07/cooling/t4/fins.jpg)

| Exploded underside | Board-side contacts |
| --- | --- |
| [![Four feet and the heatsink lifted away from the inverted T4 enclosure](hardware/cad/engineering-07/cooling/t4/exploded.jpg)](hardware/cad/engineering-07/cooling/t4/exploded.jpg) | [![Ceramic posts for U20, U102 and U101 with the offset U102 base in the centre](hardware/cad/engineering-07/cooling/t4/contacts.jpg)](hardware/cad/engineering-07/cooling/t4/contacts.jpg) |
| The four feet leave 8 mm below the fins when installed. | From left to right, U20, U102 and U101. Teal shows the insulating gel. |

*P06-T4 CAD renders. Finishes are illustrative. The exploded view omits the internal electronics and clamp screws. Select any image for full resolution.*

The T4 trial adds a filled via at the analog output capacitor. Use the [three-via treatment schedule](hardware/cad/engineering-07/cooling/t4/via-treatment.csv) with the [matching kit and shell](hardware/cad/engineering-07/cooling/t4/README.md).

### Housing and fabrication status

The [assembly checks](hardware/cad/two_board_integrated_07/README.md) cover the control carriers, sensor, lever and cooling hardware. The [assembly workflow](hardware/cad/assembly_workflow/README.md) tracks the board placements used for clearance checks. Wiring, actual part fit, loaded power rails and cooling still need prototype verification.

[Hardware guide](hardware/README.md) · [Standalone firmware](hardware/firmware/full_engine/README.md) · [Earlier boards and enclosures](hardware/REVISIONS.md) · [Fabrication inventory](hardware/fabrication/README.md)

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

**No hardware has been ordered or assembled.** Audio performance, relay fault timing, power/thermal behavior, card I/O and physical fit remain unmeasured. Draft fabrication files are not a production release. Start with the [hardware guide](hardware/README.md) and [clone roadmap](docs/clone-roadmap.md).

<details>
<summary>Hardware checks and card export</summary>

```sh
./build/rmx_memory_budget
uv run --locked python tools/generate_hardware.py --check
./build/rmx_card_export Performance.rmx /path/to/new-card-folder
```

The exporter writes the project's card layout. `--settings-only` exports User settings without needing audio files; `--samples-only` exports samples. Original RSD/SD interoperability, USB MIDI, live card insertion and complete lighting feedback remain unfinished. See the hardware guide for supported formats and calibration instructions.

</details>

## Reference

[Controls](docs/controls.md) / [Routing](docs/routing.md) / [Specifications](docs/specifications.md) / [Validation](docs/validation.md) / [Hardware](hardware/README.md) / [Roadmap](docs/clone-roadmap.md)

[Mac packages](docs/release.md) / [Reference captures and runtime checks](docs/reference-validation.md) / [Engineering update](docs/engineering-update-2026-10-22.md)

The historical browser prototype is kept in `prototypes/web/`. Its guide is [here](docs/legacy-prototypes.md). The retired Swift prototype is available in Git history.

## Assets and licensing

Original project material is covered by the [AFX-1000 Proprietary Rights Notice](LICENSE), copyright 2026 Axel McKenna, all rights reserved. It covers the project's original software, firmware, legacy prototypes, PCB and mechanical design files, documentation and assets to the extent the owner holds the relevant rights. Reuse, personal builds, manufacture and redistribution require separate written permission, subject to the exceptions in the notice.

Factory drums and the current panel artwork are made by this project. The native and plugin interfaces use a panel generated from [drawing code](tools/assets/generate_panel.mm), with no manufacturer photograph in current builds. Third-party software, footprints and other supplied material retain their own terms. JUCE and optional Link need a compatible licensing route for distribution; the project notice does not override their copyleft obligations. See [source and dependency notices](THIRD_PARTY_NOTICES.md).
