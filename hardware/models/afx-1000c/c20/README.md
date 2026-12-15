# AFX-1000C · C20 rear jack assembly

**Ready for an unpowered fit trial. Hold PCB orders.** C20 changes the right half of the tray and its fit samples. It retains the C19 electronics, case outline, lever and front controls. A small printed key behind each RCA jack lets you wire the tabs in the open and install the jack from above.

[Jack sample STL](mechanical/rcaFit.stl) · [Key STL](mechanical/jackKey.stl) · [Service sample STL](mechanical/serviceFit.stl) · [Print counts](mechanical/print.csv) · [CAD](mechanical/rear.scad) · [Checks](checks.json) · [Test record](TEST.md)

![Three cutaways and a plan view of the four cable bends](mechanical/guide.svg)

## Start with a single jack

Print one **rcaFit** and one **jackKey** in the intended material, at full size with the supplied orientations. Together they use about 6.6 g of solid PLA. Keep the coupon floor down. Print the key on its broad face. Check for sag at the top of the round opening, burrs at the slots and first-layer spread. The key should slide by hand.

1. With everything disconnected, identify the AV-5 tip and sleeve tabs by continuity to an inserted RCA plug. Label the two conductors and solder and insulate each tab outside the case. Keep the two connections separate. Use a fine, flexible shielded lead with an outside diameter of at most 2.5 mm and an allowable centreline bend radius of 6.5 mm or less. Confirm the wire specification first.
2. Check that the joints and insulation together fit within 5.2 mm across, centred under the jack. Dress both leads through the 6.2 mm channel. Begin the jacket bend about 16.6 mm from the **outside** of the rear wall with the jack seated. Leave the free end loose. Do not kink the cable or pull the tabs.
3. Keep the jack level with its face about 10 mm back from the inside of the rear wall. The barrel should clear the wall as you lower the body onto the two ledges. Slide forward until the face sits flush inside. A wire caught under a foot will skew the barrel.
4. Drop the flat key down the two slots with its chamfered corners first. Seat it against the slot face farthest from the jack. Check plug engagement and both directions of axial play. If loose, measure the gap to the jack. Use the optional pad below to take up play. Never wedge the jack against the wall or let the key rest on a tab.
5. Complete the [fit checks](TEST.md) before making the right tray. Keep the trial parts for comparison. The trial key is included in the print count.

### Fitting a key to the actual print

The two slot faces are 3.2 mm apart and the flat key is 2.8 mm thick. With nominal parts, the gap to the jack is 0.95 mm when the key is against the far face. For a measured gap of 0.90 mm, a 0.70 mm centre pad leaves about 0.20 mm. Use the measured gap, allow for layer height, and err on the loose side for the first trial. Specify the pad height in mm. Keep the raised face toward the jack. A pad that changes the fit needs a fresh trial.

```sh
openscad -o fitted.stl -D 'part="jackKey"' -D 'takeup=0.7' mechanical/rear.scad
```

## Installing the four jacks

Use the [C12 assembly steps](../c12/ASSEMBLY.md) for the lid, spring, tray joint and harness. Use the [C19 electronics](../c19/README.md) including the full factory panel. For the right tray, jack installation, service sample and print quantities follow this page. Fit the jacks **before** the insert and lid. Keep the power and service leads unplugged.

View from above with the rear wall away from you. Measure x from the left outside edge. Label each wire at both ends. Looking into the rear sockets from outside reverses this order.

| x (mm) | Signal | Insert pads | First bend viewed from above |
| ---: | --- | --- | --- |
| 235 | Input left | J_IN1 | Right |
| 259 | Input right | J_IN2 | Left |
| 294 | Output left | J_OUT1 | Left |
| 318 | Output right | J_OUT2 | Left, clear of the corner post |

Each centre contact goes to pad 1 and each sleeve to pad 2 of its own pair. Run the returns individually to the insert. The circuit joins them to ground there. Verify isolation before joining them. Avoid the screw heads, display wiring, lever and switching supply.

Dry fit all four jacks, insert and panel. Check the DRY plug and switch tails with the lid in place. Trim excess switch leads after soldering to project at most 2.5 mm below the panel, leaving sound joints. After fit approval, secure each key at its upper slot edges with small dots of compatible insulating adhesive. Bond the cable jacket at the low land behind the key for strain relief. Keep adhesive off the barrel, contacts and insulation transitions. Follow the adhesive cure instructions and repeat the checks before final assembly. The key takes the insertion load. The adhesive keeps the key from lifting.

## Verification and cost

The [AV-5 drawing](https://datasheet.lcsc.com/datasheet/pdf/5f6d956172bdabee1259f6739a963626.pdf) gives a nominal 10 mm body width, 8.4 mm barrel diameter and 9.3 mm projection. The old fixed stop intersects the straight slide path by 176 mm³ at each position. C20 opens this path until the key is in place. The 9.6 mm bore has a 15.2 mm shoulder recess 0.8 mm deep. Nominal projection from the outside surface is 6.9 mm or 7.7 mm from the recess. Prove engagement with the actual plugs.

The [geometric check](checks.json) uses the exported STLs, maximum drawing dimensions, a centred jack, simplified joint and cable envelopes, an assumed DRY housing and trimmed switch tails. It checks continuous lowering and sliding, key insertion, initial cable bends, the four case screw pilots and the inherited geometry outside the mounts. It detects a straight wire fouling the x 318 mm post on entry. Actual printer error, flexible cable motion beyond the first bend, joint fatigue, adhesive strength and connector retention remain unmeasured. The service sample spans 24 mm so its crop avoids the tangent edge of a screw post. Its 14 × 8 mm service opening stays centred at x 162 mm in the case.

The 60 printed pieces including trials use an estimated 567.7 g of solid PLA, or 681.3 g with a 20% process allowance. A single 1 kg spool still covers this plan.

One DIY unit remains **NZ$643.05 estimated** including GST and delivery with free printer access. The [parts list](../c19/orders.csv) already includes adhesive, wire and a 1 kg spool. The [supplier listing](https://www.lcsc.com/product-detail/C18080.html) showed a five-piece minimum at US$0.1373 each. Four go in the unit. Stock and pricing require confirmation. NZ$304.19 is allowances, including cable and adhesive. Reprice the actual materials and delivery with the [quote form](../c19/quote.csv) and require a total below NZ$650.

## Rebuild

Use a full checkout with the inherited C10 locations and C12 chassis files. OpenSCAD 2021.01, Python 3.12, NumPy, trimesh 5.2.5 and manifold3d 4.0.0 were used. Start at the repository root with an empty output directory.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 verify_c20.py --stl /tmp/c20-parts
```

This renders all 18 models, including the replacement **baseR**, checks each solid and compares the results to the stored records. Use C20 rear.scad for baseR, rcaFit, jackKey and serviceFit. Use C12 chassis.scad for the others. The [electronics verification](../c19/README.md) runs separately.
