# P03 digital and negative rail monitor routing trial

On power revision 638, the bottom-layer −12 V monitor trace runs past three open receiver pins on P_U25. This trial replaces its five-segment divider branch, connects the digital 5 V monitor to pin 1, and connects the −19 V monitor to pin 7. KiCad 10.0.8 reports 281 opens with the inherited fills, down from 283. Every numbered, net-assigned physical pad retains its previous connections except for the two intended group joins. The replacement −12 V route still connects P_R314, P_R315 and pin 8. [Parent board](../two-board-n12-output-capacitor-638/README.md) · [Pad groups and coordinates](preflight.json)

The three routes use 0.21 mm tracks and six 0.60/0.30 mm through vias. The closest new drill edge is 0.3638 mm from a plotted mask or paste opening on the parent board. A geometric screen projects zero ground loss above 0.0001 mm² beneath any retained adjacent trace. The patch also adds local ground zones on In1 and In6. Fresh zone fill, DRC with schematic parity, and manufacturing checks must be evaluated on the saved, refilled trial before selection. [Geometry and film measurements](preflight.json)

To reconstruct the unfilled trial in a separate checkout containing revision 638, run the command below from the repository root. A test application reproduced the recorded SHA-256 byte for byte.

```sh
git apply hardware/fabrication/staging/p03-monitor-input-trials-01/digital-and-negative-19-monitor.patch
```
