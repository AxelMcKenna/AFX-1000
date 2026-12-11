# Startup timer via edge clearance

The M_U7 timing via is now centered 0.840 mm from the routed board edge. Its 0.600 mm copper land leaves 0.540 mm edge clearance against the project’s 0.500 mm rule. M_R112 retains its placement. A 6.521 mm section of the 0.21 mm NBIAS_R_UV_OK trace on In5.Cu shifts inward by 0.245 mm to clear the timing via. The nearest foreign copper is 0.218045 mm away across the changed geometry. [Editable project](power_protection.kicad_pro) · [Native copper and board edge](clearance.json)

KiCad reopens at 234 missing connections with every physical pad group identical to the parent. Whole-board refill, film plots and final schematic-parity DRC are pending for this correction. [Native connectivity](native.json) · [Exact copper edits](delta.json) · [Parent findings](../full-drc.json)
