# AFX-1000C · C49 Home NZ

**Engineering hold. No orders, fabrication, flashing or powered use.** C49 changes two fitted parts together. It keeps the C48B controller, C47B insert and C45B S2 power PCB layouts, display allowance and signal path. Use the [C49 firmware profile](firmware/README.md) for review. It corrects a timer rollover that can falsely latch dry bypass on C44 and detects stalled knob scans. See [release lever calibration](firmware/README.md#release-lever-calibration) for the revised feel near home, save checks and recovery after a magnet repair. Confirm the pair by inspecting the parts and records. The silk alone cannot distinguish this version.

[One-unit order](orders.csv) · [Power SMT](power-bom.csv) · [Positions](power-positions.csv) · [Hand assembly](non-smt.csv) · [Calculation report](checks.json) · [Display current and audio checks](DISPLAY.md) · [Cold-start check](COLD.md) · [Startup alternatives under review](sequence/README.md) · [Regulator and timer tests](sequence/regulator/README.md) · [Probe locator](cold-probes.svg) · [Supply card](supply.svg)

## Fit as a pair

| Location | C49 part | Inspection |
| --- | --- | --- |
| W.R38 | [RT0805BRD07100KL](https://nz.element14.com/yageo/rt0805brd07100kl/res-100k-0-1-0-125w-0805-thin/dp/3496713) | 100 kΩ, 0.1%, 0805. Confirm reel and measure before fitting. Allow ±0.2% total including drift. |
| A.C500 | [35YXF47MEFC6.3X11](https://www.lcsc.com/product-detail/C88836.html) | 47 µF, 35 V radial, 6.3 mm body, 2.5 mm pitch. Positive pad 1 to +5V. Check clearance, lot age, leakage and impedance. |

Keep A.C51 and A.C54 at 100 µF. Keep the audio coupling parts and their leakage screens unchanged. C500 uses the fifth of ten 47 µF parts already budgeted. Check stock before committing to this older series. Qualify any alternate independently. W.U5 remains LTC6994CS6-1#TRMPBF, guaranteed timing from 0 to 70 °C. Label both subassemblies **C49 HOME NZ**. Use only the matched archive for inspection. The older assembly map and screen in the repository describe other populations.

## What improves

The lower insert switch limit reduces demand if the insert and boost converter both recharge while the display is bright. At 4.845 V on W.J1 the [1,120 supply cases](source.csv) give these worst values with equal leads. The [display sweep](overlap.csv) includes a full 350 mA. No dimming is assumed.

| Both branches limited | Previous home build | C49 |
| --- | ---: | ---: |
| W.U15 ceiling | 456 mA | 305 mA |
| Input demand | 2413 mA | 2193 mA |
| Margin to estimated 2.252 A breaker floor | −161 mA | +60 mA |
| Boost voltage relative to 4.450 V | −15 mV | +14 mV |

**The remaining margin is small.** The breaker floor is an estimate. Switching ripple, load edges and actual trip spread can consume it. Ordinary lit recovery still calculates to 1.892 A. At an assumed 4.45 V converter input, two of the [24 independent cold ramp combinations](startup.csv) exceed the same current reference, both assuming a 1 ms rise into 108 µF. The largest is 2.489 A. The [rising-input check](COLD.md) shows why fast REG5 ramps need particular attention before the input has settled. W.U1 limits current during startup. These cases need measured ramp and thermal checks even though the modelled post-start overlap fits.

![C49 adapter fixture and recovery estimates](supply.svg)

## Why the capacitor changes too

[TPS2553-1 equations 1 and 3](https://www.ti.com/lit/ds/symlink/tps2553.pdf) give 233.9–303.5 mA across 99.8–100.2 kΩ. Verify the provisional **230–305 mA** window on hardware. With 95.03 mA already drawn, the old charge budget takes up to 4.98 ms at 230 mA. W.U15 can latch after 3 ms. Changing R38 alone risks a failed start.

For C49, 47 µF at +20% plus 5.17 and 0.22 µF gives 61.79 µF. Allow 65 µF on the insert plus 0.12 µF at W.C35. Charging through 5.17 V takes 2.494 ms in the constant-current bound. Limit excess charge above 95.03 mA at the shunt to **336.05 µC in every sliding 90 ms interval**. With the inherited 32.35–40.76 ms time constant the accumulated filtered bound is 106.70 mA, below the 118.5 mA lower monitor threshold. Verify both continuous limiting and repeated recharge.

The [LTC4411](https://www.analog.com/media/en/technical-documentation/data-sheets/4411fa.pdf) requires at least 4.7 µF at its output. A smaller C500 reduces energy storage by 53% at the same voltage. If the capacitor alone supplies a 61.63 mA coil step for 20 µs, 37.6 µF loses 32.8 mV before ESR. An illustrative 0.4 Ω adds 24.7 mV. Measure the actual impedance and rail response at cold and hot limits, including ageing. Check relay pickup, chatter, reset, local rail stability, wet/dry pops and the audio noise floor with display and coils switching. Preserving the signal circuit does not establish measured audio performance.

## Failure and recovery

The [768 ngspice trials](trip.csv) vary protected supply, upstream bank, monitor threshold, filter, switch delay and current limit independently. The [64 finer runs](fine.csv) agree on latch state. The largest timer or KILL shift is 17.2 µs. These are deterministic behavioural fixtures, so the fractions below are not field probabilities.

- All 128 normal inrush and full-load cases stayed enabled. Maximum modelled continuous limit time was 2.338 ms.
- A 2 ms, 15 Ω connector fault from the normal preload latched in 32 of 64 runs, all at the lower limit. The earlier population cleared that pulse. The switch timer stays below 3 ms, but the separate protection logic can still latch. An overloaded preload latched in 40 of 64. Check real dips and resets with a qualified fixture. Reject shutdown during normal transitions.
- All 128 sustained 15 Ω and 18 Ω idle connector faults latched within 24.3 ms. All 33 Ω and 34 Ω remote cases latched within 107 ms. Only 48 of 64 at 36 Ω, 32 of 64 at 39 Ω and none at 43 Ω latched within 150 ms. Lower-current heating remains a release concern.
- The [128 isolated decay cases](crossings.csv) give at most 1.292 ms to the entry monitor and 23.520 ms to the local threshold with up to 100 µA backfeed. Local charge uses the conservative remaining 59.83 µF. [Coil release estimates](release.csv) exclude bounce. Measure both poles and contact settling under real supply loss.

For one serial, copy [screen.csv](screen.csv). Use all nine temperature and voltage combinations. Record values and positive absolute uncertainties, mounted shunt transfer, actual R38 including drift, U15 limiting current, effective insert charge and longest uninterrupted limit time. Use the [screen checker](screen.py) with `--measurements my-unit.csv`. Blank and previous-version records must fail. Retain raw captures and the full assembly, controller, adapter, dropout, thermal, audio and firmware review. No hardware readings have been recorded.

## Check repeated recharge

For a normal start from a discharged insert with at least one current-limit event, use the [offline trace checker](recharge.py). Export simultaneous samples with header `time_us,r39_mA,u15_mA,local_mV`. Measure signed currents separately at W.R39 and the W.U15 output. Positive current flows into the insert. Measure the local +5V at A.C500. Capture the entire sequence, including bounce and restart attempts, from below 200 mV through at least 204 ms of stable recovery. Include faster edge captures and independent comparator and logic traces.

Run `python3 c49/recharge.py --trace start.csv --error 1 5 50` from the model or extracted root. Replace the example uncertainties with the larger absolute error of the two current channels in mA, rail error in mV and clock error in ppm. Bound probe alignment, bandwidth and intersample excursions in the errors. Keep the maximum interval including time error within 5 µs.

The screen counts positive excess at the larger endpoint of each interval, retains the whole boundary interval and pads the window by 5 µs. It counts uninterrupted U15 current potentially at or above 230 mA as possible limiting. Uncertainty can therefore flag a valid start for closer inspection. Check captures without limiting, partial discharge starts, reverse flow and actual comparator margins separately. A passing trace cannot establish causality or exclude unrecorded glitches.

## Delivered cost

**[Stock and price update](sourcing/README.md)** · Refreshing the eleven TI prices raises the reference estimate to **NZ$796.33**. Two of the original ordering codes lack confirmed supply across TI and Mouser. NZ$769.90 requires three Mouser restocks. The estimates below and the workbook retain the original C49 basket.

**Reference basket of NZ$792.03 for one DIY unit including GST and delivery allowances**, subject to a qualifying combined NZ order. The 16 [element14 lines](element14.csv) total NZ$68.58 before GST, NZ$2.58 over the [free delivery threshold](https://nz.element14.com/help/delivery-information). Confirm UK stock, single eligible delivery, AU/NZ SC0523 supply and checkout charges. The same basket with NZ$29.90 freight is NZ$821.93. The [listing snapshot](offers.csv) is dated 16 December 2026 NZDT. The order includes paid minimums and filament with free printer access. Owner labour, tools, professional inspection and rework are extra.

Compared with C10 at NZ$637.62, power adds NZ$71.19, delivery NZ$62.03 and audio NZ$34.00. PCB lots and stencil save NZ$12.81. The net increase is **NZ$154.41**. The C49 pair itself saves eight cents. The R38 cut tape costs NZ$1.81 in place of NZ$1.89 and the C500 substitution needs no extra pack.

### Replace the freight allowances

[Download the one-unit workbook](costs.xlsx) to compare C10, C48B and C49 and update the estimate. The 165 parts and service lines total **NZ$612.55** including NZ$153.72 of allowances. Delivery adds NZ$179.48, bringing all allowances to **NZ$333.20**. Prices and stock are snapshots. No checkout or order has been submitted.

| Source | Parts and services incl GST | Freight incl GST |
| --- | ---: | ---: |
| element14 NZ | $78.87 | $0.00 conditional |
| Mouser NZ | $4.97 | $30.00 allowance |
| TI | $23.21 | $32.03 allowance |
| JLCPCB, LCSC, Daisy, Pololu, Bits4Bots and other supplies | $505.50 | $117.45 shared allowance |

Enter GST-inclusive NZD **lot totals** excluding shipping in the blue Parts cells. Use one combined delivery amount per source in Freight, including any surcharges. Blank means unknown and zero means confirmed free or already included. A partial set of shared freight quotes reduces the remaining allowance first. The workbook keeps at least NZ$117.45 for this group until all six entries are present, then uses their sum. Confirm that the subtotal at element14 qualifies after discounts and that the UK shipment is eligible. An actual freight entry overrides its threshold estimate.

Mouser is worth consolidating only if all three parts can move for less than **NZ$34.97 delivered** with the rest of the basket unchanged. On 16 December 2026 NZDT the NZ element14 listing for [A.D24](https://nz.element14.com/stmicroelectronics/stps2l40af/schottky-rect-single-2a-40v-do/dp/3129878) offered five STPS2L40AF for NZ$6.67 including GST, compared with NZ$2.16 for one. No exact listings were found there for [W.R6](https://nz.element14.com/search?st=CRCW25128R20FKEGHP) or [W.R14](https://nz.element14.com/search?st=RT0805BRD0793K1L). Moving the diode alone adds NZ$4.51 and leaves the parcel. Preserve the pulse rating and timing tolerances. [TI charges shipping at checkout](https://www.ti.com/en-us/support/faqs/shipping-tracking/combined-shipment) and ships separate orders independently.

## Rebuild

From the repository model directory with the repository root on PYTHONPATH and the C48B toolchain, use fresh output paths. The full run requires KiCad 9, ngspice and Inkscape. To regenerate the workbook separately from the three order sheets and C49 cart, install XlsxWriter and run `python3 c49_costs.py /tmp/C49.xlsx` from the repository model directory. Extract and check SHA256SUMS before review. The archive retains original board directory names and includes updated schematics, map, order sheets and bench records.

```sh
python3 verify_c48.py --review /tmp/afx-c48 --mesh
python3 verify_c49.py --mesh --spice --review /tmp/afx-c48 --archive /tmp/AFX-1000C-C49-HOME-NZ.zip
```
