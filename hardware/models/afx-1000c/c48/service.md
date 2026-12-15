# AFX-1000C · First prototype quotation

**Quotation and manufacturability review only. No purchase or production authorisation.** Please price three separate designs for one complete prototype delivered to New Zealand. Identify minimum quantities, setup charges, component overage, inspection, freight, GST, currency, lead time, validity and exclusions. Return the proposed parts, fabrication settings, stencil drawings and placement overlays for review before any work. No substitutions without review.

## Three separate jobs

Please quote five boards of each design or state the actual minimum. For P include top assembly of two copies. For A and W quote bare boards with a separate price for top assembly and inspection of one each. Also price a separate frameless W stencil for owner reflow. Avoid charging twice for the same stencil. Identify any extra A stencil. Quote setup, assembly, test and inspection separately, including an option with customer-supplied parts if offered.

| Board | Routed envelope | Top placements per copy | Paste flashes → physical cuts | Work excluded from SMT |
| --- | --- | ---: | ---: | --- |
| P · C48B controller | 326 × 149 mm | 163 | 568 → 568 | 23 owner references and 8 masked touch electrodes |
| A · C47B insert | 100 × 100 mm | 125 | 329 → 329 | 17 through-hole and cable references |
| W · C45B S2 power | 94 × 58 mm | 100 | 310 → 306 | 7 owner references plus 4 J1 shell tabs |

Use two-layer 1.60 mm FR-4, nominal 1 oz copper, solder mask both faces and top-side paste only. Confirm finished copper and hole tolerances, minimum mask dams, tenting of 0.30 mm vias, rout tolerances, electrical test and a planar finish suitable for fine-pitch assembly. Identify the proposed finish explicitly. The automatic job metadata has no specified finish or usable revision. Follow the named drawing set and Edge.Cuts **centreline**. The job bounding boxes include a 0.05 mm plot stroke. Report any price change for A at the 100 mm boundary. Preserve all edges and reliefs. Identify tooling rails, support, fiducials, registration and depanelisation arrangements, especially on P. Keep any production markings outside controls, electrodes, mounting and mating surfaces.

## Matched files

In the extracted review archive the three plot ZIPs are separate. Keep each with its own parts and position files. Coordinates are millimetres in front view, X right and Y up. KiCad angles and footprint origins require a supplier overlay with actual pickup points, pin markers, polarity, edge routing and drills. Keep A in its negative Y frame or apply the same +100 mm Y translation to **every** layer, drill, marker and placement. No mirroring.

| Board | Plot ZIP under review/ | Parts and positions | Nominal bounds X, Y |
| --- | --- | --- | --- |
| P | `factory-163/panel-plots-REVIEW.zip` | [BOM](controller/assembly-bom.csv) and [positions](controller/positions.csv) also in `review/factory-163/` | 0…326, 0…149 |
| A | `insert/insert-plots-REVIEW.zip` | [BOM](../c47/insert-bom.csv) and [positions](../c47/insert-positions.csv) | 0…100, −100…0 |
| W | `power-plots-REVIEW.zip` | [BOM](../c46/power-bom.csv) and [positions](../c46/power-positions.csv) | 0…94, 0…58 |

The [manual list](non-smt.csv) uses the same frames, including for rear components. Exclude these references from placement. The orientation files include owner locations and are for checking only. Treat the [shared parts](../c47/shared-lots.csv) consistently if quoting A and W together. State full manufacturer part numbers, sourcing, minimum buys and attrition separately.

## Stencil and inspection

![Calculated openings from the three top-paste files](foil.svg)

- **P.S1–S29** — Use the C48B controller and matched paste file only. Confirm C2837531 at 5 mm seated height and identify the switch force grade. Verify 116 square 1 mm lands and nominal apertures on a 9 × 4.5 mm pitch against the [Kinghelm drawing](https://datasheet.lcsc.com/datasheet/pdf/bfb177cd029a53c4037704a4b28b8972.pdf). Check terminal orientation, seating, solder balls and toe wetting on both rows. Return any proposed stencil or mask changes for review. Quote two loose samples separately if available.
- **P** — Confirm the 326 mm part fits the proposed assembly service, including handling rails. Verify LED cathodes and orientation of all 72 LEDs against the footprint and manufacturer, switch orientation, pin 1 on both QFNs, and the display driver thermal pad. P.U1 has four centre windows. P.U15 has twenty perimeter contacts and no central opening. Keep E1–E8 masked with no paste. Confirm mask colour, thickness and overlay compatibility for capacitive touch. Inspect hidden joints and report inspection coverage. C26 installs on the rear after reflow. No capacitor on the cable.
- **A** — No back-side paste. Preserve the C47B resistor network at R541 and R543–R545, four 82 Ω parts. No K1 in the pick list. K3 is SMT. Confirm [relay orientation](../c47/relays.svg), inspect the four resistor joints at both ends of each string and verify access to the [test points](../c47/probes.svg).
- **W** — Please evaluate **100 µm foil** first. The [TI RPW0010A drawing](https://www.ti.com/lit/ds/symlink/tps25947.pdf) shows 100 µm. Its four L-shaped corner openings each combine two flashes. Preserve those unions and the split windows. The [TI DRC0010J example](https://www.ti.com/lit/ds/symlink/tps63000.pdf) uses 125 µm. The four 0.25 × 0.34 mm rounded openings at W.U4 give an area ratio of 0.743 with 100 µm, 0.619 with 120 µm and 0.594 with 125 µm. The thinner foil reduces theoretical volume by 20% relative to 125 µm at unchanged area. Confirm small-aperture transfer, paste volume at U4 and J1, reflow profile and hidden-joint inspection at U1 and U4. Propose and document any stencil changes.
- **W.J1** — GCT USB4125-GF-A-0190 only. Reflow six contacts. Leave four plated 0.60 × 1.20 mm shell slots clear of paste. Quote separate hand soldering or leave the four S1 tabs for the owner. Check shell retention, stake projection, wetting and ground continuity. Do not fit a W.J4 header. Keep W.U2 TPS2553DBVR distinct from W.U15 TPS2553DBVR-1. Check R41 12.6 kΩ at Y5.05 and R42 8.45 kΩ at Y3.40.

## Nominal artwork measurements

| Board | Smallest mask web, front / back | Closest via wall to mask opening, front / back | Closest drill or slot wall to paste |
| --- | ---: | ---: | ---: |
| P | 0.200 / 0.500 mm | 0.420 / 0.450 mm | 0.420 mm at S20 |
| A | 0.200 / 0.840 mm | 0.175 / 0.371 mm | 0.175 mm at U33 |
| W | 0.200 / 0.400 mm | 0.175 / 1.161 mm | 0.175 mm at C36 |

The minimum stencil web is 0.200 mm on each board. The [geometry check](fab.py) reads the KiCad 9 metric Gerber apertures and Excellon files in this package, combines overlapping flashes per reference, and compares physical cuts with mask openings. Rounded edges use 64 segments per quadrant with 0.0001 mm numerical allowance for containment. The area ratio divides the opening area by perimeter times foil thickness. The 0.66 screen identifies apertures for process review. It cannot predict transfer efficiency. All distances precede tool compensation, drill wander, mask expansion and registration error. Please confirm the remaining margins in production CAM.

Run `python3 c48/fab.py` from the extracted archive root with Shapely 2.1 or newer and assertions enabled to compare the files with [checks.json](checks.json). The A4 stencil comparison is in `review/foil.pdf`.
