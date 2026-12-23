# AFX-1000 · Software

<table>
  <tr>
    <td><a href="../README.md">Overview</a></td>
    <td><a href="../hardware/README.md">Hardware</a></td>
    <td><a href="../firmware/README.md">Firmware</a></td>
    <th>Software</th>
  </tr>
</table>

[Mac app](#run-it) · [rekordbox](#with-rekordbox) · [Effects](#effects-and-sampling) · [Build](#build) · [Status](#status) · [Reference](#reference)

The native Mac app and the AU, VST3 and JUCE standalone builds share the same C++20 engine. Use the native app for direct rekordbox capture or load a plugin in your DAW.

[![AFX-1000 software panel artwork showing Scene FX, Isolate FX, X-Pad and Release FX](../assets/panel.png)](../assets/panel.png)

## Run it

Requires macOS 12+, Xcode Command Line Tools and CMake 3.24+. The default native app needs no third-party SDK. Ableton Link is optional and disabled by default.

For app work, use the [smaller desktop checkout](README.md#desktop-app-and-engine) to skip historical hardware data. For the complete repository and all test inputs, use the following commands.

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

The capture route mutes duplicate dry playback while active. Stopping it restores normal rekordbox playback. The AU/VST3 versions are for plugin hosts. rekordbox integration uses audio routing.

For an FLX4 or FLX6 with an audio interface, route the master and cue separately.

```text
FLX master RCA -> Interface inputs -> RMX -> Interface outputs -> Speakers
rekordbox cue  -> FLX headphones
```

Physical FLX routing and cue separation still need testing. BlackHole and mixer send/return setups are covered in the [routing guide](routing.md).

## Effects and sampling

These features describe the desktop builds. C10 uses internal drum banks and has no card-based sample or preset import.

- **Scene FX** — BPF Echo, Echo, Noise, Spiral Up, Reverb Up, HPF Echo, LPF Echo, Crush Echo, Spiral Down and Reverb Down.
- **Isolate FX** — three bands, with Isolator, Cut/Add, Trans/Roll and Gate/Drive modes.
- **X-Pad** — four internal drums and four sample banks, 16 bank variants, WAV import, pitch, rolls, hold and overdub.
- **Release FX** — Back Spin, Echo and Vinyl Brake.

Auto BPM, tap tempo, quantized rolls, assignable X-Pad divisions including triplets, MIDI learn, soft takeover and DAW automation are included.

Loop tempo and pitch have separate playback controls. AUTO can follow detected beat phase, and MIDI clock supports Start, Stop, Continue and Song Position Pointer. See [sync](synchronization.md) and [sample stretching](https://github.com/AxelMcKenna/afx-engine/blob/main/docs/sample-stretching.md) for the implementation limits.

Overdub runs a four-beat pattern. Each bank holds 16 seconds of audio. Slot 1 supports BPM-tagged loops. Sample editing includes trim, reverse, normalization and BPM/loop settings. Pad one-shots trigger immediately.

<details>
<summary>Drum voices, Noise and pitch controls</summary>

Rebuilt kick, snare, clap and hat voices, with independent gain, decay and envelope choices. Noise now has a resonant filter sweep, shaped modulation and a damped echo return. Faster pitched playback uses a band-limited reader. A linked stereo peak limiter catches output overshoots.

Pitch travel has separate up/down ranges from 1 to 24 semitones. The extra range is a project extension. These changes are implemented, but have not been matched against recordings of an RMX-1000. [DSP notes](https://github.com/AxelMcKenna/afx-engine/blob/main/docs/dsp-model.md) cover the details and limits.

</details>

## Build

### Plugin builds

```sh
cmake -S . -B build-plugins \
  -DCMAKE_BUILD_TYPE=Release \
  -DRMX_BUILD_PLUGINS=ON
cmake --build build-plugins --parallel 4
```

Fetches JUCE 8.0.6. Use `-DRMX_JUCE_PATH=/path/to/JUCE` for a local checkout. Outputs are in `build-plugins/RMXPlugin_artefacts/Release/`.

For a universal Mac build, use a fresh build directory and add `'-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64'`. Distribution signing and notarization need your Apple credentials. The native build script signs ad hoc for local use.

JUCE's license applies to distribution of the plugin builds.

### Python tooling

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run from the repository root.

```sh
uv sync --locked
uv run --locked python -m unittest discover -s tests/tooling
uv run --locked python -m unittest discover -s tests/hardware -p 'a*_integration_tests.py'
```

uv uses Python 3.12 from `.python-version` and creates an ignored `.venv/`. The root `pyproject.toml` declares NumPy, Pillow, SciPy, Shapely and trimesh. `uv.lock` pins the resolved environment. Run Python tools with `uv run --locked python ...`. Use `uv add <package>==<version>` to change a pinned dependency, and commit both project metadata and the lockfile.

Configure CMake through `uv run --locked cmake ...` so its Python tests use this environment. An existing CMake build may retain a previously selected interpreter. Use a fresh build directory or explicitly set `-DPython3_EXECUTABLE=/absolute/path/to/.venv/bin/python` when reconfiguring.

The six hardware `requirements.txt` files remain frozen dependency snapshots referenced by historical source hashes. New development and CI use the root uv project. OpenSCAD, KiCad and the ARM toolchain remain separate native dependencies. Checks that need KiCad's `pcbnew` module still use KiCad's own Python interpreter.

### Engine tests and offline audio

The engine, its tests, the benchmark and the offline renderer live in the [engine repository](https://github.com/AxelMcKenna/afx-engine). You can build them from the pinned copy here, on macOS or Linux.

```sh
uv run --locked --project engine cmake -S engine -B build/engine -DCMAKE_BUILD_TYPE=Release
cmake --build build/engine --parallel 4
ctest --test-dir build/engine --output-on-failure
./build/engine/rmx_benchmark
./build/engine/rmx_render input.wav output.wav "assets/presets/Spiral Build.rmx"
```

The renderer's preset argument is optional. Benchmarks measure DSP processing time.

Render 21 drum, pitch, roll and Noise audition clips without opening an audio device.

```sh
cmake --build build/engine --target rmx_sound_preview --parallel 4
./build/engine/rmx_sound_preview build/sound-audition
```

Choose a new output directory each time. The current engine generates these clips.

To move this repository to a newer engine, run `git submodule update --remote engine`, test, then commit the new pin.

## Status

| Area | Current state |
| --- | --- |
| Native Mac audio | Direct rekordbox capture and speaker output have worked in a live session. The latest saved-route/restart behavior still needs a live check. |
| AU / VST3 | Build locally. Earlier universal artifacts include Apple Silicon and Intel slices. The latest sound review builds are arm64. Full DAW validation and Intel runtime checks remain open. |
| Synchronization | AUTO, tap, host transport and MIDI clock are implemented. Optional Link builds and controlled local peer tempo/phase checks pass. Live rekordbox and audio-loopback alignment remain unverified. See [sync](synchronization.md). |
| Sound matching | Latest drum/Noise changes are ready for listening. No reference-unit comparison or claim of identical effects. |
| Live use | Physical FLX4/FLX6 routing, cue separation, a live two-hour soak and measured round-trip latency remain open. |

The engine uses stereo floating-point audio and preallocated processing buffers. The core audio callback does no allocation, locking, file I/O or UI work. Signal checks cover 44.1, 48, 88.2 and 96 kHz. Results belong to the revisions and configurations documented in [validation](validation.md). They do not establish MCU deadlines or hardware-equivalent specifications. See [specifications](specifications.md) for the remaining measurements.

## Reference

[Controls](https://github.com/AxelMcKenna/afx-engine/blob/main/docs/controls.md) / [Routing](routing.md) / [Specifications](specifications.md) / [Validation](validation.md) / [Hardware](../hardware/README.md) / [Roadmap](clone-roadmap.md)

[Mac packages](release.md) / [Reference captures and runtime checks](https://github.com/AxelMcKenna/afx-engine/blob/main/docs/reference-validation.md) / [Engineering update](engineering-update-2026-10-22.md)

The historical browser prototype is kept in `prototypes/web/`. See the [prototype guide](legacy-prototypes.md). The retired Swift prototype is available in Git history.
