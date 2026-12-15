# AFX-1000C C08  /  Home stereo insert

**NZ$785.54 estimated for one complete DIY unit delivered in New Zealand with GST.** This is a design for evaluation. Hold fabrication and power-up until power protection, part fit and wiring have been reviewed. There is no assembled prototype, confirmed checkout or tested target image.

[Audio board](audio/insert.kicad_pro) · [Control board](tile/tile.kicad_pro) · [Loom](loom.csv) · [Panel](panel.csv) · [Order lots](orders.csv) · [Cost checks](cost-check.json) · [C07 baseline](../c07/README.md)

## Where the $105.29 went

| Cost in NZD | C07 | C08 | Saving |
|---|---:|---:|---:|
| External supply, conversion, input protection and filters | 122.55 | 53.64 | 68.91 |
| One full minimum PCB order per design | 64.07 | 46.98 | 17.09 |
| Audio components | 100.36 | 84.89 | 15.47 |
| Control board components | 54.13 | 50.31 | 3.82 |
| Seed3, storage, sensors and local interface | 136.17 | 136.17 | 0 |
| Controls, indicators, housing and hardware | 130.68 | 130.68 | 0 |
| Assembly materials and wiring | 80.00 | 80.00 | 0 |
| Delivery | 117.45 | 117.45 | 0 |
| Order minima, fees and spares | 85.42 | 85.42 | 0 |
| **Complete unit** | **890.83** | **785.54** | **105.29** |

The [Pi Shop NZ supply](https://www.pishop.nz/RPI-PSU-4W/) lists at NZ$19.50 with GST. The [24 V boost](https://www.pololu.com/product/5588) lists at US$4.75. NZ$24 is reserved for the low-voltage input, protection, filters and switch. The 5 V feed replaces the old high-power buck regulator. A small boost module now runs only the line stage. There is no extra power PCB order.

The [order file](orders.csv) includes LCSC product pages for the OPA1656, G6K relays, G33 supervisors, expanders and 30 switches. Prices use the lowest quantity bracket bought, including surplus switches. Check the exact relay suffix, contact orientation, origin, stock, supplier fees and shipping before purchase. The stock and price snapshots do not establish delivered availability. Keep the original TLC5947 price pending a stock check. Allow for the G01 and G25 separately. The resistor lot now includes two extra sense resistors. All 158 fitted PCB references are assigned once. Board quantities charge for five inserts and five tiles, using one and four respectively.

Of the total, NZ$158.02 uses supplier lists, NZ$71.42 reuses project pricing and **NZ$556.10 is allowances**. The comparison keeps NZ$1.856944 per US dollar, 15% GST on USD items including freight, and GST-inclusive NZD. Delivery is budgeted across suppliers at US$55, with US$40 extra for fees, order rounding and spares. It assumes owner assembly, access to a printer and soldering/reflow equipment. Paid labour, buying tools, another prototype spin and the rest of the DJ system are excluded.

- The subtotal before delivery and reserve is NZ$582.67. NZ$317.33 remains for those two items at the NZ$900 ceiling.
- A 10% rise in all allowances gives NZ$841.15. A 10% worse exchange rate alone gives NZ$827.79. Restoring the C06 assembly allowance alone gives NZ$897.73.
- If the two-layer tile proves too noisy, restoring the C07 PCB allowance adds NZ$17.09. If both this and the entire C07 power budget return, the total reaches NZ$871.54. Neither scenario proves compatibility of earlier hardware.

## Use and audio limits

Use a series insert with the mixer handling volume. Select the low range for −10 dBV nominal or master for +4 dBu. Avoid a parallel dry feed alongside this processed signal. The F06 engine and conversion add delay, so summing both dry paths can cause comb filtering. Use isolated RCA sockets and short leads. This revision retains the Seed3 65 MB configuration, onboard codec, effects, card, hardware dry path, controls and touch interpolation.

| At 1 kHz into 10 kΩ | Low range | Master |
|---|---:|---:|
| Nominal RMS | 0.316 V | 1.228 V |
| Predicted full signal with 0.94 DAC cap | 3.30 V | 6.61 V |
| Predicted headroom | 20.38 dB | 14.62 dB |
| Optimistic converter-only nominal SNR | 86.35 dB | 92.12 dB |

The [linear model](levels.json) assumes a 20 kΩ ADC port, 100 Ω DAC source and 1 V RMS codec scale. It excludes op-amp errors, codec filters, distortion, switching interference, actual source impedance and noise coupling. C07 predicted 3.26 and 6.52 V. The small increase reflects 36.5 kΩ feedback and a stronger 10 kΩ output discharge path. The same gain ranges and 48 kHz / 128-frame processing remain. No improvement in audible quality is claimed. If the actual ADC full scale is 3.6 Vpp, trim and noise estimates change. Software cannot undo analogue clipping, reproduce missing voltage swing or remove a ground loop.

## Electrical and mechanical review

Follow [loom.csv](loom.csv) for **C08 only**. J_BYP1 pin 2 is now **3.3 V**. The isolated DPDT pole A closes in process and opens in dry. The other pole closes D0 to ground in dry. An open enable loop pulls both manual resets down via R26. Never ground pin 2. Verify both poles, including an unplugged switch and an intermittent cable.

Keep the sealed NZ/AU 5.1 V 3 A adapter external. Use its captive lead with a dedicated 3 A sink and no PD or data. Keep the service USB supply isolated from VBUS. Never connect 24 V to the Seed. The boost module lacks reverse and short-circuit protection. The low-voltage harness, fuse, soft-start limiter and reverse blocking are proposed requirements with a pooled allowance. Exact protection hardware and trip behaviour remain open. Check inrush, voltage drop, capacitor surge ratings, fault energy, temperature and cable ratings before release. Place the boost away from the analogue path and keep its switching loop compact.

Allow 0.50 A for the Seed, 0.35 A for peripherals, 0.30 A for the insert and 0.35 A for indicators on the 5 V side. At 20 mA line-stage load, 24.96 V, 70% efficiency and 4.75 V input, the boost adds 0.15 A. This puts steady input near 1.65 A. Verify actual startup and peak currents, including the Seed 3.3 V regulator, SD and all LEDs.

The [DC check](supply.json) assumes 4.75 V **after** cable, protection and F1. The two 10 Ω stages and a 0.6 V diode allowance give 22.04 V at A24 at the low boost corner. U26 now measures 5 V through a divider. U32 measures the biased input reference, now roughly 2.67 V at 5.1 V despite the legacy VREF_2V5 net name. U33 monitors the output midpoint. Estimated release margins are just 61, 53 and 244 mV respectively. Check real thresholds and ripple under load. The midpoint can remain charged during a rapid boost failure. Test loss of either rail, bypass timing and relay transfer with the other rail still present.

T0 through T3 use [the channel map](panel.csv). Follow the C07 panel and touch construction with the new boards. Omit U2 only on T3. Two layers and ground fills on both faces replace the four-layer tiles. Place the tile origins at (10,10), (94,10), (10,78), (94,78) mm and the audio board at (184,10) within a 334 × 157 mm envelope. Only bare board outlines and 4 mm minimum spacing are checked. Confirm socket clearances, harness lengths, fasteners, Seed carrier, filter loop, booster, control depth and case fit in a physical mock-up. Check four-board clock and data integrity, 400 kHz I²C pull-ups, LED blanking and touch sensitivity with the overlay fitted.

## Startup and firmware

Select `PROFILE=c08` in [full_engine](../../../firmware/full_engine/Makefile). It shares the C07 DSP code and uses a separate [trim file](firmware/Trim.h), 7.5 s startup hold and 550 ms rearm interval. The 20 ms feedback fault window after permit is unchanged. Never transfer calibration coefficients between units. The C07 profile keeps its own timing and calibration.

The [ngspice model](startup.cir) uses a clamped voltage source in place of a real op-amp and assumes a muted grounded DAC. It examines one channel. [The 24 cases](transients.csv) vary relay closure time, gain, rail ramp and the three capacitors together by ±20%. With a 20 ms ramp and nominal capacitors in master at 6 s, the output step magnitude drops from approximately 2.20 V on C07 to 0.775 mV. The largest 7.5 s step in this sweep is 0.71 mV. Contact bounce, asynchronous power, leakage, saturation recovery, codec bias and switching with music are outside the model. Test actual transients into a dummy load first.

After electrical approval, use the C07 measurement procedure for all four channel/range pairs. Run `python3 -m c08.firmware.calibrate measurements.csv` here, with columns `mode,channel,dry_v,wet_v`. A trim greater than 3 dB is rejected. Check THD+N, idle tones, response, noise, LED activity and clipping in both ranges before using speakers.

## Reproducing the review

From the repository root with KiCad 9, its Python bindings, ngspice, CMake and a C++20 compiler installed, run the following. The KiCad PCB files are the editable routing sources. Schematic regeneration does not route them.

```sh
cmake -S hardware/firmware/full_engine -B build/full-engine-host -DCMAKE_BUILD_TYPE=Release
cmake --build build/full-engine-host --parallel 4
ctest --test-dir build/full-engine-host --output-on-failure
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c08.py && python3 c08_costs.py
/usr/bin/python3 c08_fab.py
python3 verify_c08.py
python3 c07_loopback.py ../../.. ../../../build/full-engine-host c08
```

KiCad 9.0.2 passed ERC, all-track DRC, connectivity and schematic parity for both boards. The via screen checks 0.30 mm expanded mask boxes. The 16 host tests passed. Synthetic 1 kHz loopback in both ranges matched to within 0.001 dB after calibration. No ARM target build, memory/timing verification, physical assembly or measured performance is included.
