# AFX-1000 · Firmware

<table>
  <tr>
    <td><a href="../README.md">Overview</a></td>
    <td><a href="../hardware/README.md">Hardware</a></td>
    <th>Firmware</th>
    <td><a href="../docs/software.md">Software</a></td>
  </tr>
</table>

[C10 panel](#c10-panel-and-controls) · [F06 build and test](#build-and-test) · [Controls and wiring](#controls-and-wiring) · [Card export](#card-export) · [Verification](#verification)

## C10 panel and controls

The [C10 controller](../hardware/models/afx-1000c/c10/README.md) uses the [C09 control matrix and protocol](../hardware/models/afx-1000c/c09/firmware/). The [C10 verifier](../hardware/models/afx-1000c/verify_c10.py) builds the panel tests and checks all 96 switch and indicator positions against the routed board. See the [verification commands](../hardware/models/README.md#check-c10).

C10 uses internal drum banks and has no card-based sample or preset import. Hold flashing and power-up pending hardware review.

## Original AFX-1000 · F06

The following build and card instructions apply to the [original AFX-1000](../AFX-1000.md).

**F06** runs the shared C++20 audio engine on the Daisy Seed 3 target. It has two build profiles, one for onboard audio and one for the [external converter](../hardware/firmware/EXTERNAL-CONVERTER.md).

> [!IMPORTANT]
> F06 has passed host checks and ARM builds. The physical unit remains untested. Keep the [hardware](../AFX-1000.md) unpowered.

## Build and test

Use CMake 3.24+ and a C++20 compiler. Run the host suite from the repository root.

```sh
cmake -S hardware/firmware/full_engine -B build/full-engine-host -DCMAKE_BUILD_TYPE=Release
cmake --build build/full-engine-host --parallel 4
ctest --test-dir build/full-engine-host --output-on-failure
```

For ARM builds, use the [pinned libDaisy checkout instructions](../hardware/firmware/README.md#build) through the recursive submodule update. The engine files come from `engine/src/core/sources.txt`, so a new engine file needs no change here. Skip the F05 make commands and run the [F06 verification script](../hardware/firmware/full_engine/README.md) with your SDK and ARM toolchain paths. The verification script rebuilds both profiles and checks memory placement without flashing a device.

## Controls and wiring

The engine exposes 152 parameters. The card stores 122 advanced User settings. Physical gains, selectors and momentary controls stay under panel control.

| Interface | Implementation |
| --- | --- |
| Sensors and switches | [Pin assignments and wiring](../hardware/firmware/README.md#wiring-contract) · [Control inputs](../hardware/firmware/control-inputs.csv) |
| LEDs and display | [Channel assignments](../hardware/firmware/README.md#leddisplay-channel-contract) · [Interactive panel test](../AFX-1000.md#panel-lighting) |
| Fault recovery | [How invalid sensor frames stop effects and suppress held inputs](../hardware/firmware/full_engine/CONTROL_RECOVERY.md) |
| Calibration | [Prototype procedure](../hardware/firmware/README.md#prototype-calibration-and-first-power-procedure) · [Hardware qualification](../hardware/cad/engineering-07/qualification/README.md) |

## Card export

The four factory drums remain available alongside 16 user slots. Each WAV is limited to 96,000 decoded frames and two seconds. DSP and sample storage share a 60 MiB SDRAM allocation. See the [storage formats and boot sequence](../hardware/firmware/STORAGE.md).

After [building the engine tools](../docs/software.md#engine-tests-and-offline-audio), run these commands from the repository root with your preset and a new output folder.

```sh
./build/engine/rmx_memory_budget
uv run --locked python tools/generate_hardware.py --check
./build/engine/rmx_card_export Performance.rmx /path/to/new-card-folder
```

Use `--settings-only` to export User settings without audio files or `--samples-only` to export samples. The exporter writes the AFX-1000 card layout. Original RSD/SD compatibility, card writing on the device, live card insertion, USB MIDI and complete lighting feedback remain unfinished.

## Verification

The [F06 verification record](../hardware/validation/full-engine/verification.json) covers both ARM builds, [16 host test groups](../hardware/validation/full-engine/host-tests.txt) and five focused sanitizer groups. Processor timing, converter audio, sensor ranges, card power and boot behavior still need physical measurements.

Earlier work includes the [F05 firmware and board contracts](../hardware/firmware/README.md), the [runtime snapshot](../hardware/runtime/README.md) and the [B1 Daisy adapter](daisy/).
