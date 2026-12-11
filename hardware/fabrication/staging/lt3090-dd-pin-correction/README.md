# LT3090 negative regulator schematic correction

P_U10 supplies −19 V and P_U11 supplies −12 V. Both use the LT3090IDD#PBF in the 3 × 3 mm DD package. Earlier power-board layouts assigned the regulated output to the package input pads and put digital 5 V on a current monitor. Fabrication requires a PCB matched to the corrected schematic with the high-current paths, bypass connections, quiet SET routing and thermal copper verified.

| Physical pad | Function | P_U10 net | P_U11 net |
|---|---|---|---|
| 1, 2, 11 (exposed) | IN | RAW_N22 | RAW_N17 |
| 3 | ILIM, internal current limit | RAW_N22 | RAW_N17 |
| 4 | IMONP, unused current monitor | RAW_N22 | RAW_N17 |
| 5 | IMONN, unused current monitor | PWR_AGND | PWR_AGND |
| 6 | SHDN, active-high drive | PWR_5V_DIG_SRC | PWR_5V_DIG_SRC |
| 7 | SET | N19_SET | N12_SET |
| 8 | GND | PWR_AGND | PWR_AGND |
| 9, 10 | OUT | PWR_N19_SOURCE | PWR_N12_SOURCE |

The manufacturer's top-view drawing gives the DD pin numbers on page 2. Pages 10–11 specify the connections for unused current monitors and ILIM and the input bypass requirement. The input and exposed pad share one net. [Analog Devices LT3090 Rev. A](https://www.analog.com/media/en/technical-documentation/data-sheets/3090fa.pdf)

The native E14 and P03 netlists preserve component values, footprints and every other component's pad nets. Both standalone schematics pass KiCad 10.0.8 ERC using the captured P03 capacitor footprint for C32 and C33. The full assembled hierarchy retains 1,086 components and 3,420 numbered pads. Twenty pads change nets, ten on each regulator. Its ERC reports the same two warnings on N_U19 and N_U24 pin 4 as the original hierarchy and zero errors. [E14 pin check](e14-pins.json) · [P03 pin check](p03-pins.json) · [Assembly pin check](combined-pins.json) · [KiCad netlist](netlist.xml) · [Assembly ERC](erc.json) · [Original ERC](parent-erc.json)

Open `power_protection.kicad_pro` for the corrected schematic hierarchy. To reproduce the connectivity comparison, export the previous hierarchy and this hierarchy with `kicad-cli sch export netlist --format kicadxml`. Then run `python verify_lt3090.py --assembled BEFORE.xml AFTER.xml`. Omit `--assembled` for the E14 and P03 standalone projects. This stage supplies schematic inputs for the physical correction.
