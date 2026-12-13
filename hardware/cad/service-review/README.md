# AFX-1000 · S02 and P02 engineering review

[Signal S02](signal/signal_main.kicad_pro) · [Power P02](power/power_protection.kicad_pro) · [Offline board locator](bench.html) · [Construction assumptions](../power_completion/kelvin-01/construction.md)

**Hold fabrication and power-up.** These editable KiCad 10 candidates retain the 8-layer signal and 10-layer power architecture. The earlier [signal](../signal_completion/codec-support-01/README.md) and [power](../power_completion/kelvin-01/README.md) layouts remain comparison points. Their plots, estimates and assembly studies refer to those revisions.

## Reading the boards

S02 has 44 service markings and P02 has 40, plus board identification and revision on each. These identify the J, TP, F and S references, including probe pads, cable landings, switch, fuse and programming header. Two rear labels use J1003 and J1005 for D_J1003 and D_J1005. Other references are on the fabrication layers or in the locator. The labels are static PCB text. Recheck them after moving, reannotating or changing parts.

| Silkscreen with mask and board outline | Front | Rear as viewed from below |
|---|---|---|
| Signal | [24 markings](signal/F.svg) | [21 markings](signal/B.svg) |
| Power | [30 markings](power/F.svg) | [11 markings](power/B.svg) |

The 0.85 mm service text uses 0.15 mm strokes. The closest added stroke to a checked pad, hole or same-side courtyard measures 0.385 mm on S02 and 0.393 mm on P02. Confirm final process tolerances and readability with populated mating plugs. No print clearance setting was relaxed. The two outdated drawing notes now identify the outstanding review work.

Open the offline locator in a browser. Search by value, reference or net and select a pin to highlight connected components. Try A_J203 pin 2 and N_U24 pin 4. Rear views mirror X. The pin view uses simplified shapes and is unsuitable for deriving land dimensions or harness orientation.

## S02 · Return paths

Four new 0.60 mm ground vias with 0.30 mm drills land in the saved In1, In4 and In6 LINK_AGND pours. The serial traces retain their original routes. The [geometry check](signal/verification.json) compares 10,421 existing track and via records, 477 placements, 1,631 assigned pads and 425 physical groups. It checks both digital 5 V pours against the parent with a 0.00001 mm² symmetric difference tolerance.

| Signal via location in board coordinates (mm) | Before (mm) | S02 (mm) |
|---|---:|---:|
| BCLK at 161.250, 65.525 | 2.36 | 0.85 |
| ADC data at 186.895, 86.475 | 3.62 | 1.81 |
| SCL at 213.200, 87.200 | 5.56 | 3.81 |
| SDA at 213.500, 88.700 | 4.68 | 2.92 |
| SDA at 242.500, 69.400 | 1.69 | 0.90 |

The table measures center distance to the nearest ground via or drilled ground pad. One stitch serves both SCL and SDA. These distances do not measure loop inductance or guarantee a timing margin. The longest remaining SDA example is 6.42 mm at (254.1, 84.6). The SDMMC clock transition still measures 3.14 mm. No screened serial net gained length or additional centerline outside projected ground.

**Priority before routing the ESS package** — establish the actual edge rates, stack dielectrics, source and receiver models and which headers will be populated. The existing 165.40 mm of BCLK copper includes branches. Evaluate the header stubs and receiver waveform before accepting this placement. Check timing against both receivers, I²C rise time with all loads and converter noise with LED and SD activity. Retain the codec reservation until the approved land and stencil dimensions arrive.

## P02 · Power references

Power routing and part positions are retained. The [verification](power/verification.json) compares 25,139 existing track and via records, 1,101 footprints, 3,481 assigned pads and 734 physical groups. The LT3045 sense route remains separate from the feed by at least 0.2109 mm before P_C254. The two ISO7721FDR ERC warnings are visible and require review.

| Isolator | Pin 4 reference | Controller bypass across pins 1 and 4 | Host bypass across pins 8 and 5 |
|---|---|---|---|
| N_U19 | PWR_N19_SOURCE | N_C13 | N_C39 |
| N_U24 | PWR_N12_SOURCE | N_C40 | N_C55 |

Each listed capacitor is 100 nF. Pin 5 is PWR_AGND on both devices. Verify local supply limits, startup and partial-power states, transients and test instrument isolation against the circuit and component data. A grounded probe clip on pin 4 could short a negative supply to ground. The check establishes net assignments only.

**Priority before ordering** — get the actual layer construction, finished thickness range, minimum copper and hole plating. The [parent supply study](../power_completion/kelvin-01/resistance.json) estimates 0.754 mΩ on the local analog path at 85 °C with heavy copper and 1.712 mΩ with the thinner option against a 1 mΩ target. Recalculate with guaranteed minima. Qualify the links and returns with four-wire measurements. Resolve the [thermal contact study](../power_completion/kelvin-01/contact-options.svg), especially P_U22 and P_U101. Confirm the final connector selections and housing geometry. These revisions do not update the selected housing.

## Evidence and repeatability

- [Signal refill](signal/drc.json), [reload](signal/reload.json) and [ERC](signal/erc.json). The missing A_U201 is the single parity warning. [1,670 drill hits](signal/drill-export.json), [apertures](signal/openings.json) and [21 thermal land contacts](signal/lands.json) requiring process review.
- [Power refill](power/drc.json), [reload](power/reload.json) and [ERC](power/erc.json). [3,458 drill hits](power/drill-export.json), [apertures](power/openings.json) and [lands](power/lands.json).
- [Board profiles](pair.json) and [22 main washer locations](mounts.json). The 1.60 mm board gap and main washer screen do not establish installed fit. N_H102 retains only 0.01151 mm beyond the 2.40 mm envelope. Check actual hardware tolerances. Sensor mounts D_H2 and D_H5 require separate review.

Run the portable saved-report checks with Python 3.10 or later. Native geometry checks require KiCad 10 Python bindings, Shapely 2 and the comparison projects. Use a working copy for edits. Refresh native reports, paired checks and [drill and mask checks](../../fabrication/staging/two-board-via-assembly-review-01/README.md) first. Review changes before replacing the manifest.

~~~sh
python test_service.py
python check.py signal
python check.py power
python bench.py
for board in signal/*.kicad_pcb power/*.kicad_pcb
do
  kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity "$board"
  kicad-cli sch erc --severity-all "${board%.kicad_pcb}.kicad_sch"
done
~~~
