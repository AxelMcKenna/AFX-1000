# Hardware models

[Overview](../../README.md) · [Hardware gallery](../README.md) · [Firmware](../../firmware/README.md) · [Software](../../docs/software.md)

| Model | Start here | Editable sources |
| --- | --- | --- |
| AFX-1000C C10 | [Design and cost](afx-1000c/c10/README.md) · [Assembly](afx-1000c/c10/ASSEMBLY.md) · [Gallery](afx-1000c/c10/GALLERY.md) | [Controller](afx-1000c/c10/controller/panel.kicad_pro) · [C08 insert](afx-1000c/c08/audio/insert.kicad_pro) · [Enclosure](afx-1000c/c10/mechanical/chassis.scad) |
| Original AFX-1000 | [System and cooling](../../AFX-1000.md) · [Qualification](../cad/engineering-07/qualification/README.md) | [S07 signal](../cad/engineering-07/signal/signal_main.kicad_pro) · [P06 power](../cad/p06_contact_trial/power/power_protection.kicad_pro) · [S7R and T4 trials](../cad/engineering-07/preflight/README.md) |

> [!WARNING]
> Both designs are prototypes. Hold fabrication, assembly, flashing and power-up pending engineering review. The provisional ESS footprint applies to the original AFX-1000.

The [B1 budget prototype](../budget/README.md) has its own [active profile](../active-profile.json). Its BOM and wiring apply only to B1.

## Check C10

C10 reuses the C08 audio insert, the C09 panel protocol and earlier board generators. The [model history](afx-1000c/README.md) and the gallery came from [the same revision](https://github.com/AxelMcKenna/AFX-1000/commit/3668ee26e6fc4bdab23980c9a12887cdc0fbaf3b). Later experiments on the model branch have their own validation records.

With KiCad 9, its standard libraries, Python 3.12 and a C++20 compiler installed, run from the repository root.

```sh
PYTHONPATH=. python3 hardware/models/afx-1000c/verify_c10.py
```

This checks the panel and insert against their netlists, compiles the panel protocol tests and verifies the wiring, placements and cost calculation. The [model guide](afx-1000c/c10/README.md) also covers regenerating CAD and manufacturing outputs. The [gallery guide](afx-1000c/c10/GALLERY.md) covers the renders.
