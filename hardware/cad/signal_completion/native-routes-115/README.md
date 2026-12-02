# LED header 5 V distribution

Two 1.65 mm copper paths on the front and In3.Cu layers bridge the 5 V plane across the LED routing region. Three supply vias connect them to the plane. A ground via 1.62 mm from their shared transition connects the In1.Cu and In4.Cu references. The added supply traces retain ground coverage outside the supply lands and their terminal clearances. [Layout](layout.json) · [Ground return](reference-review.json) · [Supply reference coverage](rail-reference.json)

At 96 mA on each of the four LED headers, the worst modeled board drop falls from 8.24 to 5.23 mV on the 0.20 mm mesh and from 8.00 to 4.95 mV on the 0.15 mm mesh. The model assumes 18 µm copper at 20 °C. Connector drops and loaded hardware performance still need measurement. [Header-load model](supply-comparison.json)

KiCad reproduces the saved copper fills and all previously connected pad groups. The board has 16 open connections, zero geometry violations, and zero schematic ERC violations. The missing ES9292QPRO footprint at A_U201 remains the sole schematic-parity issue. The 1,238 through-via drills clear the plotted mask and paste openings by more than 0.10 mm. [Native connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
