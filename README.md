# AFX-1000C · C10

<table>
  <tr>
    <th>Overview</th>
    <td><a href="hardware/README.md">Hardware</a></td>
    <td><a href="firmware/README.md">Firmware</a></td>
    <td><a href="docs/software.md">Software</a></td>
  </tr>
</table>

**C10** is a standalone stereo DJ effects processor with three-band isolation, ten scene effects, an X-Pad sampler and a spring-return release lever. The controls and processor lift out together on one board. Four keyed plugs connect the lid to the base.

[![Assembled C10 with three isolator knobs, a recessed beat strip, ten scene selectors and the orange swing release](hardware/models/afx-1000c/c10/renders/complete.jpg)](hardware/models/afx-1000c/c10/renders/complete.jpg)

[Design and cost](hardware/models/afx-1000c/c10/README.md) · [Assembly guide](hardware/models/afx-1000c/c10/ASSEMBLY.md) · [Exploded view](hardware/README.md#exploded-assembly) · [Panel lighting](hardware/README.md#controls-and-lighting) · [Circuit boards](hardware/README.md#circuit-boards) · **[Original AFX-1000 design](AFX-1000.md)**

**Prototype · 334 × 157 mm · 48 kHz.** The estimated DIY cost for one unit is **NZ$637.62** including GST, delivery and filament, assuming free printer access.

> [!WARNING]
> **Hold fabrication and power-up pending review.** Pricing, physical fit and audio performance still need confirmation.

[Repository guide](docs/README.md) · [Hardware models](hardware/models/README.md) · [Verification and archives](hardware/archive/README.md)

## Project status

| Area | Verified so far | What still needs checking |
| --- | --- | --- |
| [Hardware](hardware/README.md) | The [C10 verifier](hardware/models/README.md#check-c10) passed the board, control matrix and wiring checks. | Physical fit, electrical safety and audio performance. |
| [Firmware](firmware/README.md) | The original AFX-1000 firmware (F06) passed 16 host test groups and built for both audio profiles. | Timing on the original processor, converter operation, controls and card I/O. |
| [Software](docs/software.md) | The Mac app has processed live rekordbox audio. AU and VST3 build locally. | DAW compatibility, physical controller routing and round-trip latency. |

## Run it

[![Build](https://github.com/AxelMcKenna/afx-1000/actions/workflows/build.yml/badge.svg)](https://github.com/AxelMcKenna/afx-1000/actions/workflows/build.yml)
![macOS 12+](https://img.shields.io/badge/macOS-12%2B-222222?style=flat-square&logo=apple&logoColor=white)
![Standalone / AU / VST3](https://img.shields.io/badge/Standalone-AU_%2F_VST3-222222?style=flat-square)
![C++20](https://img.shields.io/badge/C%2B%2B-20-167d8d?style=flat-square)
![Standalone hardware development](https://img.shields.io/badge/Hardware-Standalone_development-d69a36?style=flat-square)

The [AFX engine](https://github.com/AxelMcKenna/afx-engine) runs as a native Mac app, AU and VST3. It lives in its own repository and is pinned here as a submodule, so clone with `--recurse-submodules` or run `git submodule update --init --depth 1`. Use it with rekordbox through app capture or an audio interface. The effects and factory drums are original implementations. Matching the RMX-1000’s sound and timing remains a work in progress.

C10 uses internal drum banks and has no card-based sample or preset import. See the [original AFX-1000 firmware](firmware/README.md) for F06 card support.

[Build the native Mac app](docs/software.md#run-it) on macOS 12+ with Xcode Command Line Tools and CMake 3.24+. For [rekordbox](docs/software.md#with-rekordbox), use direct app capture on macOS 14.2+ or route audio through an interface.

<a name="build"></a>
<a name="python-tooling"></a>

[AU and VST3 builds](docs/software.md#plugin-builds) · [Python tooling](docs/software.md#python-tooling) · [Engine tests and offline audio](docs/software.md#engine-tests-and-offline-audio) · [Firmware builds](firmware/README.md#build-and-test)

<details>
<summary>Repository layout</summary>

| Directory | Purpose |
| --- | --- |
| [`engine/`](https://github.com/AxelMcKenna/afx-engine) | The audio engine, its tests, tools and sound research (submodule) |
| `src/` | Native Mac app and plugin adapters |
| [`firmware/`](firmware/README.md), [`hardware/`](hardware/README.md) | Embedded targets, electronics, mechanics and qualification evidence |
| [`tools/`](tools/README.md) | Hardware generators, app and plugin probes, artwork and packaging |
| [`tests/`](tests/README.md) | Separate hardware, packaging and tooling suites |
| `research/` | Component and circuit investigations |
| `docs/`, `assets/`, `prototypes/` | Guides and review records, product assets and earlier UI prototypes |

Former source paths are listed in the [migration index](docs/path-migrations.json). Build outputs and large local artifacts remain under ignored `build*/` directories.

</details>

## Assets and licensing

**© 2026 Axel McKenna. All rights reserved.** The [proprietary rights notice](LICENSE) covers original software, firmware, prototypes, PCB and mechanical designs, documentation and assets. Subject to its exceptions, reuse, personal builds, manufacture and redistribution require separate written permission. Public access and build instructions grant no additional rights. GitHub’s applicable platform permissions remain in effect.

The factory drums and [panel artwork](tools/assets/generate_panel.mm) are original. Third-party materials retain their own terms, including the distribution requirements for JUCE and optional Ableton Link. See [source and dependency notices](THIRD_PARTY_NOTICES.md).
