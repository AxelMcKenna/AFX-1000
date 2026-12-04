# Positive stage on the disconnect-timer revision

The staged patch applies directly to the selected revision 651 power board, whose stored board hash starts with 048c3d9e. It integrates the local +19 V regulator and switch copper, retains all fourteen timer tracks and the relocated timer capacitor, and restores seven physical pad connections. Every previously connected pad group remains intact. The parent has 269 native opens. The corrected layout reloads with 262.

KiCad refilled 540 zones. DRC on that refill reported 262 unconnected items, zero schematic-parity findings and one zero-length 5 V segment crossing marker. The final edit removes only that segment. Its entire copper area is covered by the same-net via, and the reported foreign track lies 0.39998 mm away. The independent pad-group comparison and two-way patch replay use the final board. [Copper correction](fix.json) · [Physical pad groups](partitions.json) · [Replay hashes](direct-patch.json) · [Native board patch](positive-stage-on-651.patch)

This retains the carrier-spanning feedback branch on the original positive-stage floorplan. The later paired-regulator floorplan places the SET resistors locally and feeds the divider through an independent sense takeoff. [Local regulator study](../local-servo-study/native-placement/preserved-auxiliary-routing/sense-and-module-input/README.md)
