# C46-M1 relay temperature and hot restart

**Keep the 82 Ω R541 and hold fabrication and powered use.** The 3 V K3 gain relay needs extra drive to close when hot. A larger resistor reduces heating but leaves less margin for restarting. The calculations below support the present choice for evaluation. There are no measured winding temperatures, physical contact results or fault temperatures yet.

[Probe locations](thermal.svg) · [Resistor comparison](ballast.csv) · [Steady temperatures](soak.csv) · [Blank thermal sheet](thermal.csv) · [Review status](README.md)

## Why retain 82 Ω?

At an assumed 85 °C winding temperature, the low-resistance K3 winding is 202.18 Ω. The estimated pickup voltage is 3.182 V. Use the upper limit of the resistor for pickup and the lower limit for peak coil power. The two maxima occur under different conditions.

| Nominal resistance | Pickup margin at 4.75 V | Maximum coil power | Resistor power with K3 shorted |
| ---: | ---: | ---: | ---: |
| **82 Ω** | **178 mV** | **78.4 mW** | **343 mW** |
| 86.6 Ω | 123 mV | 75.3 mW | 325 mW |
| 91 Ω | 73 mV | 72.6 mW | 309 mW |
| 100 Ω | −25 mV | 67.5 mW | 281 mW |

[The calculation](../c46_heat.py) uses 4.75 V across the whole winding and resistor as a sensitivity case, 5.25 V for stress, ±2% ballast and 180 Ω ±10% at 23 °C with 0.4%/°C drift. At the lower [routed DC result](current.csv) of 4.807 V the fixed-load margin is 218 mV. The [coupled study](hot.csv) allows the load current to fall as the coil heats. Its minimum is 223 mV. All three use a constant pickup current approximation. Check actual drop through contact transfer and repeat after reflow.

The 50 mW figure in the [TE IM catalogue, pp. 2–5](https://www.farnell.com/datasheets/2239850.pdf) describes nominal power. The 3.962 V upper estimate is 1.32 times the nominal voltage. The 50 mW curve for unloaded contacts suggests room at moderate ambient, but TE flags IM21GR for an application check. Confirm the exact 2-1462039-6 lot, contact current, continuous duty and switching conditions. The 4 V diagnostic ceiling in the checker does not establish a continuous rating.

In [24 steady cases](soak.csv), iterating winding resistance and heat at the catalogue's 150 K/W boundary gives a maximum self-rise of 11.23 °C. At 70 °C local air the highest estimate is 80.54 °C. These scenarios cover local air at 23, 50 and 70 °C, both supply endpoints and both resistance endpoints. Contact heat, nearby parts, enclosure gradients, actual mounting and thermal lag are excluded. Do not extend this estimate to K1. [Omron, pp. 1, 2 and 4](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) lists 70 °C maximum ambient for the H1 and warns about long continuous energisation. Check low-level contact reliability on both channels after a long set.

## Faults the power monitor can miss

| Single fault | Upper estimate at 5.25 V | Consequence |
| --- | --- | --- |
| K3 winding short | R541 dissipates 343 mW, insert draws up to 129.37 mA | Overlaps the 118.5–131.5 mA trip window. Shutdown is uncertain. |
| R541 bypassed | Cold K3 dissipates 187 mW, insert draws up to 99.73 mA | Below the minimum trip level. Screen for bridges before assembly and after reflow. |
| Open winding or resistor | No K3 current | Command and contact state may disagree. Verify the gain change on each channel. |

These estimates include the full 25.5 mA non-coil budget and cold K1. Use the specified **Vishay CRCW120682R0FKEAHP**. [Vishay document 20043, pp. 1 and 3](https://www.vishay.com/docs/20043/crcwhpe3.pdf) ties the 0.75 W rating at 70 °C to installed thermal resistance ≤110 K/W and limits film temperature to 155 °C. For example, 343 mW at 110 K/W would add 37.7 °C. Thermal resistance on this PCB is unknown. The 105 °C terminal check below is a conservative review point from the terminal rating table. It cannot establish film temperature or the safety of adjacent components or plastic.

R541 uses the KiCad 1206 lands, 1.125 × 1.75 mm with a 1.80 mm gap. Vishay suggests 1.05 × 1.80 mm with a 1.50 mm gap for reflow. Confirm joint wetting, paste and heat spreading on the actual footprint. A separate qualification coupon with matching copper, stack and airflow can reproduce the resistor loss without damaging the relay. Never bridge live parts or rely on the supply monitor to interrupt these faults. Check the installed value over temperature and life. The ±6% row in [ballast.csv](ballast.csv) illustrates sensitivity to drift outside the ±2% operating screen.

## Check one serial after independent fixture clearance

![Component-side winding, resistor and supply probe coordinates](thermal.svg)

1. Retain the [five unit records](CURRENT.md#record-one-unit). Add a copy of [thermal.csv](thermal.csv) in the same directory. Record actual K1 and K3 identity and lot with the source readings. Before installation, let both loose parts equilibrate near 23 °C. Use isolated four-wire resistance readings with negligible self-heating. Include the entire temperature uncertainty within 22–24 °C.
2. Use the operating sheet for simultaneous steady measurements. K1 uses its measured winding resistance with cooling and drift included. K3 uses the voltage across pins 1 and 8 divided by current through R541. Measure R541 voltage from pad 1 to pad 2. Use the effective resistance at temperature with uncertainty, including meter and temperature error. Never connect an ohmmeter to powered circuitry. Verify discharge before touching connections.
3. For each relay record the highest nearby air temperature while energised and the shortest completed closed-case soak in minutes across the hot operating conditions. Require at least two hours and evidence of stable temperatures under worst expected loads. Stop a test if temperatures approach part or enclosure limits. On the K3 row also record the hotter R541 terminal. Keep both K1 terminal fields as `na`. Preserve raw traces and sensor positions in the evidence reference.
4. In [pickup.csv](../c44/pickup.csv) record actual winding temperature at hot pickup. Put the absolute uncertainty of that temperature in `pickup_temp_error_C` on the matching thermal row. Include cooling during release and early restart. Do not force a higher temperature to meet a calculation. Review uncertainty, achievable duty and cooling if the measured range falls short.

```sh
python3 c46/bench.py --test
python3 c46/bench.py --thermal /path/to/one-serial
```

The [offline checker](thermal.py) includes all five earlier checks. It estimates average copper temperature using the measured resistance ratio and a sensitivity range of 0.00385–0.00400 per °C at 23 °C. It evaluates all uncertainty endpoints using the same coefficient for both readings. Verify conductor material and coefficient before relying on the estimate.

```text
T = 23 + ((R / Rref) × (1 + α × (Tref − 23)) − 1) / α
```

A negative `pickup_test_coverage_C` means the lower end of the tested pickup temperature falls short of the largest estimated winding temperature. The checker flags excursions beyond the 0–85 °C winding study, local air over 70 °C for K1 or 85 °C for K3, and R541 terminal temperatures over 105 °C. Exit 0 covers these records only, 1 indicates flags and 2 indicates invalid records or a failed prerequisite. Contact movement, bounce, release timing, fault heat, absolute drive limits and audio performance still need independent review.
