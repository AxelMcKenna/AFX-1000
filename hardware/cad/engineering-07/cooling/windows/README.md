# P06-T3 · Rear thermal windows

**Comparison trial only. Keep fabrication and power-up on hold.** The [drawing and temperature comparison](review.pdf) shows two paste-free solder mask openings under the [T2 cooling kit](../README.md). Use the T3 board with the same ceramic posts, dielectric gel, probes, shell and heat sink. The optional changes expose analog ground to the gel. Retain the fully masked T2 board as a control.

KiCad 10.0.8 reported zero violations, unconnected items, ignored checks or schematic mismatches for the [saved layout](saved.json) and [independent zone refill](refill.json). The schematic is unchanged. Both T2 electrical warnings remain open.

## Board change

[board.py](board.py) creates the complete KiCad project in a separate directory from the hash-checked T2 project. Review the [exact KiCad diff](T3.patch) alongside the generator. The two new filled rectangles on B.Mask are the entire layout change. On KiCad's negative-polarity mask plot they remove solder mask. Both windows lie over continuous PWR_AGND. Only these two complete contact rectangles had continuous ground coverage. The other eight remain masked, especially U102 over AUX trim, U11 near N12 SET and U22 over the analog SET trace.

| Site | Opening X × Y, mm | Minimum mask web, mm | Clearance to rear paste, mm | Nominal drill edge, mm | Ground edge, mm |
|---|---:|---:|---:|---:|---:|
| U20 | 4.40 × 1.50 | 1.30 | 1.30 | 0.225 | 0.375 |
| U101 | 2.20 × 1.20 | 0.77 | 0.77 | 0.625 | 0.2745 |

The [plot audit](audit.json) checks T3 against actual T2 Gerbers. It allows 0.075 mm of edge error on the new opening and another 0.075 mm on adjacent mask and paste features. This is an assumed tolerance. Confirm drill, copper, registration and cap dimensions separately. The two [U20 vias](../via-treatment.csv) still need resin fill, planarization, copper caps and continuous mask. The opening stops at Y 133.35 mm. At the worst modeled mask position only 0.075 mm remains to the nominal 0.60 mm diameter via land. Confirm coverage of the complete finished caps. If the shop cannot meet this, retain T2 or rework the window and repeat the audit.

Specify a flat, corrosion-resistant finish compatible with the gel, such as supplier-qualified ENIG. Keep paste off these openings and exclude them from wave or selective solder operations. Inspect after both reflows for solder balls, residue and finish damage. A dry or displaced contact can leave exposed ground. Reject conductive adhesive, metal-filled grease or a metal post touching the board. Inspect dielectric integrity to the accessible metal and adjacent conductors after shock, temperature and humidity cycling.

## Comparing like surfaces

The earlier [T2 estimates](../thermal.json) describe the gel surface. The table below reports a different surface, the copper beneath the interface. T2 and T3 use the same 3D conduction model with isothermal copper and the same local plate temperatures. The mask is an illustrative 20 µm at 0.20 W/(m·K). The exposed area gains 20 µm of gel in the recess. Actual finished height, thermal conductivity, contact resistance and wetting must be measured.

| Modeled copper, °C at 40 °C ambient | T2 masked | T3 aligned | T3 highest sampled offset |
|---|---:|---:|---:|
| U20 nominal | 87.1 | 65.0 | 66.9 |
| U20 adverse | 99.3 | 78.6 | 81.2 |
| U101 nominal | 100.4 | 69.3 | 72.5 |
| U101 adverse | 115.5 | 85.0 | 89.7 |

The [model](model.json) solves heat flow through the bond, ceramic and parallel paths through masked and open portions of each cell. At nominal conditions the flat and recessed gaps are 0.15 and 0.17 mm. The adverse case uses 0.21 and 0.23 mm, keeping the deepest gap within the proposed gel limit. It also reduces the film coefficient from 5 to 3 W/(m²·K), and gel, ceramic and bond conductivities from 6, 150, 3 to 4, 130, 2 W/(m·K) respectively. It tests centre and four relative translations of ±0.275 mm per axis. These combine 0.20 mm post positioning and 0.075 mm mask translation. They do not include rotation, tilt, local edge erosion or voids. [Halving the grid size](convergence.json) changed nominal predictions by less than 0.02 °C. Numerical convergence cannot establish accuracy of the input assumptions.

**These figures cannot establish junction or sensor temperatures.** Package-to-board spreading and competing paths through air are unresolved. U20 still carries the conservative 2.17 W stage allocation. The full-mask sensitivities on U102 and U11 suggest roughly 89 and 87 °C respectively on the copper side under the same assumed film, subject to mixed-net copper coverage. Measure these sites as well.

## Validate before selection

1. Run matched T2 and T3 coupons first. Measure finished steps and flatness by profilometry. Check exposed metal, mask edge and cap coverage under magnification. Assemble with the actual gel and verify the entire tip and pocket wet out without squeeze-out onto solder joints. Include the pocket in the 0.07–0.23 mm gap limits. At 20 µm recess depth, the masked portion must stay at or below 0.21 mm.
2. At the same heater power and base temperature measure interface resistance and repeat at placement limits. Confirm the gain exceeds combined measurement uncertainty. Reject air pockets, delamination or isolation failure.
3. After electrical approval, log U20, U101, U102 and U11 package, board, plate and ambient temperatures at matched workloads. Check the unchanged fan shutdown thresholds with actual probe locations. Never bypass the interlock to hold a test point. Retain the T2 fabrication holds, including the two GND1 warnings, and S07 ESS review.

## Reproduce

Use the [T2 toolchain](../README.md#rebuild) from the repository root. Use an empty work directory. Keep the saved and refill reports with the matching board.

~~~sh
t=hardware/cad/engineering-07/cooling/windows
work=$(mktemp -d)
# KiCad Python, pcbnew, Gerbonara and Shapely
python "$t/board.py" "$work/power"
python "$t/audit.py" "$work/power"
# Scientific Python with SciPy, NumPy, ReportLab and Liberation Sans
OPENBLAS_NUM_THREADS=1 python "$t/model.py"
OPENBLAS_NUM_THREADS=1 python "$t/mesh_check.py"
python "$t/test_windows.py"
python "$t/review.py"
~~~
