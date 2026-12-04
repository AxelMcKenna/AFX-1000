# Driver and regulator whole-board refill

Apply full-refill.patch after the adjacent driver-and-feeds.patch to reproduce the 533-zone native fill. The saved board SHA-256 is 440a27797cedf8602751eb1ae8d90000e31defb3aed6a163b6aa77faef21eb67. Forward and reverse replay reproduced the original bytes.

KiCad counted 293 opens before and after refill. All 3,481 electrical pad identifiers and their connected groups matched. The three series copper paths from the regulator to the fixed positive output connector model at 0.24236, 0.07864 and 0.19006 mΩ at the 0.075 mm mesh, giving 0.51106 mΩ at the reference construction. This calculation uses 70 µm copper, a 25 µm via wall and 85 °C copper. The finite-difference spreader calculation gives 20.55 K/W between the exposed pad and an isothermal back copper patch, equivalent to 2.52 °C at 0.12245 W. Package and enclosure thermal resistances remain unmeasured.

These results characterize this staged board. The adjacent construction study records mesh and material sensitivity on the earlier drain-transfer layout. The driver’s local timing and enable connections are still being developed.
