# Local +19 V SET connections

P_R23 pin 2 connects directly to LT3080 P_U7 pin 4 in 2.134 mm on the front with no via. The shared op-amp drives P_R23 pin 1 over 42.833 mm, including two transfers. The original 6.8 kΩ resistor remains between that driven conductor and the SET pin.

The local SET capacitor P_C35 joins the same pin through three original outer-layer tracks totaling 5.427 mm and the original through via. The nearest foreign fixed copper to these restored features measures 0.239 mm. KiCad confirms the resistor, capacitor and regulator SET pin share one physical group. The stage has 354 unrefilled opens.

The patch applies to the thirteen-join board in the parent directory. Full zone clearance, independent feedback sense, load-negative Kelvin routing, both regulator return paths and the revised output field remain under evaluation.
