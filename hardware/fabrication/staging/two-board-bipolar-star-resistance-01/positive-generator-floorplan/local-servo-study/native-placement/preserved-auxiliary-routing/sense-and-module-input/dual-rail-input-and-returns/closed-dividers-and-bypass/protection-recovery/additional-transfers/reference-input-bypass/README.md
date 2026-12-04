# REF5025E input bypass

P_C30 moves to (93, 152) mm on the back face. Its positive terminal reaches P_U4 VIN through 3.176 mm of copper and one new 0.60/0.30 mm through via. Its ground terminal reaches P_U4 ground through 5.013 mm of copper, including a 1.381 mm new link to the existing reference-return via. The loop projects to 4.921 mm² when closed through the device and capacitor terminal centers. The layout removes the old link from the capacitor to a separate ground via.

Native reload finds P_C30 pin 1, P_U4 VIN and P_U4 EN together. The ground terminals connect, and every new track has connected ends. The pre-refill count drops from 292 to 291. The REF5025 supply connection to the wider digital 5 V distribution, the next full refill and the updated Kelvin isolation check remain pending.

Apply reference-bypass.patch after the transfer-recovery.patch in the parent directory. Its forward and reverse hashes are recorded in patch.json.
