# P03 rail monitor input routing trials

## Three monitor inputs

The three-input trial connects P_U25 pins 1, 2 and 7 to the digital 5 V, analog 5 V and −19 V dividers. It reroutes two existing branches, the −12 V monitor and its negative bias network. KiCad reports 280 opens with the inherited fills, down from 283, with all three physical pad-group joins verified. The eight new drill holes clear the parent mask and paste by at least 0.23 mm. The route geometry preserves ground beneath retained neighboring traces in the projection screen. The corrected-footprint board and its native refill are documented below. [Three-input preflight](three-input-preflight.json) · [Three-input patch](three-monitor-inputs.patch)

## LTC2910 footprint and trace entries

The three-input patch retains the original P_U25 lands. An additional patch applies Analog Devices' GN16 recommended PCB pattern to the board and library and updates the schematic assignment. The original 1.65 mm lands exceeded the drawing's 1.270 mm maximum. The new rectangular lands measure 1.22 × 0.40 mm at 0.635 mm pitch with a 4.03 mm inner gap and 6.47 mm outer span. Both land-row spans meet the drawing. The nearest back-side courtyard is 0.160 mm away. [ADI GN16 drawing, page 15](https://www.analog.com/media/en/technical-documentation/data-sheets/2910fc.pdf#page=15) · [Measured dimensions and source hash](gn16-review.json)

With the three new monitor entries centered, shortening the lands disconnected three previously routed pins (3, 10 and 15). The corrected board extends six existing entries and the three newly routed monitor inputs to their pad centers. All 15 connected pins now receive centered tracks. Pin 11 remains the schematic no-connect. KiCad preserves all 280 opens and all physical pad groups of the three-input trial. Each of the 16 plotted back-side mask and paste apertures is centered and measures 1.22 × 0.40 mm. Across 1,936 power-board vias, the exported films have zero drill intersections. [Electrical and manufacturing checks](gn16-review.json)

From a checkout containing the unchanged revision 638 board, apply the two patches in this order. It adds the GN16 footprint to the project library. With Python's KiCad bindings, [verify_gn16.py](verify_gn16.py) checks the trial's board, schematic and library hashes and physical pad groups.

```sh
git apply hardware/fabrication/staging/p03-monitor-input-trials-01/three-monitor-inputs.patch
git apply hardware/fabrication/staging/p03-monitor-input-trials-01/adi-gn16-after-three-inputs.patch
```

## Verified native refill

Apply the following patch after the two patches above to reconstruct the saved board. The independent KiCad 10.0.8 refill reproduced all 461 zone layers and the 280 remaining opens. Native DRC reported zero design-rule violations and zero schematic parity findings. ERC retained the two parent warnings for the GND1 pins on N_U19 and N_U24. [Native review](native-review.json) · [Saved fill patch](native-refill.patch)

```sh
git apply hardware/fabrication/staging/p03-monitor-input-trials-01/native-refill.patch
```

All 13 new or reworked trace sections have adjacent ground coverage outside their own transition antipads. Ground remains beneath every retained neighboring trace. The new ground copper joins two previously separate In1 regions. The merged region has 703 plated ground contacts. The power planes retained their copper, and all 24 global width checks and 912 local checks preserved their connections. All 2,142 exported drill holes matched the board's plated and unplated hole data, and all 1,936 vias cleared the plotted mask and paste openings. [Zone, width and manufacturing measurements](native-review.json)

## Two monitor inputs

On power revision 638, the bottom-layer −12 V monitor trace runs past three open receiver pins on P_U25. This trial replaces its five-segment divider branch, connects the digital 5 V monitor to pin 1, and connects the −19 V monitor to pin 7. KiCad 10.0.8 reports 281 opens with the inherited fills, down from 283. Every numbered, net-assigned physical pad retains its previous connections except for the two intended group joins. The replacement −12 V route still connects P_R314, P_R315 and pin 8. [Parent board](../two-board-n12-output-capacitor-638/README.md) · [Pad groups and coordinates](preflight.json)

The three routes use 0.21 mm tracks and six 0.60/0.30 mm through vias. The closest new drill edge is 0.3638 mm from a plotted mask or paste opening on the parent board. A geometric screen projects zero ground loss above 0.0001 mm² beneath any retained adjacent trace. The patch also adds local ground zones on In1 and In6. Fresh zone fill, DRC with schematic parity, and manufacturing checks must be evaluated on the saved, refilled trial before selection. [Geometry and film measurements](preflight.json)

To reconstruct the unfilled trial in a separate checkout containing revision 638, run the command below from the repository root. A test application reproduced the recorded SHA-256 byte for byte.

```sh
git apply hardware/fabrication/staging/p03-monitor-input-trials-01/digital-and-negative-19-monitor.patch
```

To check either reconstructed trial against its parent, use Python with the KiCad 10 `pcbnew` module and set `PYTHONPATH` to the repository root. Pass the matching manifest and both board files to [verify_preflight.py](verify_preflight.py). The verifier checks both file hashes, physical pad identities and the complete pad partition.
