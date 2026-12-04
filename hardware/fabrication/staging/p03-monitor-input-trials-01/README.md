# P03 rail monitor input routing trials

## Three monitor inputs

The three-input trial connects P_U25 pins 1, 2 and 7 to the digital 5 V, analog 5 V and −19 V dividers. It reroutes two existing branches, the −12 V monitor and its negative bias network. KiCad reports 280 opens with the inherited fills, down from 283, with all three physical pad-group joins verified. The eight new drill holes clear the parent mask and paste by at least 0.23 mm. The route geometry preserves ground beneath retained neighboring traces in the projection screen. Independent native refill, DRC and post-refill manufacturing checks remain pending. [Three-input preflight](three-input-preflight.json) · [Three-input patch](three-monitor-inputs.patch)

## Two monitor inputs

On power revision 638, the bottom-layer −12 V monitor trace runs past three open receiver pins on P_U25. This trial replaces its five-segment divider branch, connects the digital 5 V monitor to pin 1, and connects the −19 V monitor to pin 7. KiCad 10.0.8 reports 281 opens with the inherited fills, down from 283. Every numbered, net-assigned physical pad retains its previous connections except for the two intended group joins. The replacement −12 V route still connects P_R314, P_R315 and pin 8. [Parent board](../two-board-n12-output-capacitor-638/README.md) · [Pad groups and coordinates](preflight.json)

The three routes use 0.21 mm tracks and six 0.60/0.30 mm through vias. The closest new drill edge is 0.3638 mm from a plotted mask or paste opening on the parent board. A geometric screen projects zero ground loss above 0.0001 mm² beneath any retained adjacent trace. The patch also adds local ground zones on In1 and In6. Fresh zone fill, DRC with schematic parity, and manufacturing checks must be evaluated on the saved, refilled trial before selection. [Geometry and film measurements](preflight.json)

To reconstruct the unfilled trial in a separate checkout containing revision 638, run the command below from the repository root. A test application reproduced the recorded SHA-256 byte for byte.

```sh
git apply hardware/fabrication/staging/p03-monitor-input-trials-01/digital-and-negative-19-monitor.patch
```

To check either reconstructed trial against its parent, use Python with the KiCad 10 `pcbnew` module and set `PYTHONPATH` to the repository root. Pass the matching manifest and both board files to [verify_preflight.py](verify_preflight.py). The verifier checks both file hashes, physical pad identities and the complete pad partition.
