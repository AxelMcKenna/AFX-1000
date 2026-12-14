# AFX-1000C · C11 engineering review

**[Pre-fabrication audit · 14 December 2026](https://github.com/AxelMcKenna/AFX-1000/tree/model/afx-1000c/hardware/models/afx-1000c/c11/audit)** found release-selector wiring, touch IC paste, slot, fuse and relay footprint problems in the current plots. Do not order from the C11 review archive. The trial checks leave all three layout masters unchanged.

**Ready for an unpowered fit trial. Hold PCB orders, flashing, powered use and release.** No physical prototype, factory review, measured audio results or delivered quote are on file. The front, swing lever, 48 kHz effects engine, four removable lid plugs and hardware dry path carry over from C10.

[Assembly](ASSEMBLY.md) · [Cable map](harness.csv) · [Bench plan](TEST.md) · [Order lots](orders.csv) · [Quote worksheet](quote.csv) · [Power schematic](power/power.kicad_sch) · [Power PCB](power/power.kicad_pcb)

![C11 panel and fit drawing](mechanical/assembly.svg)

## What changed

| Area | C11 decision | Check still needed |
| --- | --- | --- |
| Base | One 94 × 58 mm two-layer board replaces loose input protection, boost switching and filter wiring. Only two keyed pairs run from there to the insert. | Inspect the WSON joint, qualify the supply and prove fault shutdown. |
| Controls | Retain the [C10 panel](../c10/controller/panel.kicad_pcb), [C08 insert](../c08/audio/insert.kicad_pcb) and [C09 firmware](../c09/firmware/build-check.json). Use D14 for the range relay. | Verify actual pin 1 on each cable, controls, boot, timing, noise and bypass on hardware. |
| Case | Move rear power ports, mount W on four bosses and retain the 334 × 157 mm footprint. Increase nominal key clearance above the flange from 0.25 to 0.80 mm and radial clearance from 0.30 to 0.50 mm. Move the SPIN legend clear of the return post. | Print the 88 × 55 mm coupon first. Then check the overlay, lever, switch travel, plug reach and closed case. |
| Assembly | Keep factory placement of 163 top-side parts per controller. Use the keyed harness and bolt-in base. | The panel still has 153 hand-soldered joints, plus 40 for a bare Seed. The base needs skilled fine-pitch assembly and inspection. |

## Power review

Use only the sealed 5.1 V / 3 A NZ/AU supply with its captive lead. W.J1 is a dedicated power sink with two independent 5.1 kΩ pull-downs. There is no PD negotiation, source-current detection or service data on it. F1 is a 2.5 A fast fuse. Q1 addresses reversed polarity. It cannot isolate a second supply. Use a verified VBUS-blocked service cable. SW1 controls U1's enable. The input stays live with the switch off.

The [parts list](power/bom.csv) links the controller data sheets. U1 sets a controlled rise with 10 nF on CT. STAR5 supplies separate pairs for the processor, lighting and insert. Grounds remain connected. U2 limits current into the [24 V converter](https://www.pololu.com/product/5588) with 49.9 kΩ on ILIM. The module can pass input voltage through and lacks short protection. U3 delays turn-on and latches a sustained active-low fault until reset. The converter feeds two 10 Ω pulse-rated resistors with 220 µF between them. A.D24 isolates the insert reservoir.

- At 4.75 V locally, assuming 1.5 A on other branches, 70% conversion efficiency and 20 mA insert load, the calculated total is 1.67 A. Only 0.35 V of drop is available from nominal through the entire path. The estimated low-corner line rail is 22.01 V. Measure the supervisor thresholds under ripple.
- The timing estimate assumes effective RC values and a step supply. Enable is roughly 126–629 ms after startup. A continuous fault may take 181–840 ms to latch. The limiter can thermally retry. Short pulses, a slow supply or a rapid restart may defeat that estimate. The fast fuse alone cannot guarantee shutdown with a current-limited adapter.
- The [48 startup simulations](startup.csv) vary range, capacitance, delay, boost target and rise time. In a muted, idealised left channel, the largest absolute step 10 µs after a 7.5 s relay closure was 2.104 mV, below the 5 mV screen. The latest 21 V crossing was 1.1121 s. The model excludes the real converter loop, thermal cycling, contact bounce, switching noise and codec bias. Test the complete assembly.

## Price for one DIY build

**NZ$647.80 estimated including GST and delivery.** The NZ$2.20 margin covers all unknowns combined. NZ$356.13 is allowances. Raising just those by 10% gives NZ$683.41. The [cost model](cost-check.json) includes a whole spool, all PCB minima, assembly for two panels, one populated base, external supply and consumables. It assumes free printer access, owner labour and existing equipment. Extra tooling, paid base assembly and failed revisions are excluded. At supplied filament cost of zero the estimate becomes NZ$623.81.

The model applies 15% GST to USD prices including freight at NZ$1.856944 per USD. NZD lines already include GST. Catalogue assembly prices for the power parts are proxies for loose-part sourcing. Recheck exact suffixes, stock, placement charges, lot sizes and actual shipping together. At fixed other costs the five bare panels must come in below about US$26.03. The power PCB and stencil each have only US$2 allowed.

Copy [quote.csv](quote.csv) outside the repository. Reconcile every [order](orders.csv) by group. Enter actual inclusive NZD, a supplier and dated supporting reference, and yes for all lots verified. Count any bundled fee once and document zero rows. Include all freight, minimums and taxes to one NZ address. Run `python3 c11/quote.py /path/to/copy.csv`. The checker rejects incomplete groups and totals of NZ$650 or more. It cannot authenticate evidence or check supplier availability.

## Reproduce the checks

From hardware/models/afx-1000c with the repository root on PYTHONPATH, use KiCad 9 with standard libraries and system pcbnew, ngspice, C++20, Python with NumPy, SciPy and PyMuPDF, Inkscape and OpenSCAD. Use normal Python with assertions enabled. The native PCBs are the routing masters. The power generator refreshes the schematic and parts contract only.

```sh
export PYTHONPATH="$(git rev-parse --show-toplevel)"
python3 c11_power.py
python3 c11_costs.py
python3 c11_spice.py
python3 verify_c11.py
python3 c11/bench.py --test
python3 c11_package.py /tmp/c11-review --meshes
```

Use an empty output directory. The package contains review plots for three boards, separate drill files, panel assembly data, orientation tables, a power schematic, A3 artwork, test stimulus, reports and checksums. Only the panel positions file is a placement list. Orientation tables give KiCad footprint origins and marked pads in mm, with Y increasing upwards. The insert origin is upper left, so its Y values are negative. Verify the overlay in the factory viewer. Do not infer feeder rotations from KiCad angles.

The [three PCB designs](checks.json) passed native electrical, layout and schematic parity checks. The audit also cross-checks the harness, actual panel positions, touch-pad mask and paste exclusions and via centres against numbered surface pad bounds. The export check matches 1,329 round plated holes and 24 plated slots to copper flashes on both outer layers, plus each marked pad to its board face. The 13 [print meshes](mechanical/print.csv) passed edge pairing at 546.4 g solid PLA including the coupon. The full engine passed 18 host tests. The rebuilt 832,900-byte C09 image matched the existing SHA-256. Linker warnings about RWX segments and newlib stubs remain for target review. Image identity cannot establish correct bootloader copying or runtime behaviour.
