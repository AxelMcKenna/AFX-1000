# Right ADC buffer routing trial

This editable layout connects A_U103 pin 6 to A_R117 pin 1. It is a development checkpoint for improving channel separation. The [subsequent signal layout](../native-routes-109/README.md) increases the separation between ADC channels.

The 0.20 mm trace runs 41.52 mm and changes layers through four 0.60 mm vias with 0.30 mm drills. A_C117 rotates 90° and moves 1.00 mm on the back face. Its closest modeled body is A_R115 at 0.80 mm. The input resistor and amplifier feedback trace retain their original positions. [Route coordinates](routing.json) · [Placement measurements](placement.json)

KiCad reproduced the saved fills and confirmed that the intended pad groups joined. The layout has 20 open connections, zero geometry violations and zero ERC findings. The missing ES9292QPRO footprint at A_U201 remains a schematic-parity finding. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)

The closest parallel run to the left ADC input is 3.05 mm on In5.Cu with 0.207 mm copper separation. Three other parallel sections lie near control signals. Channel crosstalk and analog performance still require qualification. [Trace spacing](adjacency.json)

Reference copper covers the buffer trace outside its via clearances. The plane comparison records the local loss and gain of copper on each reference layer. [Return paths](return-paths.json) · [LED supply comparison](supply-comparison.json) · [Mask and paste clearances](via-openings.json)
