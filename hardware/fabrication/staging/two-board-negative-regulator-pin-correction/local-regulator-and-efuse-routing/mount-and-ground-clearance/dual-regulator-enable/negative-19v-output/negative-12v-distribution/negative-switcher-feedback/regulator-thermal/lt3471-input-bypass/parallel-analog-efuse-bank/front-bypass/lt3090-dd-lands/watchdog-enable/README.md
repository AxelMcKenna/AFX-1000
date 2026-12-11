# Fan watchdog enable connection

The 47 kΩ pull-up F_R7 now sits near its watchdog controller at (55.0, 174.825) mm on the back of the board. It connects the TPS3431 enable pin to the local 3.3 V supply. The timing capacitor F_C7 retains its original placement. Its via moves to clear the enable pin. The obsolete supply branch at the old resistor site has been removed.

KiCad verified the intended F_U4 pin 3 to F_R7 pin 2 connection and preserved all other pad groups. The layout has 208 open connections and inherits the component-side LT3471 bypass and the Analog Devices DD-10 footprint on both negative regulators. Full-board verification and manufacturing checks on this exact revision are pending. [Editable project](power_protection.kicad_pro) · [Native pad groups](as-routed-partitions.json) · [Parent regulator footprints](../README.md)
