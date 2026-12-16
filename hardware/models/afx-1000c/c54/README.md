# AFX-1000C · C54 Home

**Engineering review only. Hold orders, fabrication, flashing and powered use.** The new power PCB delays the processor supply so the display capacitor can charge first. Audio, controller, enclosure, lever and harness pin order stay as in C53 Home 129k. No firmware command is needed. Estimated cost for one DIY unit delivered in New Zealand is **NZ$777.03 including GST**.

[Assembly map](assembly.html) · [Wiring](wiring.html) · [Harness](harness.html) · [Power board](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [Verification](kit.json)

Open the HTML files locally. The map starts at W.U19. Board prefixes A, W and P identify the audio, power and controller boards.

![Power switch orientation and the two separate J4 supply pins](placement.svg)

## What changed

W.U19 is a [TI TPS22953DQCR](https://www.ti.com/lit/ds/symlink/tps22953.pdf) in DQC0010A. W.U18 enables it alongside W.U4 via REG_EN. W.U11 can pull that line low on a fault. IN takes STAR5, BIAS takes PROTECTED, SNS connects to OUT, PG is unused and the exposed pad connects to ground. C40 bypasses IN, C42 bypasses BIAS and C41 sets the output slew. The TPS22954 has different discharge behaviour and is excluded.

**Keep W.J4 pins 1 and 3 separate.** Pin 1 now carries VIN_SEED to the processor. Pin 3 still carries STAR5 to the display and C26. Pins 2 and 4 are returns. Use the C54 wiring map even though the connector and wire order are unchanged. Check the lid travel with a loose cord before cutting. The 170 mm estimate and [C53 routing trials](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c53/cord/README.md) still require a fit check.

The 94 × 58 mm two-layer W board has 110 top-side SMT positions. The four new parts fit without moving any previous part. Check the U19 marker against pad 1 at upper right. The [placement list](positions.csv) uses a bottom-left origin, with U19 at (40.85, 32.35) mm, 270° and pad 1 at (41.85, 33.30) mm. Confirm the assembler’s rotation convention. Match W.R43 to KOA RN73H2ATTD1293B25, 129 kΩ.

## What the checks show

| Check | Result | Remaining uncertainty |
| --- | --- | --- |
| KiCad and assembly | All three projects checked. 453 references and 21 wires reconciled. | The 37 case models and 34 mounts match the previous review. Verify actual clearance and wire strain. |
| [Shared-enable study](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c53/startup/stage/README.md) | Zero stalls and zero dips back under 4 V across 6,144 modeled cold starts at each of two solver steps. | This reuses the C53 circuit study. It assumes simultaneous enable with U4, a dark display and simplified current limiting. Real startup timing and reverse drive are unknown. |
| [C54 copper and load sweep](overlap.csv) | At 4.845 V input, the 192 cases give a minimum Seed voltage of 4.444 V and boost input of 4.464 V. Peak demand is 2.193 A. | Only 14.29 mV above the boost target and 59.14 mA below the modeled input limit. The Seed path spans 105.45–133.39 mΩ assuming 40 mΩ for U19. |
| Enable threshold | About 3.36 mV remaining above 4.05 V after the copper bound and the 5 mV error allowance. | The 64 ngspice gate fixtures impose the supply waveform. Check the actual shared enable edge, noise and fault override. |

## Before release

1. Have the assembler review stencil and inspection access. U19 uses two paste openings over pad 11 and external ground stitching to keep open vias out of the paste. Validate the departure from TI’s example and reconcile its 0.125 mm stencil example with W.U1’s 0.10 mm process. Check exposed-pad wetting and temperature.
2. On a controlled prototype, capture input, STAR5, REG_EN, VIN_SEED and regulator startup under worst adapter drop, cold start and rapid restart. Check U11 shutdown, residual charge, inrush, backfeed via controller signals and thermal limits.
3. Confirm bypass, audio noise, headroom, distortion and switching transients with display activity. Exercise the controls and release lever in the closed case. Unchanged audio circuitry alone cannot establish audio performance.

## One complete DIY unit

[Itemised estimate](estimate.csv) · [Mouser list](mouser.csv) · [Power SMT](power-smt.csv) · [Other assembly parts](non-smt.csv)

| Change from the [combined C53 estimate](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c53/purchasing/README.md) | NZ$ incl. GST |
| --- | ---: |
| C53 Home 129k, with delivery allowances | 774.51 |
| One [U19](https://nz.mouser.com/c/?q=TPS22953DQCR) at NZ$1.86 before GST | 2.14 |
| 20 [C41 capacitors](https://www.lcsc.com/product-detail/C46653.html) at US$0.0088 each, one fitted | 0.38 |
| C40 and C42 from existing quantities | 0.00 |
| **Total** | **777.03** |

Incremental listings checked 16 December 2026. The estimate uses 15% GST and NZ$1.856944 per US dollar. It assumes existing supplier shipments, free printer access, paid materials, DIY assembly and access to reflow and inspection equipment. Stock, freight, new tooling and any paid assembly or qualification still need confirmation. This is a planning figure, not a checkout quote.

## Reproduce from the repository

From hardware/models/afx-1000c with the repository root on PYTHONPATH, use KiCad 9 with pcbnew, Python with NumPy and SciPy, Poppler and ngspice. Run `python3 verify_c54.py` for the board and recorded-result checks. Add `--mesh --startup` to re-extract W copper and rerun the startup comparisons. To regenerate W, run `/usr/bin/python3 c54_route.py` first. Use `--save` only when intentionally refreshing generated data.

For the full mechanical and firmware comparison, pass `--meshes /path/to/AFX-1000C-C49-HOME-NZ-CALIBRATION-REVIEW.zip --sdk /path/to/libDaisy --archive /new/path/review.zip` together to the verifier with the ARM build tools available. The review archive contains design sources and checks. It omits production outputs.
