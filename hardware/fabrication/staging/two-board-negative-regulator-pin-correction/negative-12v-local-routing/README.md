# Negative 12 V regulator local routing

The corrected LT3090 P_U11 now reaches its local input and output capacitors, analog ground, enable feeder and SET network. KiCad reopened the saved board at 225 missing connections, down from 230, with all five intended physical joins and no other pad-group changes. Twenty-three traces and three vias were added. [Editable KiCad project](power_protection.kicad_pro) · [Copper changes](copper-delta.json) · [Pad groups](routed-partitions.json) · [Local topology](routed-topology.json)

Pins 9 and 10 connect to the existing output via through 3.61 mm of 0.45 mm front copper, then to bulk capacitor C57. The estimated pin-9-to-capacitor drop at the project's 156.23 mA load bound is 0.757 mV in the nominal process case and 0.976 mV under the mixed-process assumptions at 85 °C. These estimates cover foil and barrel resistance. The SHDN route from pin 6 to its existing feeder is 5.65 mm long and stays on F.Cu. That feeder still requires a connection to the digital regulator output. [Output path and assumptions](output-path.json)

The closest foreign copper to the new conductors measures 0.204882 mm. The new drilled holes clear the four mask and paste layers by at least 0.135196 mm in the native geometry. Whole-board refill, DRC and manufacturing-film checks remain part of the cumulative board qualification. [Exact KiCad geometry](routed-clearance.json)

The earlier P03 thermal model allocates up to 0.721 W to U11. Its original spreader and via field differ from this assembled board, which has one raw-input through-via within 6 mm of the exposed pad. Junction temperature, bypass capacitance at bias and downstream load delivery remain unqualified.
