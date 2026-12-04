# LED_17 routing trial against signal revision 127

The proposed 110.751 mm connection runs from D_U3001 pin 22 to D_J3002 pin 7. Its first via conflicts with the CONTROL_11 via at (202.1, 62.5) mm and the two tracks attached to it. CONTROL_11 connects D_U2001 pin 5 to D_J2001. Signal revision 127 retains both the control connection and the LED_17 open. The trial stores proposed coordinates independently of that board. [Route coordinates](route.json) · [Measured clearances](review.json)

The trial uses 0.20 mm traces and five 0.60 mm through vias with 0.30 mm drills. A 43.129 mm front-layer section follows the existing In1.Cu ground around the board's recessed outline. The full trace width has adjacent ground on all six runs after excluding the destination land clearance and signal-via clearances. The nearest board edge is 1.377 mm from the proposed copper. The review found no trace or via keepout intersections. It found the three CONTROL_11 objects above and no other foreign pad, via or track inside the 0.20 mm clearance.

A proposed ground stitch at (206.168895, 52.406950) mm has 0.257 mm clearance to existing foreign copper. Its land fits within existing In1.Cu and In6.Cu ground. It would bring the nearest ground connections at two transfers from 4.804 and 7.050 mm to 1.324 and 3.508 mm respectively. The maximum distance across all five transfers would then be 3.694 mm.

The proposed signal vias overlap 0.848 mm² of existing In2.Cu digital supply fill before their antipads are refilled. Restoring CONTROL_11 is necessary before checking the complete board with a native refill, clearance and parity checks, current distribution, ground coverage on retained signals, and drill, mask and paste exports.

To reproduce the geometry measurements from the repository root, use Python with KiCad 10 bindings and Shapely 2.

```sh
trial=hardware/cad/signal_completion/led17-routing-trial-01
board=hardware/cad/signal_completion/native-routes-127/signal_main.kicad_pcb
PYTHONPATH=. python "$trial/review.py" "$board" /tmp/afx-led17-review.json
cmp "$trial/review.json" /tmp/afx-led17-review.json
```

## Rejected control reroute

A 16.529 mm backside route can join CONTROL_11 to its header-side trace while maintaining the LED_17 route. The resulting four-net proposal replaces 32 existing items and reroutes CONTROL_09 and CONTROL_10. The proposed nets clear each other. The proposed CONTROL_09 via at (198.5, 65.5) mm would overlap D_U3001's grounded exposed pad 33 on F.Cu by 0.28263 mm². This prevents using that ground via for a signal. The editable active board retains its original thermal connection. [Control routing coordinates](control-recovery-rejected.json) · [Measured conflict](control-conflict.json)

Run the same board check with `review_control_recovery.py` and compare its output to `control-conflict.json` to reproduce the interference.
