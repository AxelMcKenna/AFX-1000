# Repository guide

[Overview](../README.md) · [Hardware](../hardware/README.md) · [Firmware](../firmware/README.md) · [Software](software.md)

| Task | Start here |
| --- | --- |
| Compare hardware and open KiCad projects | [Model index](../hardware/models/README.md) · [Engineering status](../hardware/fabrication/active/README.md) |
| Work on C10 | [Controller and insert](../hardware/models/afx-1000c/c10/README.md) · [Panel protocol](../hardware/models/afx-1000c/c09/firmware/) · [Verify C10](../hardware/models/README.md#check-c10) |
| Review the original AFX-1000 | [Assembly and cooling](../AFX-1000.md) · [F06 firmware](../hardware/firmware/full_engine/README.md) · [Board history](../hardware/REVISIONS.md) |
| Run the app or plugins | [Mac setup](software.md#run-it) · [Routing](routing.md) · [Plugin builds](software.md#plugin-builds) |
| Work on DSP | [AFX engine](https://github.com/AxelMcKenna/afx-engine) · [DSP model](https://github.com/AxelMcKenna/afx-engine/blob/main/docs/dsp-model.md) · [Synchronization](synchronization.md) · [Validation](validation.md) |
| Find an experiment | [Research](../research/README.md) · [Fabrication tools](../hardware/fabrication/TOOLS.md) · [Saved trials](../hardware/fabrication/experiments/INDEX.md) |
| Reproduce a check | [Test suites](../tests/README.md) · [Developer tools](../tools/README.md) · [Archived snapshots](../hardware/archive/README.md) |

## Working with a smaller checkout

A full checkout includes historical routing trials. Choose a profile when starting a new clone to avoid downloading unrelated hardware records.

### Desktop app and engine

This checkout includes the app and plugin sources and the engine. The CTest suite also needs hardware inputs, so it is turned off here.

```sh
git clone --filter=blob:none --sparse https://github.com/AxelMcKenna/AFX-1000.git
cd AFX-1000
git sparse-checkout set src tools assets docs firmware engine
git submodule update --init --depth 1
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DRMX_BUILD_TESTS=OFF
cmake --build build --parallel 2
```

To run the engine tests, see the [engine repository](https://github.com/AxelMcKenna/afx-engine). On macOS, continue with `./build-app.sh` and `open build/RMX.app`. See the [software guide](software.md#run-it) for prerequisites.

### C10 hardware

This checkout includes the model and shared inputs for the [C10 checks](../hardware/models/README.md#check-c10).

```sh
git clone --filter=blob:none --sparse https://github.com/AxelMcKenna/AFX-1000.git
cd AFX-1000
git sparse-checkout set hardware/models hardware/electronics/common hardware/electronics/led_driver hardware/electronics/control_inputs hardware/firmware docs firmware
PYTHONPATH=. python3 hardware/models/afx-1000c/verify_c10.py
```

For a historical candidate, include `hardware/libraries` alongside its staging directory. Use the [archive guide](../hardware/archive/README.md) if a review needs the exact pre-consolidation checkout. Check available disk space before expanding a sparse checkout.

## Keeping the guides current

Stage new files before running the index checks. Regenerate the [catalog](../hardware/fabrication/workspace-catalog.json) and tool index after changing fabrication paths.

```sh
python3 -m tools.artifacts.catalog_hardware
python3 -m tools.artifacts.catalog_hardware --check
python3 -m tools.artifacts.check_repository
```

Keep working exports under ignored `build/artifacts/`. The [artifact policy](artifacts.md) explains which source files, previews and verification records to commit.
