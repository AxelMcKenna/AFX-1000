# A_U201 · ES9292QPRO footprint trial

**Engineering study only. Hold fabrication.** The ES9292QPRO pinout is known. The mechanical dimensions below come from a different part and need confirmation. Both S06 keepouts remain in place. No placement, routing, board library registration or BOM change has been applied to S06.

[Dimensioned study and 1:1 print sheet](ES9292QPRO-trial.pdf) · [KiCad trial footprint](Trial.pretty/ES9292QPRO_TRIAL_ONLY_UNVERIFIED.kicad_mod) · [Pin map and measurements](review.json) · [Unsent request for ESS](request.txt) · [ESS contacts](https://www.esstech.com/sales-offices/)

## Sources checked on 13 December 2026

- The [ESS CODEC page](https://www.esstech.com/products-overview/codecs/) links [ES9292PRO v0.1](https://www.esstech.com/wp-content/uploads/2026/08/ES9292_DS_v0.1.pdf). Pages 12–15 show the top view, numbering and connection of pad 49 to DGND. Page 179 calls for multiple ground vias. Page 183 identifies the 7 × 7 mm 48-QFN. The page 15 footnote refers to a dimensioned package drawing that I could not locate in this revision. The download matches the earlier repository audit, SHA-256 b55c7a68eb03752743d3e6adba73be71f4d5bb75fef9d5b11f1b004d12d4cb81.
- The [ESS media listing](https://www.esstech.com/wp-json/wp/v2/media?search=ES9292&per_page=100) returned the datasheet and a product photo.
- **Assumed for this trial only.** [ES9291 v0.3.1, Figure 46 on page 173](https://www.esstech.com/wp-content/uploads/2026/10/ES9291_DS_v0.3.1.pdf#page=173) shows VQFN (Y748), 0.50 mm pitch, 0.20–0.30 mm terminal width, 0.35–0.45 mm length and a 5.25–5.35 mm square exposed pad. That drawing applies to ES9291Q. ESS has yet to confirm equivalence for ES9292QPRO. SHA-256 673a87ad032c0fa7e0c0d2dc5e08e181d635bdf30c0b78dfcfe050c9067af180.

## Proposed geometry

All dimensions are in mm. The design uses 12 positions per edge. Pin 1 is at the upper left when viewed from the top. Open the .kicad_mod directly for inspection. Its BOM and placement file exclusions are reminders only. Copying a footprint into a layout can still put its copper in a fabrication plot.

| Feature | Trial value |
| --- | --- |
| Perimeter lands | 0.25 × 0.82 with 0.05 corner radius, inner edge 3.03 and outer edge 3.85 from center |
| Pad 49 | 5.30 square on LINK_AGND, shared with pin 29 |
| Solder mask | Same opening size as copper at zero board expansion |
| Stencil | Perimeter follows the lands. Sixteen 1.00 square windows on 1.36 pitch cover 57.0% of pad 49 |
| Thermal vias | Nine proposed board-level sites on 1.36 pitch with 0.30 drill and 0.65 copper diameter |
| Courtyard | 8.40 square |

The drill edges are nominally 0.105 mm from the nearest stencil window. All nine sites lie within the exposed mask opening. Assess filled, planarized and copper-capped vias with the assembler. The paste gaps alone cannot prevent solder wicking. The KiCad footprint omits holes so the board designer can set the via process after review.

## Verification

The isolated KiCad 10.0.8 test placed the footprint on a temporary two-layer board using S06 project defaults, one distinct test net per numbered pad, nine thermal vias and a back ground pour. Refill and DRC passed. The check reloaded the saved result and verified the nine connections to the back fill. The minimum nominal land gap is 0.25 mm.

The separate read-only S06 check compares the schematic export with the existing pin and net records. It found 41 assigned pins and eight intentional no-connects. At (92, 72), the nearest fixed front copper is 4.20 mm from the trial lands. The proposed via annuli have 3.21 mm or more to fixed non-ground copper. These distances exclude pours. Saved In1 and back ground cover the nominal body. The keepouts still prohibit installation.

Of four rotations, 90° in KiCad gives the shortest direct distances from pins 31–33 to A_R214–A_R216, respectively 5.89, 5.42 and 6.01 mm. The measurements ignore routing obstacles and layer transitions. Check analog paths, bypass distances, feedback, return planes and real clock waveforms before selecting an orientation.

For a sample comparison, print page 1 on A4 at 100% and check both calibration bars. A sample can reveal a mismatch. Obtain an exact drawing or written package equivalence, qualify mask, paste and vias, then place and route on a separate S06 revision. Refill and run full board DRC and schematic parity before review.

## Reproduce

Run `python3 test_trial.py` in this directory for portable checks. For the full audit use a complete AFX-1000 checkout with KiCad 10.0.8 CLI and Python bindings, Shapely 2 and ReportLab. Keep Python assertions enabled.

~~~sh
python3 footprint.py
python3 check.py
python3 sheet.py
python3 test_trial.py
~~~

The native check compares against review.json. Use `python3 check.py --write` to regenerate it after reviewing source changes. Update dimensions on the print sheet and in the tests if the mechanical assumptions change.
