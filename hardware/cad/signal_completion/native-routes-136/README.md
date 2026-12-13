# Signal main revision 136

[Front copper](plots/signal_main-F_Cu.svg) · [Back copper](plots/signal_main-B_Cu.svg) · Both viewed from above

[Open the KiCad project](signal_main.kicad_pro) · [Board](signal_main.kicad_pcb) · [Parent](../native-routes-135/README.md)

## Ground beneath the converter

The 16 × 16 mm reservation at X 84–100, Y 64–80 mm excluded the analog ground pour on In1.Cu. The [ESS ES9292PRO datasheet, v0.1, page 179](https://www.esstech.com/wp-content/uploads/2026/08/ES9292_DS_v0.1.pdf#page=179) recommends uninterrupted ground immediately below the converter. This revision separates the In1.Cu rule area so that the existing LINK_AGND zone fills beneath the reservation. The other three layers retain the original pour exclusions. All four retain the pad, via, track and footprint exclusions.

After refill and reload, **255.801448 mm² of the 256 mm² window** is covered, up from zero. A nominal 7 × 7 mm body centered at (92, 72) mm has continuous coverage with 4.3495 mm to the nearest plane boundary. This measurement uses only the body dimensions on page 183. It assumes no lead pitch, pad dimensions or stencil geometry. The seven existing nets on In3.Cu and In5.Cu that cross the window still need review against the final pin escapes and thermal vias.

[Ground measurement and crossing nets](ground.json) · [Repeat the measurement](check_ground.py)

## Verification and open work

KiCad 10.0.8 reports zero unconnected items among placed parts, zero geometry violations and zero ERC findings. The board preserves all 477 footprint positions and orientations and 10,316 tracks and vias. All 1,650 exported drill hits match the design. No through-via drill intersects a plotted mask or paste opening. The 21 existing thermal-pad contacts remain.

[DRC and schematic parity](drc.json) · [ERC](erc.json) · [Drills](drill-export.json) · [Land review](lands.json) · [Mask and paste](openings.json)

**Fabrication remains blocked.** KiCad reports one missing footprint, A_U201. The exported schematic still matches the [41 assigned pins on 30 nets and eight no-connect pins](../native-routes-135/unplaced.json). The [package review](../../../electronics/converter/package_review/README.md) lists the missing manufacturer inputs. After obtaining them, revise the reserved area for placement, route the codec, connect pin 49 to ground with multiple thermal vias, and recheck the reference plane, bypass loops, serial clocks and analog force/sense paths.

Run `python check_ground.py` with the KiCad 10 Python bindings, Shapely 2 and `kicad-cli` on PATH. It reads both saved boards and exports a fresh schematic netlist into a temporary directory. The [assembly review tools](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) reproduce the drill and aperture checks.
