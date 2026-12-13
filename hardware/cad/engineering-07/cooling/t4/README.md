# P06-T4 · Analog feed and cooling assembly

**Engineering trial. Hold fabrication, assembly and power-up.** T4 adds one filled via to [T3](../windows/README.md) and changes the bases of two insulated ceramic posts. The S07 signal board still requires the official ES9292QPRO land, package and stencil drawings. The [prototype checklist](../../qualification/PROTOTYPE.md) applies after design review.

[Review drawing](review.pdf) · [Kit STEP](cad/kit.step) · [Matching shell STL](cad/shell.stl) · [Installed geometry](cad/layout.json) · [Special via schedule](via-treatment.csv) · [Witness form](fit-template.csv)

[![Underside of the aluminium heatsink with 49 interrupted fin rows and openings for mounting hardware](fins.jpg)](fins.jpg)

| Exploded underside | Board-side contacts |
| --- | --- |
| [![Four feet and the heatsink lifted away from the inverted T4 enclosure](exploded.jpg)](exploded.jpg) | [![Ceramic posts for U20, U102 and U101 with the offset U102 base in the centre](contacts.jpg)](contacts.jpg) |
| The four feet leave 8 mm below the fins when installed. | From left to right, U20, U102 and U101. Teal shows the insulating gel. |

*P06-T4 CAD renders. Finishes are illustrative. The exploded view omits the internal electronics and clamp screws. Select any image for full resolution.*

## Analog 5 V feed

The new PWR_V5_REG_SRC via at (229.660, 137.650) connects the front pour and In4/In5 at rear output capacitor P_C254 pad 1. This adds a third transfer near P_U22 while retaining the LT3045 OUTS pickup on that pad. The [native inspection](inspection.json) verifies placement, pad connectivity and every pre-existing track and via against T2. The 7.658 mm planar sense path retains at least 0.2109 mm clearance from the other feed copper before the pad. Both ground references along the checked CSET–COUT line remain continuous.

The new clearance removes 0.84, 0.93 and 0.84 mm² of AGND fill on In1, In6 and In8. The check found no lost anchors or splits across 58 net/layer fills. Both mask and both paste Gerbers match T3 after removing creation metadata. The U20 and U101 windows still clear the ground edges under the assumed 0.075 mm mask shift.

| Copper / wall, µm | Mesh, mm | Prior, mΩ | T4, mΩ | T4 largest via share |
|---|---:|---:|---:|---:|
| 70 / 25 | 0.075 | 1.064 | 0.953 | 44.4% |
| 70 / 35 | 0.075 | 0.921 | 0.842 | 46.5% |
| 70 / 40 | 0.050 | 0.885 | 0.814 | 47.2% |
| 63 / 35 | 0.075 | 0.988 | 0.907 | 47.1% |
| 63 / 35 | 0.050 | 0.997 | 0.916 | 47.0% |
| 63 / 25 | 0.050 | 1.140 | **1.028** | 44.9% |

The [first four cases](feed.json) use the prior [construction study](../../qualification/README.md) for comparison. The [last two](corners.json) use freshly solved T3 and T4 fills. The 85 °C screen spans P_U22.10 to P_J24.1 only. It omits contacts, rear traces, other branches, return resistance and transients. At 35 µm sheet / 25 µm wall the model still gives 1.539 mΩ. Keep the proposed heavy copper stack.

**Request at least 63 µm finished feed copper and 35 µm minimum wall for evaluation.** The combined 63 / 25 case misses the 1 mΩ local target. Ask the shop to confirm its finished minima across the panel, etch and registration allowances, drill compensation and annular rings. The model assumes a 0.30 mm bore after plating and before fill. Check the 0.60 mm lands against the actual drill tool and tolerances. Repeat the model with the proposed stack and measure four-wire drop and temperature before acceptance.

Use the [T4 schedule](via-treatment.csv) for all three special power-board holes. Require resin fill, planarization and copper caps on both faces. The new land sits 0.20 mm inside the edge of P_C254.1. Require a flat solderable rear finish there, with no exposed resin, dimple or protrusion. Preserve the two masked U20 caps and [window process](../windows/README.md). Verify by coupon, cross-section, cap and solder inspection. If the shop cannot qualify the new via, retain T3 as a separate control and repeat the feed review.

## Electrical checks

KiCad 10.0.8 found zero violations, opens, ignored checks and schematic mismatches on [refill](refill.json) and [saved board](saved.json). The [two ERC warnings](erc.json) remain visible. N_U19 and N_U24 use separate ISO7721FDR reference domains. Pin 4 returns to PWR_N19_SOURCE and PWR_N12_SOURCE respectively. Pin 5 returns to PWR_AGND. Do not bridge these references. The nearest matching 100 nF pairs are N_C13 / N_C39 and N_C40 / N_C55. The check compares net assignments and pad distances. Verify actual bypass loops, differential supply voltages, isolation ratings, startup and transients separately.

## Cooling and fit

Use the matched T4 kit and shell with the existing [air guide](../cad/air.step), [sink](../cad/sink.step) and [assembly instructions](../README.md). Keep installed origins and millimetres. The U102 base is offset −1.30 in X and +0.90 in Y from its tip. Key the bonding fixture for this orientation. The U11 base stays centred. Both shoulders end at Z 6.20 with tips at Z 7.75. Keep both sites fully masked and electrically insulated. Their contact areas span multiple nets. Confirm the small U102 shoulder edges and ceramic corner radii with the supplier.

The STEP round trip, solid intersections, 2,070 component and lead envelopes, 33 installed meshes and 90 floor samples passed the geometry checks. Minimum nominal web between new openings is 2.202 mm. Maintain at least 2.00 mm after machining and inspect all nearby original features. Test fixture alignment, deflection and actual part tolerances.

| Modeled interface, °C | T3 nominal | T4 nominal | T3 adverse | T4 adverse | T4 adverse, 25% dry |
|---|---:|---:|---:|---:|---:|
| U102 | 88.9 | 80.1 | 101.9 | 90.9 | 101.7 |
| U11 | 86.5 | 77.6 | 99.1 | 87.9 | 97.8 |

The [ten-contact model](screen.json) applies 9.289 W to the plate at 40 °C ambient. U10 and Q101 contribute a separate 1.269 W outside this model. The two cases use the [T3 assumptions](../windows/README.md), including a 20 µm mask at 0.20 W/(m·K). A dry strip covers the outer +X quarter in the last column. Halving both [mesh pitches](refine.json) changed nominal results by less than 0.02 °C. These idealized isothermal boundaries cannot establish junction temperatures, actual wetting or whole-system cooling. Instrument U102 first, then U11, U101 and U20. Check noise on AUX trim and SET with the plate installed.

On an unpowered witness assembly, fill one copy of [fit-template.csv](fit-template.csv) per unit and condition. Enter loaded minimum and maximum gaps to the mask plane, a positive combined Z uncertainty and drift allowance, and the maximum additional finish recess at U20 and U101 (zero elsewhere). Include any protrusion in the minimum gap. Enter maximum absolute edge error per axis and gel spread including drift and uncertainty. Record **full** only after inspecting the entire imprint and **intact** only after inspecting the ceramic. Run `python fit.py measured.csv`. The bounds must remain inside 0.07–0.23 mm, edge error at most 0.20 mm and spread at most 0.10 mm. The blank template fails by design. Recheck dielectric integrity, contact after cycling and electrical safety separately.

## Reproduce

Run from the full checkout. The restore command uses Python and GNU patch to reconstitute the exact saved KiCad project from T3 and the compressed refill diff. The alternative build independently adds the via and refills in KiCad. Use fresh directories. Keep Python assertions enabled.

~~~sh
t=hardware/cad/engineering-07/cooling/t4
work=$(mktemp -d)
python "$t/project.py" --restore "$work/checked"
# KiCad 10.0.8 CLI and pcbnew Python with the T3 dependencies and SciPy
python "$t/project.py" "$work/rebuilt"
cmp "$work/checked/power_protection.kicad_pcb" "$work/rebuilt/power_protection.kicad_pcb"
python "$t/inspect_trial.py" "$work/rebuilt"
python "$t/feed.py" "$work/rebuilt"
python "$t/corners.py" "$work/rebuilt"
# Scientific and CAD Python from T2 with the installed studio meshes
export OPENBLAS_NUM_THREADS=1
python "$t/shoulders.py" "$MESH_DIRECTORY" "$work/cad"
cmp "$work/cad/layout.json" "$t/cad/layout.json"
python "$t/screen.py"
python "$t/refine.py"
python "$t/test_t4.py"
python "$t/review.py"
~~~

### Render the heatsink

Use Blender 4.3 with Cycles and the T4 build directory from the previous step. The exploded view uses the studio enclosure meshes. Keep the installed coordinates and pass the directory that contains the mesh folder as the first argument.

~~~sh
for view in fins contacts exploded; do
    "$BLENDER_PYTHON" "$t/render.py" -- "$(dirname "$MESH_DIRECTORY")" "$view" 1920 12 "$t/$view.jpg" "$work/cad"
done
~~~
