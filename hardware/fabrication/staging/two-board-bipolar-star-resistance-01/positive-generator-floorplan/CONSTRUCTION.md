# Finished copper and barrel sensitivity

The integrated eight-layer carrier specifies a **nominal 1.6 mm board thickness**. Its native board file has no explicit foil or dielectric stack. The carrier’s drill review identifies 0.30 mm nominal via tools and requires supplier confirmation of finished-hole tolerances, registration and tenting. The star-path reference model uses 70 µm foil, a 25 µm wall, a 1.6 mm span between the two end layers and 85 °C throughout. These values describe an electrical calculation. An accepted manufacturing tolerance envelope for this carrier is still missing. [Carrier drill review](../../two-board-via-assembly-review-01/README.md) · [Star-model assumptions](../README.md)

The historical **six-layer** E28 candidate requests 70–90 µm finished foil, 25–35 µm wall, a 1.5–1.7 mm laminate, maximum sheet/barrel resistivities of 1.8/2.0 × 10⁻⁸ Ω·m at 20 °C and a maximum temperature coefficient of 0.0041/°C. Its manufacturing and conductivity acceptance flags are false. A separate historical eight-layer proposal used 80 µm on F, In1, In2, In5, In6 and B and 35 µm on In3 and In4. Its construction record explicitly declines to inherit the older electrical bounds. Both are separate layouts. [Six-layer predecessor](../../../../electronics/rail_disconnect/revision28/stackup.json) · [Eight-layer construction proposal](../../../../electronics/rail_disconnect/revision28/generated/low-power-run-work/generated/eight-layer-stage/construction.json)

## Totals at 85 °C and 0.075 mm mesh

| Conditional construction | Auxiliary-branch PCB | Drain-transfer PCB |
| --- | ---: | ---: |
| Reference, 70 µm foil and 25 µm wall | 0.95136 mΩ | 0.50973 mΩ |
| Only foil reduced to 63 µm | 1.02999 mΩ | 0.55136 mΩ |
| Only wall reduced to 20 µm | 1.00703 mΩ | 0.54071 mΩ |
| 63 µm foil and 20 µm wall | 1.08895 mΩ | 0.58408 mΩ |
| Uniform 70 µm foil with historical material maxima, 25 µm wall and 1.7 mm span | 1.06896 mΩ | 0.57315 mΩ |
| Historical mixed 80/35 µm geometry at reference resistivity and 25 µm wall | 0.87691 mΩ | 0.47832 mΩ |
| Mixed 70/31.5 µm foil, 20 µm wall, smaller effective diameter, upper material resistivities and 1.7 mm span | 1.19463 mΩ | 0.65012 mΩ |

The 63 µm and 20 µm cases perturb foil and plating independently using the reference copper resistivity of 1.724 × 10⁻⁸ Ω·m at 20 °C and coefficient 0.00393/°C. The uniform 70 µm historical-material case uses a barrel mean diameter equal to the nominal tool diameter less one wall thickness. The combined mixed-foil stress case additionally reduces the assumed tool diameter by 25 µm and scales the historical centroid spacings to a total of 1.7 mm. These are conditional parameter choices. The numerical mesh holds the native XY copper geometry fixed and excludes etch loss, package terminals, solder, harness and mating contacts. Supplier limits on foil, wall, tool/finished-hole diameter, centroid spacings, registration and actual material properties are still needed for a manufacturing bound. [Auxiliary-branch inputs and per-leg results](native-auxiliary-branches/process-corners.json) · [Drain-transfer inputs and per-leg results](native-drain-transfers/process-corners.json)

Run the following from the repository root with its KiCad Python environment. Pass the exact reconstructed board identified by the corresponding report hash.

```sh
floorplan=hardware/fabrication/staging/two-board-bipolar-star-resistance-01/positive-generator-floorplan
python "$floorplan/screen_construction.py" "$board" /tmp/positive-process.json --mesh .075
python "$floorplan/screen_construction.py" "$board" /tmp/positive-process.json \
  --mesh .05 .04 --case carrier_reference historic_material_maxima_uniform_70um conditional_mixed_process_stress
```
