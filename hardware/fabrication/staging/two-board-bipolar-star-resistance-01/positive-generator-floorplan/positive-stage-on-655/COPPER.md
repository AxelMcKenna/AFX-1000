# Clamp supply clearance on power revision 655

The positive 19 V placement and the selected clamp LED protection supply initially shared copper at one point. The two crossing traces were P19_SET and CLAMP_LED_SUPPLY on In5.Cu. The corrected design connects the same clamp route endpoints at (218.82, 138.51) and (221.30, 152.25) mm using the previously routed detour. The protection supply keeps both receiving branches and its local resistor placement.

The closest foreign-net spacing between the edited KiCad tracks, vias and pads is 0.2196 mm, measured between the negative translator via and two positive-stage tracks on In4.Cu and In5.Cu. The clearance requirement is 0.20 mm. [Copper polygons](cross-clearance.json) · [Independent segment and via comparison](track-pairs.json)

The authored board patch applies directly to [power revision 655](../../../two-board-fan-watchdog-overvoltage-655/power_protection.kicad_pcb). Applying it forward and backward reproduces both KiCad files byte for byte. The stage retains the long regulator SET connection. This geometry check covers the changed copper and precedes the whole-board refill, DRC, electrical and thermal checks. [Board patch](positive-stage-before-refill.patch) · [File hashes](before-refill-patch.json)
