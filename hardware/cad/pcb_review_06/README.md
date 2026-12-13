# AFX-1000 · S06 and P06 board review

**Engineering review only. Hold fabrication and power-up.** The copper, parts and drill files are unchanged from [engineering-06](../engineering-06/README.md). This review adds a signal-layer check, a mechanical fit study and views of the unpopulated boards.

[Signal project](../engineering-06/signal/signal_main.kicad_pro) · [Power project](../engineering-06/power/power_protection.kicad_pro) · [Qualification plan](../engineering-06/qualification.md)

[![Front of the two bare PCB layouts](../../../docs/assets/hardware/afx1000-s06-p06-front.jpg)](../../../docs/assets/hardware/afx1000-s06-p06-front.jpg)

*S06 sits in the opening of P06. The closest edges are 1.60 mm apart in the [shared board coordinates](../engineering-06/pair.json). The CAD renders show both faces at the same height for comparison. Green mask, gold finish and lighting are illustrative. Components, sockets, wiring and the enclosure are omitted.*

| S06 · Front, processor area | P06 · Back, power circuitry |
| --- | --- |
| [![S06 header and trace detail](../../../docs/assets/hardware/afx1000-s06-detail.jpg)](../../../docs/assets/hardware/afx1000-s06-detail.jpg) | [![P06 rear pad and trace detail](../../../docs/assets/hardware/afx1000-p06-detail.jpg)](../../../docs/assets/hardware/afx1000-p06-detail.jpg) |

## S06 · Codec and audio paths

[ESS ES9292PRO v0.1, p. 179](https://www.esstech.com/wp-content/uploads/2026/08/ES9292_DS_v0.1.pdf#page=179) recommends an uninterrupted ground plane below the codec, short bypass connections, few high-speed vias and separation from analog outputs. The public PDF still lacks the land and stencil dimensions required to place A_U201.

[The projection check](codec.json) compares 10 clock and data nets with 52 selected analog nets. It projects track widths, via disks and pad polygons onto the board plane. Each row represents one digital net and layer against one analog net and layer. One row can contain several crossings. It checks the saved LINK_AGND fills strictly between those layers over the entire common area.

| Digital path | Overlapping net/layer pairs | Pairs fully covered by intervening ground |
| --- | ---: | ---: |
| LINK_ADC_DATA | 6 | 6 |
| LINK_BCLK | 6 | 6 |
| LINK_WS | 10 | 10 |
| Seven other paths | 0 | 0 |

Four more pairs come within 0.25 mm in projection. The closest gap is 0.225 mm between LINK_BCLK on In5.Cu and through copper on /A_OUTPUT/M_SER_R near (145.975, 54.937) mm. The search radius is a review choice. These figures do not establish crosstalk, return impedance or timing margins. Avoid further crossings during breakout and revisit the existing ones with the final stackup.

The 7 × 7 mm nominal body reservation at (92, 72) mm has 49 mm² of ground on each of In1.Cu, In4.Cu and B.Cu. In6.Cu covers 33.39 mm². After receiving approved package data, add A_U201, route the exposed pad and bypass connections, and review all changed vias and planes. The current script deliberately stops if it encounters the new footprint. Update its body bounds and net selection before repeating the analysis. Verify the [bit clock](../engineering-06/signal/clock.svg) at the receiver on a prototype.

## P06 · Rear component spacing

[![Rear of the two bare boards, turned over left to right](../../../docs/assets/hardware/afx1000-s06-p06-back.jpg)](../../../docs/assets/hardware/afx1000-s06-p06-back.jpg)

*Back view. Left and right are reversed relative to the front-view coordinates used in the drawings below.*

Three pairs of inherited, axis-aligned component boxes overlap. The oriented B.Fab body outlines and B.CrtYd courtyards on P06 clear each other at nominal placement. The tightest courtyard gap is 0.120 mm.

| Parts | Body gap, mm | Courtyard gap, mm |
| --- | ---: | ---: |
| M_R107 and M_C40 | 1.375 | 0.295 |
| M_R82 and M_C40 | 1.000 | 0.120 |
| P_C41 and P_C70 | 2.268 | 1.187 |

The [measurements](fit.json) apply only to these three pairs. Confirm actual packages, solder, placement tolerances and heights. Refresh the [earlier housing model](../engineering-06/power/mechanical-freshness.json) before relying on installed clearances.

## P06 · Insulated rear contact options

[![Ten contact windows showing four centered rectangles, four offset rectangles and two narrow strips](contacts.svg)](contacts.svg)

[OpenSCAD trial rectangles](contacts.scad) · [Dimensions and coordinates](fit.json) · [Original contact polygons](../engineering-06/power/contact-options.json)

The search keeps the existing 0.30 mm obstacle clearance and finds the largest axis-aligned rectangle on a 0.10 mm grid within each available polygon. Both sides must be at least 1.50 mm. Each rectangle and its full allowed movement in X and Y must fit inside the polygon. The four placement allowances are assumptions for comparison. The grid can discard a usable fraction of a millimeter at the boundary.

| Assumed placement error per axis | Windows with a rectangle |
| --- | ---: |
| None | 10 of 10 |
| ±0.10 mm | 8 of 10 |
| ±0.15 mm | 8 of 10 |
| ±0.25 mm | 8 of 10 |

At ±0.15 mm, **P_U1, P_U7, P_U23 and P_U102** can keep the device center covered throughout movement. **P_U8, P_U11, P_U13 and P_U20** only admit offset rectangles. The latter four require a heat-spreading assessment. A separate center-constrained search found no qualifying centered rectangle for them on this grid.

**P_U101 and P_U22** have strips of 4.8 × 1.6 and 4.0 × 1.6 mm respectively. The short dimension needs 1.80 mm for the assumed travel. Each is 0.20 mm short. Review the [rear envelopes](../engineering-06/power/envelopes.json) of P_C101 and P_R101/P_R102 around P_U101, and P_R22 and P_C241 around P_U22. Preserve the sense connection to P_C254 when evaluating placement changes.

The OpenSCAD file uses the KiCad datum with Y negated. It includes the eight candidate rectangles only. Use `rear_contacts(travel=true)` for swept areas. Confirm interface thickness, compression force, electrical isolation, actual placement accuracy and temperatures under load before assigning any cooling capacity.

## Reproduce the review

From the repository or extracted archive root, run the portable checks with Python 3.10+, NumPy and Shapely 2.1+. The first command also verifies the original file hashes.

~~~sh
python hardware/cad/engineering-06/test_engineering.py
python hardware/cad/engineering-06/test_copper.py
python hardware/cad/engineering-06/test_clock_load.py
python hardware/cad/pcb_review_06/test_review.py
~~~

To regenerate the measurements and drawings, use the KiCad 10.0.8 Python bindings with those dependencies. The scripts read the frozen boards and overwrite only the review outputs. The render steps also use Inkscape and Blender 4.3 with Cycles. They build the meshes from board profiles and all 1,673 signal and 3,458 power drill hits. Mask, silkscreen and copper come from the hash-checked KiCad plots.

~~~sh
review=hardware/cad/pcb_review_06
work=$(mktemp -d)
assets=docs/assets/hardware
python "$review/codec.py"
python "$review/fit.py"
python "$review/contacts.py"
for board in signal power; do
  for mode in mesh F B; do
    python "$review/prepare.py" "$board" "$work" "$mode"
  done
done
render_board() {
  blender -b --factory-startup -t 4 -P "$review/render.py" -- "$work" "$1" "$2" 40 "$assets/afx1000-$3.jpg"
}
render_board pair 2400 s06-p06-front
render_board pairback 2400 s06-p06-back
render_board detail 1550 s06-detail
render_board pairbackdetail 1550 p06-detail
python "$review/test_review.py"
~~~
