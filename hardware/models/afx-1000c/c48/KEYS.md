# C48B · Test the two closest buttons

**Unpowered fit trial.** Use the flat-backed C48B keycap for S1–S29. It keeps the 9 mm stem, 11.4 mm captive flange and 8.5 mm height. The old 4.2 mm foot left a 3.6 mm overhang on each side when printed upright. The new cap sits on its wide face and has a 0.3 mm bevel around the bed edge. Use the same design for all 29 keys.

## Print four pieces

| File | Count | Bed face |
| --- | ---: | --- |
| [keyPlate](key-fit/keyPlate.stl) | 1 | Flat rear, small switch guides up |
| [keyDeck](key-fit/keyDeck.stl) | 1 | Flat top, screw posts up |
| [keycap](key-fit/keycap.stl) | 2 | Wide flange down, smaller button face up |

Use millimetres and 100% scale. These four pieces are designed to print without supports. Keep the bed clean and the cap bases smooth. Reject a raised seam, curled edge or first-layer bulge. Check that both plates measure 36 × 26 mm and the deck sits level. Use the intended enclosure material and layer height. The plate and deck use about 5.8 g of solid PLA together. They are disposable gauges.

Use four M3 × 6 screws from the existing allocation, a continuity meter with fine probes and two loose **Kinghelm KH-6X6X5H-STM** samples. The order estimate covers factory-installed switches. Any loose samples and separate freight are extra. Do not remove switches from a populated board for this trial.

![Plate, contacts, side section and actual-size pattern](keys.svg)

## Check free return

1. Before assembly, check each loose switch. With the feet pointing left and right, the two rear feet should be connected together, as should the two front feet. Probe front to rear on the same side. Expect open at rest, closed while pressed and open again on release.
2. Seat the switches upright in the guides. Centre them and check all feet lie flat. Look through the plate to confirm the two outer feet of each switch line up with the small rectangular windows. Stop if a terminal needs bending.
3. Stand each cap on its switch with the wide flange resting on the plunger. Lower the deck over both caps, posts down. All four posts should sit flush without screw pressure.
4. Hold both halves together, turn over and fasten lightly from the plate side. Try the 2.55 mm pilot on scrap first. Stop if the deck bows, the screw splits a post or either switch clicks during tightening.
5. With the assembly supported, touch the two windows on the **same outer edge** with the probes. Use light pressure so the probes do not lift the switch. Check rest, press and release again. Repeat on the other side. These readings are for the loose fixture only.
6. Add a scrap of the intended overlay with the real cutouts. Try centre presses, edge presses, alternating taps and both buttons together. Release one while holding the other down. The released contact must open every time. Reject dragging, rocking, a sticking contact or an adjacent press. Record the lot, measured heights, print settings and results. Print another 27 only after the pair passes and both trial caps are fit to reuse.

On the full unpowered lid, insert all caps from behind before fitting the controller. Repeat the movement check at every position after tightening. Inspect S27 over U5 and S4 beside S5. The fixture cannot reproduce board bow, solder thickness, the finished overlay or a badly seated switch.

## What the geometry checks cover

The two guides match S4 and S5 at 13 mm pitch. The 10 mm guide in the 2.4 mm deck leaves about 0.5 mm radial play. The model checks upright movement with 0.47 mm lateral displacement at each of the 29 actual lid openings. Even allowing 0.51 mm of movement toward each other per cap, the closest flanges retain 0.58 mm between them. Check tilt and binding on real parts.

| Upright condition | Calculated clearance |
| --- | ---: |
| Free lift to the underside of the deck at nominal switch height | 0.80 mm |
| Free lift at 5.15 mm switch height | 0.65 mm |
| Exposed height at 4.85 mm switch height and 0.40 mm stroke, before film | 2.95 mm |
| Flat underside above the switch rivets at that stroke | 0.75 mm |
| Flat underside above U5 at that stroke | 2.50 mm |

The [Kinghelm drawing](https://datasheet.lcsc.com/datasheet/pdf/bfb177cd029a53c4037704a4b28b8972.pdf) specifies 0.3 ± 0.1 mm travel. The calculation assumes the drawing's general ±0.15 mm tolerance applies to the 5 mm order height. Confirm the actual height and force grade. The rivet check uses 3.15 + 0.15 + 0.3 + 0.1 mm. Only S27 reaches another component's pad envelope. For [U5, Nexperia SO16, figure 11](https://assets.nexperia.com/documents/data-sheet/74HC_HCT165.pdf), the screen allows 1.75 mm package height plus 0.20 mm for mounting. Those figures exclude tilt and print error.

## Switch lands and assembly

Use **C48B** on both faces of the controller. The [Kinghelm drawing](https://datasheet.lcsc.com/datasheet/pdf/bfb177cd029a53c4037704a4b28b8972.pdf) shows 8 mm between the inner edges of the pads and 10 mm across the outside. Each land is 1 × 1 mm. The centre pitch is therefore 9 × 4.5 mm. The C48B library part is `KH_6x6_5_9mm`. Earlier boards and stencils used 2 × 1 mm lands on an 8 mm horizontal pitch. Do not mix them.

The verifier checks each of the 29 placement centres, four copper flashes per switch with the assigned K00–K28 and ground nets, matching mask openings and the 116 paste apertures. The existing 0.16 mm traces meet the middle of the inner pad edges. The switch centres and the case holes have not moved.

Request the supplier's actual orientation overlay, mask expansion and stencil cuts. Verify same-row continuity on loose samples and inspect seating, toe wetting and solder balls on the first assembled panel. A good loose fit does not qualify the solder joints.
