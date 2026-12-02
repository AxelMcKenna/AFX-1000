# Signal-layer return vias

Ground stitching near seven digital signal vias shortens the nearest plated connection between their reference planes. Each new via contacts ground on In1.Cu, In4.Cu and In6.Cu. Distances include ground vias and plated ground pads that contact both reference planes. [Ground contacts](return-vias.json) · [Reference copper](reference-review.json)

| Signal | Via position (mm) | Previous bond distance (mm) | New bond distance (mm) |
| --- | --- | ---: | ---: |
| D__LED_MOSI | 239.00, 68.60 | 6.98 | 1.91 |
| /D_PROCESSOR/SDMMC_CMD | 206.70, 77.30 | 4.15 | 0.83 |
| /D_PROCESSOR/DAC_DATA_SRC | 203.30, 65.20 | 3.24 | 2.12 |
| /D_PROCESSOR/SDMMC_D2 | 199.08, 78.60 | 2.67 | 0.83 |
| /D_PROCESSOR/SDMMC_D0 | 204.16, 79.90 | 3.76 | 1.97 |
| LINK_DAC_DATA | 207.86, 61.69 | 1.94 | 0.96 |
| LINK_DAC_DATA | 171.04, 80.55 | 1.91 | 1.02 |

KiCad reproduced the saved fills and all named pad groups. Thirteen LED channels and SERIAL_0 remain open. Geometry DRC and schematic ERC report zero violations. The ES9292QPRO footprint at A_U201 remains missing. Paired placement uses power revision 536. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
