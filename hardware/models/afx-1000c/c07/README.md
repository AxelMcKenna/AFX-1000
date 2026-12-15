# AFX-1000C C07  |  Two-range stereo insert

**Engineering review only. Hold fabrication and power-up.** The first build is estimated at **NZ$890.83 delivered including GST**, down NZ$680.87 from C06. Only NZ$9.17 separates this estimate from the limit. NZ$650 is unquoted allowance. The main performance costs are higher noise, reduced master peak level and less predictable touch response.

[Insert project](audio/insert.kicad_pro) · [Controller project](tile/tile.kicad_pro) · [Wiring](loom.csv) · [Panel](panel.csv) · [Order list](orders.csv) · [Cost sensitivity](cost-check.json) · [Level model](levels.json)

## Why change the architecture

At +4 dBu and 20 dB of headroom, the old output needed 17.37 V peak at the load. That dictated high bipolar rails. The high SNR target also drove a separate converter, drivers, clocks and quiet rails. Even deleting C06's entire power section left NZ$1,224.31 of spending. The useful engineering trade is to design for the mixer's send/return level first, then retain a separate higher-level master range.

- Use the [full-memory Seed3](https://daisy.audio/products/seed3) for its processor, memory and onboard TAC5242. Keep the F06 effects, sample storage and controls at 48 kHz, 128 frames. Drop the C05 external converter, its differential interfaces and the C06 six-rail supply.
- Use one external 24 V DC supply. The line driver runs on a quiet branch with AC coupling and a half-supply reference. A separate [5 V buck](https://www.pololu.com/product/2858) supplies the Seed, display and carrier. No custom switching stage on either board.
- Order two four-layer designs in full prototype lots. Fit one 100 × 100 mm insert and four 80 × 80 mm tiles. Add switches, LEDs, pots and an eight-electrode copper strip to a printed housing with hand wiring. Only two unique PCB designs, no individual emitter PCBs, and no production-volume discounts. Labour and wiring error risk both increase.
- Use a [US$7.95 touch module](https://www.adafruit.com/product/1982) and interpolate nearby electrodes in firmware. The eight-electrode strip needs tuning with the final overlay. The AS5600 and lever calibration stay. Use separate indicators for ring channels 93–95. Light distribution, feel and mechanical interchangeability with the original enclosure are unverified.

## What one unit buys

| Whole orders | NZ$ incl GST |
|---|---:|
| Seed3, storage, sensors, local interface | 136.17 |
| Insert components | 100.36 |
| Four control tiles, components | 54.13 |
| Panel, housing, I/O and mechanics | 130.68 |
| Isolated external supply, regulator and DC protection | 122.55 |
| Five of each bare board | 64.07 |
| Wiring and assembly materials | 80.00 |
| Delivery | 117.45 |
| Minimum quantities, fees and spare parts | 85.42 |
| **One complete DIY unit** | **890.83** |

USD prices use C06's NZ$1.856944/USD and 15% GST. NZD rows already include GST. Four supplier listings total NZ$156.72, including [SDIO breakout 4682](https://www.adafruit.com/product/4682). Prior project pricing totals NZ$84.11. Neither source establishes the checkout price. The order schedule covers all 156 fitted circuit positions. It counts headers with the wiring materials. The PCB estimate buys ten boards, with no resale credit. Allowances include consumables and print material. Assume existing tools, printer, suitable soldering/reflow equipment and unpaid DIY labour. No paid assembly, new tools, extra prototype spin or test equipment.

The **delivery and reserve are unchanged** from C06 at US$55 and US$40. Buying the parts, fabrication and materials leaves NZ$212.04 for both. Seek combined baskets for Seed3 and modules, ICs and passives, local hardware and supply, and both PCB lots. Confirm real quantities, payment costs and GST once. Avoid double counting freight already included. NZ$650 of allowances rising 10% gives NZ$955.83. Keeping C06's NZ$192.19 connector and assembly allowance gives NZ$1,003.02. The biggest purchasing risk is how much of the loom can actually be direct soldered. Get a delivered harness, fabrication and supply price before committing.

## Analogue path and limits

K1 is the B1 normally closed dry stereo path. Keep the hardware watchdog, independent bypass contact, rail checks and heartbeat-qualified permission. U33 adds midpoint supervision. D28 reads permission upstream of the coil, so it cannot diagnose welded contacts. D9 drives K2 and K3 together after dropping wet permission. Both gain networks have permanent feedback. In master, K2 parallels two 6.19 kΩ input-stage feedback resistors. In send, K3 parallels two 35.7 kΩ line-driver feedback resistors. The two inversions preserve polarity. U28 runs from 5 V, U29 from the protected 24 V branch. The midpoint is a bias node only.

| 1 kHz sine into 10 kΩ | Send / return | Master |
|---|---:|---:|
| Nominal | −10 dBV | +4 dBu |
| Loaded input gain magnitude | 0.2784 | 0.1392 |
| Loaded output gain magnitude | 3.469 | 6.937 |
| Estimated ceiling with 0.94 DAC limit | 3.26 V RMS | 6.52 V RMS |
| Peak level in dBu | +12.48 | +18.50 |
| Estimated headroom over nominal | 20.27 dB | 14.50 dB |
| Optimistic converter-only SNR at nominal | 86.4 dB | 92.1 dB |
| Original 20 dB headroom SNR goal | 102 dB | 98 dB |

The [Seed3 v2.1.0 datasheet](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf) gives DAC full scale as 1 V RMS. Input is described as both approximately 1 V RMS and 3.6 V peak to peak, which gives 1.27 V RMS for a sine. Test both interpretations. With an assumed 20 kΩ ADC port and 100 Ω DAC source, neutral gain correction is +0.30 or +2.40 dB. The passive RC model gives less than 0.04 dB endpoint deviation relative to 1 kHz. It excludes internal filters, component spread, active-stage errors, clipping and loading outside these assumptions.

The [E04](../../../electronics/audio_budget.py) 110/111 dB typical single-ended chip figures combine to 107.46 dB before allowing for nominal level, amplifier noise, rail noise and actual codec configuration. The nominal SNR estimates assume 1 V RMS ADC scaling. A larger ADC range can reduce SNR further. Software cannot recover ADC clipping, analogue noise, inter-sample peaks, or missing voltage swing. No transparent noise gate is assumed. Prefer the send loop, and set the source level using its loudest passages. For example, if true peaks are only 12 dB above nominal, raising the send by 4 dB and reducing return gain by 4 dB can improve effective noise margin while leaving about 4 dB of peak margin. Do this only after measuring actual levels. A +24 dBu master feed needs upstream attenuation.

## Assembly boundaries

Use [the loom](loom.csv) and [panel map](panel.csv). T0 is first in the SPI chain. T0–T2 use addresses 0x20–0x22. T3 omits U2. Each tile has 24 current sinks at approximately 3 mA nominal via 16.5 kΩ IREF. Use common-anode digits with P denoting the decimal point. The three digits span tile boundaries, so use the common 5 V LED rail and map segments by function. The open middle release-switch position selects echo. Never tie an unused expander pin to a rail. Use the square pad as pin 1. The mask opening over the TLC5947 exposed ground pad needs controlled paste and reflow. Confirm the stencil or manual paste process before ordering.

The [TLC5947](https://www.ti.com/lit/ds/symlink/tlc5947.pdf) uses 3.3 V logic and 5 V LED anodes. Verify cold-start blanking, current at low IREF, serial propagation and bus timing with all four boards attached. A full LED frame draws about 0.29 A in LED current alone. Allocate 0.50 A for the Seed, 0.35 A for peripherals, 0.30 A for the insert including coils and 0.35 A for the LED branch. These are planning allocations. Check the actual 3.3 V outputs, SD inrush, buck temperature and simultaneous peak current. Even at 1.5 A on 5 V and 80% conversion efficiency, the buck would draw about 0.42 A at 22.8 V before the separate line branch.

**Never feed 24 V to the Seed.** Pin 39 takes regulated 5 V. Keep the external certified adapter sealed. The wired low-voltage inlet, transient and reverse protection, fusing, cable ratings, thermal design, passive panel and case fit are provisional. The buck and offboard wiring require separate qualification. Retain a low-impedance return with digital currents kept away from the codec. Check for loops through the module grounds and service USB.

## Software and verification

Select the separate `PROFILE=c07` build from [F06](../../../firmware/full_engine/README.md) with the project's pinned libDaisy and ARM toolchain. Existing onboard and external profiles remain available.

```sh
make -C hardware/firmware/full_engine PROFILE=c07
```

The C07 profile holds dry for an extra 4.5 seconds at boot. The existing range state machine waits for dry contacts before changing gain. [Insert.h](firmware/Insert.h) applies four per-unit trims, a stereo-linked 0.94 sample ceiling and approximately 100 ms gain recovery. HI flashes for high ADC samples or output limiting. The display retains fault and calibration priority. [Strip.h](firmware/Strip.h) reads MPR121 baseline minus filtered values, rejects bad status and uses the existing weighted position estimator.

Start with the unity [Trim.h](firmware/Trim.h). After independent electrical approval, feed a stable nominal 1 kHz sine, effects off, both level controls at unity. Measure dry and neutral processed RMS into the same load in each mode. Record CSV columns `mode,channel,dry_v,wet_v` with one row each for master L/R and send L/R. Run `python3 firmware/calibrate.py measurements.csv` in this directory and rebuild. It rejects missing or duplicate rows, wrong test levels and corrections over 3 dB. Reset to unity before remeasuring. A single tone corrects amplitude only. Retest polarity, phase, both range endpoints and the entire audio band.

From the repository root, with KiCad 9 and its Python bindings, GCC C++20 and CMake available, run the following checks. The PCB files are the editable routing source. Schematic generators never reroute them. The insert generator imports the B1 pin contracts in b1-core.json and the tile generator derives its pin assignments from E18 and E20.

```sh
cmake -S hardware/firmware/full_engine -B build/full-engine-host -DCMAKE_BUILD_TYPE=Release
cmake --build build/full-engine-host --parallel 4
ctest --test-dir build/full-engine-host --output-on-failure
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c07_audio.py && python3 c07_tile.py && python3 c07_costs.py
/usr/bin/python3 c07_fab.py
python3 verify_c07.py
python3 c07_loopback.py ../../.. ../../../build/full-engine-host
```

KiCad 9.0.2 reported zero ERC, DRC, unconnected and parity issues on both designs. A separate check found no via centres within a 0.30 mm expanded bounding box of the SMD mask openings. All 16 F06 host tests and the separate insert, range, calibration and touch tests passed. An F06 host loopback using idealised 1 kHz scaling and opposing 1% channel errors reduced modelled errors of 0.22–2.49 dB to below 0.001 dB. The synthetic trims are never installed.

**Release remains blocked.** The target image, callback time, SRAM fit and physical performance have not been verified. Check part drawings, polarity, clearances and panel harnesses. Confirm the midpoint monitor over tolerance and rapid power loss, relay contact timing, pop levels, stuck controls, LED and SD noise, op-amp stability, crosstalk, THD+N, noise, loaded clipping and power-off bypass. Establish an acceptable noise limit with measurements before deciding whether the converter compromise is worthwhile.
