# S07 / P06-T2 cooling trial

**Engineering candidate. Hold fabrication and power-up.** This variant retains the two side fans and routes heat through ten small openings in the plastic floor to an external aluminum heat sink. The T2 power trial widens two U20 ground returns. It preserves the board outline, hole pattern, switch node, component locations, control settings and all S07 artwork. Keep the original P06 contact trial separate.

[Review and contact drawing](review.pdf) · [Heat sink STEP](cad/sink.step) · [Cooling kit STEP](cad/kit.step) · [Vane, probes and fan seats](cad/air.step) · [Power board](power/power_protection.kicad_pro) · [Modified shell STL](cad/shell.stl) · [Coordinates](layout.json) · [Model results](thermal.json)

![Underbody CAD study showing the external fins, nut access and four feet](underside.jpg)

The render shows the enclosure upside down with panel electronics omitted. The kit and replacement shell share the installed coordinates in millimetres. Import both without centring. Use the kit alone for the metal and hardware assembly. It already includes the sink.

The [P06-T3 comparison](windows/README.md) uses the same mechanical kit with two paste-free ground openings. Its temperatures refer to the copper beneath the interface. Keep the T2 board as the fully masked control.

[See the P06-T4 analog feed and cooling trial](t4/README.md) for the additional capped via, revised ceramic bases and measured-fit worksheet. Keep its board, via schedule and mechanical files together.

## What changed from the first cooling trial

| Quantity | First trial | T2 | Design goal |
|---|---:|---:|---:|
| Bare aluminium, g | 869.5 | 648.7 | ≤650 |
| Peak plate at h = 5, °C | 52.00 | 49.74 | ≤50 |
| U20 gel at h = 5, °C | 76.45 | 62.41 | ≤65 |
| U20 gel, adverse case, °C | 102.07 | 75.89 | ≤85 |

These are conditional models at 40 °C ambient. Manufacturing tolerances can consume the 1.3 g mass margin. Denser, deeper fins and less desk clearance could reduce the actual heat-transfer coefficient. A drop to h = 3 takes the plate above target. No credit is taken for the vane, sensor controls or wider PCB copper.

**Fabrication dependency.** The U20 tip is 4.4 × 2.0 mm over the rear ground pour. Require resin fill, copper cap, planarization and continuous insulating mask over two 0.30 mm through vias at (179.50, 133.80) and (180.50, 133.80). Use the [via treatment schedule](via-treatment.csv) in absolute KiCad millimetres, +Y toward the front. Do not treat raw plot coordinates as interchangeable. These process notes must accompany the order. Obtain the fabricator's process, cap thickness, flatness, mask and coupon evidence before release. The earlier two-millimetre square tip avoids these bores. If the shop cannot certify this process, use the complete original mechanical stack and its own temperature estimates. Do not mix shells or use tenting alone.

## Mechanical design

- The original shell leaves 5.1 mm between the power PCB underside and the plastic floor. Each aluminum nitride post now starts on the metal plate below that floor. Only the last 0.15 mm between the post and PCB is filled with dielectric gel.
- The 294 × 172 × 3.5 mm 6061-T6 plate has 49 interrupted fin rows on 6 mm pitch. Each fin is 0.5 mm thick and 18 mm high. Confirm that the supplier can form and interrupt these slender fins without distortion. The estimated bare sink mass is **649 g**. Four 26 mm feet extend **29.5 mm below the plastic shell**, leaving 8 mm between the fins and a rigid tabletop. Both ends of the channels must stay open.
- U20 and U101 use stepped monolithic ceramic posts to spread heat below the adjacent parts. U20's calculated post, bond and gel resistance falls from 10.57 K/W for a straight post of equal tip area to 6.28 K/W. The contact lies about 3.89 mm from the device centre. PCB spreading to that offset remains a major uncertainty.
- Eight posts have straight sides. All nine sites outside U20 stay within the [revised contact rectangles](../qualification/receiving.json). The ceramic isolates live copper from the plate. Keep the plate isolated from circuit grounds pending electrical, ESD and EMC review. Give solder mask and anodizing no credit as insulation. P_U22 spans SET and auxiliary copper. Measure leakage, coupling and regulator noise.

## Fit and assembly

Use board XY with positive Y toward the front, Z zero at the underside of the plastic shell and positive Z toward the controls. The upper floor is at 2.80 and the board underside at 7.90. Dimensions below are in millimetres.

1. Check actual stock, material temperature limits, rigidity and warpage. The shell STL is a geometry reference. Machine or finish the mating face, slots and holes to the measured datum. Each rectangular opening clears the lower ceramic section by 0.80 per side. Preserve the existing board standoffs. The measured minimum web **between new openings** in CAD is 2.42. Inspect proximity to original features separately.
2. Deburr the metal. Machine the 8.5 diameter nut access openings as profiles where they merge. Tap all sixteen 2.5 pilot holes M3 × 0.5 through. The screw models show pilot diameters and head envelopes only. Verify fin root radii, thread strength, edge breaks, post seats and flatness with the shop. Mask the bond areas if finishing the plate.
3. Dry fit with a transfer fixture indexed to the actual P06 mount pattern. Measure the local board-to-plate distance at every contact under assembled load. Select or grind each AlN post to leave 0.15 for gel after a nominal 0.05 dielectric adhesive bond. The nominal ceramic height is 7.70. Do not pull a bowed PCB onto hard ceramic with the mounting screws. Reject cracked posts, interference or any measured gap outside **0.07–0.23**, including uncertainty and thermal drift.
4. Bond using the fixture. Inspect wetting, post heights and registration. Fit the feet with four M3 × 8 screws through 5 mm webs. Secure the plate from inside the empty shell with twelve low-profile M3 × 6 screws through 4.4 clearance holes, head diameter at most 7 and height at most 1.6. Nominal thread engagements are 3.0 and 3.2 respectively. Confirm screw tolerance and thread runout within the remaining 0.5 and 0.3 mm. Qualify clamp torque, creep, slip, shock and tip stability. The clearance holes allow adjustment and cannot locate the posts by themselves.
5. Verify the fixture against a dry witness board, then dispense controlled amounts of compliant, electrically insulating gel and install the PCB. Keep combined post edge error including tolerances, tilt and thermal motion within ±0.20 per axis at the PCB, with at most 0.10 extra gel spread per edge. The nine original sites retain at least 0.32 to modeled via drills. The U20 sweep clears every uncapped bore by at least 0.40. Inspect full imprint and check for squeeze-out, voids and board flex after cycling. Rework any failed site.
6. Check assembled insulation from the board to the accessible plate and fasteners, including after humidity and cycling. Check actual hardware access, wiring and fan retention. Confirm material grades, dielectric requirements, touch limits and fault response before an energised test.

The build checks 90 original floor samples, the modified shell volume, new solids and their intersections, 2,070 component and tail boxes, and the 33 remaining installed meshes. It reopens both STEP files. The component envelopes include simplified shapes. The clearance screen cannot certify every enclosed volume, part tolerance, tool approach or moving cable. The previous [assembly holds](../qualification/README.md) still apply.

## Converter and copper

KiCad 10.0.8 reports zero violations, unconnected items, ignored checks or schematic mismatches after [refill](power/refill.json) and [reload](power/reload.json). The [ERC report](power/erc.json) retains the same two GND1 warnings on N_U19 and N_U24 pin 4 as the original P06 trial. Check the isolated returns before power-up. The original board's fabrication review does not qualify this derivative.

The [native check](copper.json) compares the derivative against the previous P06 trial. Both ground paths from U20 to the via pair on each side retain the 0.40 mm neck for the final 20% at the package. The remaining 80% widens to 0.70 mm. A uniform-thickness sheet calculation gives 34.3% lower resistance for each of those short sections as a whole. This does not imply a 34% reduction in converter losses. Keep the 0.20 mm clearance rule. Widening all the way to the pins failed at 0.125 mm.

The [supply analysis](../../../electronics/power_distribution/p03/analysis.py) assigns 2.170 W to the **entire digital buck stage**, based on 2.424 A and 85% efficiency. The TPS543620 already uses the [500 kHz design](../../../electronics/power_distribution/p03/buck_control.py) with P_R202 = 24.3 kΩ, P_R203 = 18.2 kΩ and P_L20 = 4.7 µH. Retain frequency, ramp, mode and inductance pending ripple, transient and EMI measurements. The [efficiency sweep](converter.json) gives 1.37 W at 90% versus 2.70 W at 82% for the same output. No improved efficiency is assumed.

After electrical approval, capture settled DC input and output voltage and current at the converter boundaries using Kelvin sensing. Exclude unrelated branches and account for ripple with simultaneous power instrumentation. If ripple is significant use measured average instantaneous power. For steady DC, copy [the empty template](converter-template.csv), enter volts, amperes and absolute instrument uncertainties, then run `python converter.py measurements.csv`. The result checks the 85% lower limit and the 2.170 W upper allocation at the measured point. Check minimum, nominal and maximum feed at light and simultaneous peak load and hot soak. Measure P_L20 and the IC separately before changing parts.

## Airflow, temperature and shutdown

Import [air.step](cad/air.step) in the same coordinates. It adds a removable insulating vane under the control guide, a 0.5 mm mounting film, eight compliant seating strips and two sensor envelopes. The [geometry check](air.py) uses all 34 installed meshes and the board envelopes. The vane slopes down toward U20 and U102. It leaves P_J104 open in nominal CAD. Verify the actual mating plug, harness and lead paths, bond strength, vibration and access. Trial the strips at the measured fan thickness. They fill the nominal 0.5 mm gap at the rear fan faces and stay clear of the captive nuts. The bolts still transmit vibration. Check fan preload, blade clearance, spectral peaks, recorded noise and airflow before adopting them.

| Connection | Proposed placement | Operation |
|---|---|---|
| F_J2 | Insulated SEMITEC 203AT-2 body on P_U20 | Pin 1 TEMP_L_NODE, pin 2 AGND |
| F_J3 | Insulated SEMITEC 203AT-2 body on P_U101 | Pin 1 TEMP_R_NODE, pin 2 AGND |
| F_J202 / F_J203 | Existing Sunon fans | Ground, fixed 5 V, tach |
| F_U15 | RUN path | Existing optically isolated permission, never jumper F_J4 |

Use the [probe wiring schedule](control/probes.csv). The sensor CAD uses 3.7 × 4.0 × 2.4 mm body envelopes above 0.25 mm dielectric bond allowances. Confirm physical package height and resin contact, insulate both leads, route and restrain twisted pairs away from the switch nodes. Verify noise pickup, response delay and detachment failure. A detached but electrically intact probe may read ambient.

The [existing monitor](../../../qualification/boards/fan_health/README.md) checks both tach signals, sensor open and short, timing, watchdog and high temperature. An ADC count of 186 or below trips the hot channel. The nominal 203AT-2 table gives about 203 counts at 60 °C and 151 at 70 °C. **A hot package may trip the existing limit during normal high-ambient use.** Calibrate the installed probes and demonstrate operating margin, clean shutdown and restart inhibition on the actual system. Keep the trip unchanged.

Both TPS2553 enable pins are hardwired to the digital 5 V feed. P06 must run at full speed. [curve.h](control/curve.h) implements a host-tested policy for a future independently controllable fan interface. It requires a verified actuator, starts at full output and uses the hotter probe and slower tach. It seeks about 6250 rpm below 40 °C and full output by 50 °C. Demand cannot fall below 90% or decrease faster than one point per second. A fault, invalid capture or low speed requests full drive. Only the independent monitor may authorize RUN. No new firmware was flashed or wired to an ISP pin. Validate the fan driver, hot restart, minimum flow, tach integrity, acoustics and EMI before enabling speed control.

## Thermal limits

The [historical supply loss map](../../../electronics/power_distribution/p03/generated/heatmap.json) allocates 10.558 W. The ten matching references contribute 9.289 W. U10 and Q101 account for the other 1.269 W and have no post. The [historical whole-unit scenario](../../a12/thermal/whole_unit/README.md) already includes supply losses within 35.4315 W. Reconcile the current board and simultaneous loads on hardware.

The aluminium plate calculation assumes 40 °C ambient and all 9.289 W entering the plate uniformly over the respective post bases. It sweeps the effective underside film coefficient h. No side fan, radiation, plastic or fin-end cooling is credited. Heat fed back through the shell, obstructed air and recirculation could worsen results.

| Assumed h, W/(m²·K) | Peak plate, °C |
|---:|---:|
| 2 | 59.1 |
| 3 | 54.0 |
| 5 | 49.7 |
| 8 | 47.2 |

The finite-volume plate model includes the pilot and access holes, fin interruptions and estimated fin efficiency. Halving the 1 mm grid changed local peak predictions by at most 0.012 °C at h = 5. The post solver uses a separate 0.1 mm 3D grid for the two stepped sections, insulated side walls, uniform tip flux and an isothermal seat at the local peak plate temperature. Straight posts use series slab conduction. The assumed conductivities in W/(m·K) are 167 for aluminum, 150 for AlN, 3 for the adhesive and 6 for the gel.

**U101 now has the hottest modeled contact at 68.24 °C nominal and 84.95 °C adverse.** U20’s modeled board-side gel surface reaches 62.41 °C at h = 5. With h = 3, gel at 0.23 mm and conductivities reduced to 130, 2 and 4 for ceramic, adhesive and gel, it reaches 75.89 °C. Neither figure estimates junction temperature. Interface contact, voids, copper spreading, package thermal paths and load sharing with air remain unknown.

For a 10 °C bulk air rise, the whole-unit scenario needs about 6.62 CFM delivered through the enclosure, or 4.88 CFM if the full 9.289 W exits independently through the sink. Use the higher airflow target until heat sharing is measured. Verify flow with both screens, harness and lid installed. A free-air fan rating cannot establish delivered flow.

**Check the insulating film separately.** A 20 µm film at 0.2 W/(m·K) covering just the ceramic tip would add 24.7 °C at U20 and 32.1 °C at U101 if the entire assigned load crossed it. These are sensitivity examples, not measurements of the actual mask. The four model goals describe the plate and gel only. Obtain finished mask thickness, conductivity and planarity and characterize interface resistance with a representative coupon before projecting copper or junction temperatures. Retain electrical insulation.

First use an instrumented heater fixture to measure effective cooling, contact rise and plate temperature on the intended surface. After electrical approval, log U20, U101, U102, U11, all other hot packages, board, plate, exhaust and ambient during stepped loading. Measure actual power and fan speed. Define derated component, plastic and touch limits with uncertainty and stop criteria before testing. Verify hot restart, restricted intake and fan failure under supervised conditions. Follow the [prototype procedure](../qualification/PROTOTYPE.md).

## Rebuild

From the repository root, first produce the current installed mesh folder with the [studio export](../../studio/README.md) and refresh [qualification](../qualification/README.md). Use Python 3.12 with assertions enabled. The checked environment used CadQuery 2.8, trimesh 5.2.5, manifold3d 4.0, NumPy 2.5.5, SciPy 1.18.1, Shapely 2.2, ReportLab 5.1.3, Pillow and the Debian Liberation Sans fonts. Use the studio Blender 4.3 Python environment for the optional render.

~~~sh
c=hardware/cad/engineering-07/cooling
# Use KiCad 10.0.8 CLI, its pcbnew Python, NumPy and Shapely for these two steps.
python "$c/power.py" "$work/power"
python "$c/audit_copper.py" "$work/power"
(cd "$work/power" && kicad-cli sch erc --severity-all --format json -o erc.json power_protection.kicad_sch)
# Compare the rebuilt board with the stored derivative before updating the project.
cmp "$work/power/power_protection.kicad_pcb" "$c/power/power_protection.kicad_pcb"
# Switch to the CAD Python environment.
python "$c/build.py" "$work/mesh" "$work/kit"
python "$c/air.py" "$work/mesh" "$work/kit"
python "$c/converter.py"
python "$c/thermal.py"
sh "$c/control/test.sh"
python "$c/test_cooling.py"
"$BLENDER_PYTHON" "$c/render.py" -- "$work" sink 1800 12 "$c/underside.jpg" "$work/kit"
python "$c/review.py"
cp "$work/kit/"{kit.step,sink.step,shell.stl,air.step} "$c/cad/"
~~~
