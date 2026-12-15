# AFX-1000 · Hardware

<table>
  <tr>
    <td><a href="../README.md">Overview</a></td>
    <th>Hardware</th>
    <td><a href="../firmware/README.md">Firmware</a></td>
    <td><a href="../docs/software.md">Software</a></td>
  </tr>
</table>

## AFX-1000C · C10

[Design and cost](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/README.md) · [Assembly guide](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/ASSEMBLY.md) · [Exploded view](#exploded-assembly) · [Lighting](#controls-and-lighting) · [Circuit boards](#circuit-boards) · **[Original AFX-1000 design](../AFX-1000.md)**

**C10** is a standalone stereo DJ effects processor with three-band isolation, ten scene effects, an X-Pad sampler and a spring-return release lever. The controls and processor lift out together on one board. Four keyed plugs connect the lid to the base.

**Prototype · 334 × 157 mm · 48 kHz.** The estimated DIY cost for one unit is **NZ$637.62** including GST, delivery and filament, assuming free printer access. Pricing, physical fit and audio performance still need confirmation. Hold fabrication and power-up pending review.

Select any render for full resolution. The finishes, lighting and component bodies are illustrative. [Gallery and rendering instructions](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/GALLERY.md) · [Panel PCB](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/controller/panel.kicad_pro) · [Print list](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/mechanical/print.csv) · [Parts and order quantities](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/orders.csv)

## Controls and lighting

[![Dim-room view with amber meters, selected effects and a red 128 BPM display](models/afx-1000c/c10/renders/lights.jpg)](models/afx-1000c/c10/renders/lights.jpg)

| Isolate FX and X-Pad | Scene and Release FX |
| --- | --- |
| [![Three band controls above the four sampler keys and eight beat divisions](models/afx-1000c/c10/renders/sampler.jpg)](models/afx-1000c/c10/renders/sampler.jpg) | [![Scene selectors around the depth dial beside the swing lever and its return loop](models/afx-1000c/c10/renders/scene.jpg)](models/afx-1000c/c10/renders/scene.jpg) |

The eight beat divisions sit on a continuous film over the touch electrodes. On the right, select Back Spin, Echo or Vinyl Brake with the slide, then pull the orange lever to vary the effect. The return post partly hides the **SPIN** label from the angle shown in the close-up. The overhead view shows all three labels.

[Panel layout](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/mechanical/assembly.svg) · [Full-size overlay](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/mechanical/legends.svg) · [Keycap markings](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/mechanical/caps.svg)

## Exploded assembly

[![Five layers showing the controls, printed lid, full-width controller, power and audio assemblies, and lower tray](models/afx-1000c/c10/renders/exploded.jpg)](models/afx-1000c/c10/renders/exploded.jpg)

The printed lid captures the button and slide caps. The **326 × 149 mm** board underneath spans both lid halves. The stereo insert and power modules stay in the tray when you lift off the lid. Wiring and some small hardware are omitted to show how the parts line up.

## The removable controller

[![Component side of the controller with the pots, keys, display, meters and touch strip in place](models/afx-1000c/c10/renders/front.jpg)](models/afx-1000c/c10/renders/front.jpg)

The upper face carries ten pots, 29 push switches, four slides, three digits and 72 indicators. The angle sensor sits directly below the lever pivot.

[![Underside of the lid with the Seed 3 and four white connectors visible](models/afx-1000c/c10/renders/back.jpg)](models/afx-1000c/c10/renders/back.jpg)

With the lid turned over and the rear edge at the top, the two-pin bypass header is at the upper left. The other three surround the processor.

[![Detail of the Seed 3 between the six-pin relay, five-pin audio and four-pin power headers](models/afx-1000c/c10/renders/sockets.jpg)](models/afx-1000c/c10/renders/sockets.jpg)

| Header | Pins | Connection |
| --- | ---: | --- |
| J2 | 2 | Manual bypass |
| J4 | 4 | Processor and display power |
| J5 | 5 | Stereo audio in and out, with ground |
| J6 | 6 | Relay control and supply |

[Connector locations](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/underside.svg) · [All 17 conductors](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/loom.csv) · [Assembly sequence](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/ASSEMBLY.md)

## Inside the base

[![Open tray with the two power assemblies in the centre and the square stereo insert at the right](models/afx-1000c/c10/renders/installed.jpg)](models/afx-1000c/c10/renders/installed.jpg)

The left side is open because the controller now travels with the lid. The two small boards illustrate the space reserved for the protected 5 V supply and 24 V converter. The **100 × 100 mm** stereo insert on the right carries over from C08.

[![Rear panel showing the low-voltage openings, switch and two pairs of RCA jacks](models/afx-1000c/c10/renders/ports.jpg)](models/afx-1000c/c10/renders/ports.jpg)

## Circuit boards

[![Unpopulated component side of the routed C10 panel with eight touch electrodes along the lower edge](models/afx-1000c/c10/renders/copper.jpg)](models/afx-1000c/c10/renders/copper.jpg)

The eight rectangular electrodes are part of the controller PCB. Solder mask covers them beneath the touch film.

[![Close-up of the C08 stereo insert with the analogue stages, capacitors and relays](models/afx-1000c/c10/renders/audio.jpg)](models/afx-1000c/c10/renders/audio.jpg)

[Controller PCB](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/controller/panel.kicad_pcb) · [Stereo insert PCB](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c08/audio/insert.kicad_pcb) · [Base connections](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c10/base.csv)

## Other designs

- **[Original AFX-1000](../AFX-1000.md)** · Separate signal and power boards, enclosure renders, PCB layouts and engineering checks.
- **[AFX-1000C C09](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c09/GALLERY.md)** · Earlier hand-wired panel with an [interactive lighting preview](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c09/viewer.html) and [DIY build estimate](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c09/README.md).
- [Compare AFX-1000C revisions](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/README.md)

## Original AFX-1000 engineering guides

The following guides cover the [original S7R signal and P06-T4 power boards](../AFX-1000.md). These layouts and fit checks apply only to that model. **Hold fabrication and power-up** until the ESS footprint is confirmed and both boards pass qualification.

[Board projects](../AFX-1000.md#current-hardware-two-main-pcbs) · [Panel lighting](../AFX-1000.md#panel-lighting) · [Heatsink](../AFX-1000.md#heatsink-and-thermal-contacts) · [Firmware](../firmware/README.md)

Browse the [current designs](fabrication/active/README.md),
[retained experiments](fabrication/experiments/README.md), or
[complete workspace catalog](fabrication/workspace-catalog.json).

Before fabrication, complete routing and current-return paths, obtain the approved ESS package/land/stencil inputs, verify critical power and control circuits, finalize inter-board interfaces and exact parts, and review the manufacturing outputs and installed fit. The [fabrication inventory](fabrication/README.md) records the detailed engineering history and remaining work.

<details>
<summary>Earlier unpowered fit prototype · TBH01 r6 and TBH03 r5</summary>

These parts check fit on the earlier tray. For the T4 trial, use the [matching kit and shell](cad/engineering-07/cooling/t4/README.md).

Start with the [print-first kit](cad/two_board_print_02/TBH01-r6-print-first-kit.zip) and [print order](cad/two_board_print_02/README.md). Test the four core coupons, then print the tray before the lid. The minimum case uses three one-piece parts or twelve split pieces.

The [TBH01 r6 print package](cad/two_board_print_01/README.md) supplies checked housing STLs for an **unpowered fit prototype**. It includes actual board supports, a removable lid and bolted split parts. The largest split part is 175 × 192.4 × 43.6 mm before brim. For the lever, use the [TBH03-r5 add-on](cad/two_board_print_03/TBH03-lever-retention-r5.zip) and [assembly instructions](cad/two_board_print_03/README.md). Its removable bearing cap and replacement bracket supersede the original r6 lever bracket. All fourteen delivered meshes and nineteen clearance/retention checks pass independent review. Selector/display/LED/sensor carriers, lever spring and magnet retention, harness integration and operating cooling remain unfinished. Its TBP61 placement snapshot is preserved by the TBP62–67 copper changes. The eight-layer signal board and ten-layer power option have provisional stacks. The [eight-layer power alternative](cad/power_completion/native-routes-3/README.md) retains three opens.

</details>

| Area | Sources and current instructions |
| --- | --- |
| Current main boards and fabrication work | [Current KiCad projects](fabrication/active/README.md), [earlier AUX review](fabrication/staging/two-board-power-aux-local-distribution-native-03/final-review.json), [fabrication inventory](fabrication/README.md) |
| Firmware and pin assignments | [Firmware overview](../firmware/README.md), [wiring contract](firmware/README.md#wiring-contract), [external converter profile](firmware/EXTERNAL-CONVERTER.md) |
| Electronics and board contracts | [Electronics index](electronics/README.md) |
| Enclosure, mechanisms and CAD generation | [CAD guide](cad/README.md), [button-fit fixture](cad/BUTTON-FIT.md) |
| Component investigations | [Research shortlist](../research/hardware/components.md) |
| Verification records and open gates | [Validation index](validation/README.md) |
| Archived review bundles | [Release artifact catalog](releases/README.md) |
| Earlier architectural discussion | [Design history](../docs/hardware/history/2026-10-23-system-design.md) |

### Build and check

Build the shared engine and host tests using the [core build instructions](../docs/software.md#core-tests-and-offline-audio). The [firmware guide](../firmware/README.md) documents the pinned SDK, ARM toolchain and both profiles. Run board tools as Python modules from the repository root. Each board guide lists its regeneration and native KiCad checks.

Keep current instructions in these guides, investigations in `research/`, and dated design narratives in `docs/hardware/history/`. Passing generated or host checks does not establish physical hardware performance.

### Earlier designs

[Board and enclosure history](REVISIONS.md) · [Earlier S06 and P06 review](cad/engineering-06/README.md) · [Copper and clock comparison](cad/engineering-06/review.html) · [Searchable component and pin map](cad/engineering-06/bench.html)

The [earlier development handoff](DEVELOPMENT.md), [A11 housing study](cad/a11/README.md), [electronics source designs](electronics/README.md), [B1 budget prototype](budget/README.md) and [A0 enclosure reference](cad/a0-reference/README.md) document predecessor variants. Their layouts, fit checks and fabrication files apply to their own revisions. Use the [two main boards](../AFX-1000.md#current-hardware-two-main-pcbs) for the current main-board design.

<details>
<summary>Folder ownership and generated files</summary>

- `fabrication/`: current integrated board candidates, routing audits and fabrication preparation records.
- `firmware/`: embedded adapters, board configuration, pin maps and ARM build tooling.
- `electronics/<board>/`: editable KiCad designs, generators, independent contracts, BOMs and verification scripts. `electronics/common/` provides shared EDA utilities.
- `cad/`: editable OpenSCAD models and geometry generators. Small generated coordinate files and verification records remain beside their inputs.
- `validation/`: small verification records. Historical records retain the paths and hashes of their original source snapshot.
- `releases/`: manifests and recovery instructions for review bundles.

Large review archives and generated meshes/renders live under the ignored `build/artifacts/` directory. Selected documentation images live in `docs/assets/hardware/`. See the [artifact policy](../docs/artifacts.md).

</details>
