# AFX-1000C · C51 power board

**Engineering hold.** The two-layer board is routed. This is a prototype candidate for review. Startup current, fault heating and recovery still need hardware evidence. Hold fabrication, orders, flashing and powered use.

[KiCad project](power/power.kicad_pro) · [Schematic](power/power.kicad_sch) · [PCB](power/power.kicad_pcb) · [Parts](power-smt.csv) · [Positions](positions.csv) · [Inspection card](inspect.svg) · [One-unit estimate](estimate.csv) · [Checks](checks.json)

**Historical timer mismatch.** These archived KiCad files show industrial-grade W.U5. The estimate and assembly lists use the commercial grade. Use the [C52 matched review](../c52/KIT.md) for the home assembly, including the revised W.R42.

## Why change the board

The switch used to start two separate timers. If the main supply stopped while the protection timer kept counting, the insert could get too little time to start again. [C50](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c50/README.md) addressed that with a narrow capacitor selection. A nominal 4.7 µF ±10% part can reach 5.17 µF before operating effects. C50 needed 4.10–4.90 µF.

C51 senses the same ON capacitor that controls the main supply. A separate voltage threshold tells the supervisor to restart its timer **before** the main supply can turn off. C34 is now a bypass capacitor. Neither its capacitance nor the ratio of two filters sets the restart timing. C1 still needs 0.80–1.20 µF effective over voltage, temperature and life. Other checks, including C38, still apply.

The audio path, C49 insert population, controller, firmware, case and wiring stay as in [C49 Home NZ](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c49/README.md). The power PCB and stencil change. Use C51 files together. The archive covers W only. The earlier power stencil, placement sheet and interactive W diagram are incompatible.

## Cost of one DIY unit

**NZ$797.79 including 15% GST and NZ$179.48 of delivery allowances.** This is NZ$160.17 above C10. On the original accounting basis, power adds NZ$75.31, freight NZ$62.03 and the audio and shared parts basket NZ$35.64. PCB and stencil costs save NZ$12.81. The shared basket now includes W.U14.

The change from C50 saves 22 cents. Remove the NZ$1.20 TI supervisor and add a fourth [TPS3808G18DBVR](https://www.lcsc.com/product-detail/C129330.html) to the audio order for NZ$0.98 more. The 16 December 2026 NZDT listing showed US$0.4576 at quantity one. R34 and C34 use spare parts from two existing lots. Price conversion uses NZ$1.856944 per US dollar before GST and rounds by order line. The board estimate assumes a fresh order at the original price for five bare boards. Replacing a previously purchased PCB or stencil would cost extra.

The estimate assumes free printer access, paid filament, owner assembly and qualifying free element14 delivery. Allow another NZ$29.90 if that parcel incurs freight. The other prices and pack sizes carry over from the [sourcing review](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c49/sourcing/README.md). Check stock, PCB pricing, cut tape minima and freight at checkout. Tools, owner labour, professional inspection, test fixtures and rework are excluded.

## Assembly differences

![C51 component-side inspection guide with opposite pin-one locations for U7 and U14](inspect.svg)

W has 100 surface-mount placements. Five centres move. W.U14 changes from SC-70 to SOT-23-6. R34, R35 and C34 move beside it. C9 moves 1.3 mm right and 0.5 mm down. The C2, C4 and C9 value fields now reflect the voltage ratings of the parts already in the order. The inspection card uses the actual pad centres. Positions use the lower-left origin with Y up. KiCad rotations require assembler confirmation.

Check the full ordering code as well as the marking. [TI's TPS3808 data sheet](https://www.ti.com/lit/ds/symlink/tps3808.pdf) lists AVW for the adjustable version at U7 and AVR for the fixed version at U14. Exchanging these parts changes both thresholds. An open R34 leaves CT floating, selecting 12–28 ms in place of 180–420 ms. Inspect R34 and both U14 supply connections before accepting a board.

## Restart evidence

- U14 pins 6 and 3 connect to PROTECTED, pin 2 to ground, pin 5 to ON, pin 4 through 100 kΩ to PROTECTED and pin 1 to DEADLINE. R35 pulls DEADLINE to PROTECTED. U13 inverts DEADLINE for the UV latch. U1 pin 1 remains isolated by R36. C51 leaves U7's STAR5 supervision separate.
- The [calculation](run.py) uses R3 and R4 at ±1.5%, 4.5 µA total ON leakage including the new SENSE input, up to 0.2 µA through R36 and 20 pF total at MAIN_EN including the probe. Allow 2 mV additional pin lag. Assume stable PROTECTED and RUN between 0 and 5.5 V with KILL inactive, no DUMP and initial pin tracking. The fixed supervisor's 1.7 µA SENSE current at 6.5 V is typical. Validate the total leakage at the actual bias.
- At 5% below the lowest falling threshold of U14, MAIN_EN remains at least 1.486 V, above the [TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf) 1.223 V maximum rising threshold. The fastest allowed RC decay takes at least 8.026 ms more to reach the 1.116 V falling limit. Allowing another independent 20 mV reference error at each device reduces these values to 1.446 V and 7.153 ms. That sensitivity allowance needs measurement. TI lists **20 µs typical** for SENSE to RESET under its test conditions. Check actual slow ramps, short pulses and timer cancellation.
- From a discharged start the model allows 180–474 ms to arm including the local reference sensitivity. Check the output swing and timing with 68.1 kΩ, up to 50 pF loading and 6.5 µA total leakage. TI specifies delay with 100 kΩ and 50 pF. A single 10 ms interruption after settling leaves ON above 2.13 V in the calculation.
- In the [36 pulse cases](switch.json) at 5.35 V, a 36 ms interruption with 0.8 µF left MAIN_EN at 1.075 V. With 300 ms delay, DEADLINE rose 308.469 ms after RUN returned. At 1.2 µF MAIN_EN stayed at 1.628 V and DEADLINE rose after 1.357 ms. In the latter case the main switch never crossed cutoff. The fixture models input voltages and an ideal timer. It cannot establish that downstream rails stayed up.

## What still needs to pass

| Test | Present evidence | What would block release |
| --- | --- | --- |
| Startup | [Copper extraction](copper.json) and [simultaneous load sweep](overlap.csv) give 2.193 A and 4.464 V at the boost input in the full-display stress case. | Only 59.6 mA to the provisional trip floor and 14.2 mV to the boost minimum. Reject current limiting, relay chatter or insufficient margin including ripple and uncertainty. The unchanged U4 can still start early in the [C49 ramp study](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c49/COLD.md). |
| Restart | All [768 load cases](trip.csv) and [64 finer runs](fine.csv) completed. All 128 normal charge and full-load cases avoided shutdown. | Check repeated taps, switch travel, both sides of READY, early and late timer states, loss of upstream power, backfeed, and simultaneous latch set and clear. Reject unexpected restart, lost fault memory or missed shutdown. |
| Shared ON failure | If ON stays between the two thresholds, U1 can conduct without U14 completing its delay. A short from ON to PROTECTED can defeat switch control. | Check contamination, a marginal RUN contact, stuck SENSE, CT and pull-up faults. Establish independent protection under sustained partial power. The timing proof excludes these faults. |
| Overload | The latest board shutdown across 64 cold 15 Ω faults moved from 342 ms to 465 ms in the fine energy runs. The branch stopped conducting above 100 mA by 36.6 ms on C51. [Energy runs](energy.csv) separate U15 interruption from the later shutdown. In 64 matched pairs, the longest span between first and last 100 mA crossings was about 11 ms on each design. Peak integrated load energy was about 12.9 mJ on each. | Measure actual U15 trip, temperature and load energy. The switch uses a behavioural limit and latch timer. The pass-energy estimate uses shunt current and ignores local storage. It cannot establish junction temperature. Check lower-current faults separately. No 43 Ω remote case latched within 150 ms. |
| Audio and fit | Signal circuitry and controls are unchanged. | Check physical clearance and stencil alignment. Check bypass on supply loss, audible switching, residual noise, headroom, distortion and latency with the display active. No hardware performance claim is made. |

### Why a lower trip setting alone is insufficient

The simulated 43 Ω fault sees about 4.63 V and dissipates **0.499 W** while present. That is a concentrated heat source if it occurs in one small part. The 150 ms window is a comparison point. It establishes neither a thermal limit nor the probability of this fault. At 4.8 V regulator target, the settled current stays below even the lowest screened trip threshold.

The [divider test](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c51_remote.py) uses the 128 installed shunt, gain, offset, comparator, reference and divider corners. Normal repeated recharge allows 336.05 µC above 95.03 mA per sliding 90 ms window. The conservative filtered bound is 106.70 mA. The weakest simulated 43 Ω response peaks at 111.00 mA. To preserve that recharge bound through all corners, R42 / (R41 + R42) must exceed 0.36098. To trip in every 150 ms fault case it must be below 0.33813. There is no overlap under these assumptions.

Keep the present divider pending a measured recharge envelope and a sustained-fault thermal assessment. A lower threshold risks interrupting healthy starts. Faults that draw the same current as normal operation need separate evidence such as local temperature or voltage. Firmware cannot protect the board before boot or after a processor failure.

## Reproduce and inspect

From the model directory with the repository root on PYTHONPATH, run `python3 verify_c51.py` using the project Python dependencies, KiCad 9.0.2 with pcbnew in /usr/bin/python3, and ngspice. The verifier regenerates the board in a temporary directory, checks pad nets and via spacing, compares the placement list and repeats ERC, DRC, schematic parity and a synthetic trace check. Add `--mesh --spice` to repeat the copper extraction and full simulations. Use `--archive` with a new ZIP path for a review copy. From this directory, `python3 run.py` reruns the [switch circuit](switch.cir).

[restart.py](restart.py) reads a single deep interruption starting with DEADLINE high. Use simultaneous local measurements with a header of `time_us,protected_mV,on_mV,main_en_mV,deadline_mV`. Include at least 1 ms before reset and after recovery. Maximum sample interval including clock uncertainty is 10 µs. Pass positive absolute channel error in mV, clock error in ppm and worst channel skew in µs, for example `python3 restart.py capture.csv --mv 5 --ppm 50 --skew-us 1`. Replace the illustrative uncertainties with instrument and fixture bounds. The checker requires certain reset before possible U1 cutoff and brackets the release between 180 ms and 420 ms plus 10 µs for output settling. A borderline interval needs review. The trace cannot rule out between-sample glitches. Observe STAR5, REG5, INSERT5, ARM_KEEP, UV_ARM, READY and KILL separately. Keep the 20 pF pin budget and validate differential probe loading. The included traces are simulated.
