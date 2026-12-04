# Guard and Kelvin return refill study

Both guard pours connect to P_U7 OUT. The front and back guards each cover the full projected 0.48 mm contour around SET. Inside the rear thermal reserve, 14 output transfers connect to 47.998 mm² of copper. Disconnecting the three Kelvin traces at the connector isolates each source on its own land. The native connectivity partitions and contour measurements are recorded alongside the board patch.

This study remains unselected. Refill disconnects E_J3 pin 5 from the other four PWR_N12 lands and raises the connectivity count from 318 to 319. Existing traces lose 109.87 mm of adjacent ground reference in the 38–99 by 149–183 mm window. The longest single loss is 10.72 mm on PWR_N19_OV_OK. All six controller return contact pairs retain a 2 mm path. The candidate needs a continuous negative output connection and repaired reference coverage.

Apply guard-refill.patch from the repository root to the paired-disconnect board identified by the parent SHA-256 in patch.json. The forward and reverse application reproduced the exact board bytes.

The private project used to generate this recorded fill inherited a 0 mm board minimum and five ignored defaults. All its zones specify a local clearance of at least 0.20 mm. The measurements above describe this saved geometry. The committed 652 project specifies a 0.20 mm board minimum and has zero ignored rule severities.
