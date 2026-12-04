# Protected output plate transfers

Four supplementary 0.60/0.30 mm plated vias join the back and In3 output plates. The four locations are (33.75, 127.75), (35.25, 129.00), (32.00, 127.75) and (44.25, 127.75) mm. Each is inside both the native back and In3 output copper. The MOSFET drain to E_J3 pin 1 measures **1.820 mΩ** at 85 °C, 70 µm copper and 0.05 mm mesh, down from 2.323 mΩ on the parent trial.

The ground screen uses revision 640 copper and a 0.55 mm circular void at every new site. The four voids remove no modeled ground area beneath the checked adjacent signal tracks. No originally connected ground component divides at tested copper widths of 0, 0.25, 0.50 or 1.00 mm. Those geometric checks cover In1, In4, In5 and In6 ground where the new holes enter an existing fill.

A nine-via trial measured 1.815 mΩ and clipped 0.00334 mm² of In1 reference copper beneath the positive clamp sense-limit trace. A five-via trial measured 1.819 mΩ and separated a small region in the 1.00 mm copper-width check. Removing one site produced the four-via layout and retained almost all of the resistance reduction.

Apply the parent `complete-positive-feed.patch` to revision 638, then apply `guarded-transfers.patch`. The incremental patch reconstructs the recorded board hash and reverses to the parent trial. The electrical result and reference estimate precede a complete native refill of this four-via alternative. The output leg alone remains above the complete 1 mΩ bipolar copper allowance.
