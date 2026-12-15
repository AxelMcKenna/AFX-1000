# C33 · Release record

**Hold PCB orders and powered use.** No hardware results, supplier approval or independent sign-off are recorded. Preserve the date, serials, part lots, firmware hash, equipment and calibration, temperatures, load, raw data and photos. Apply measurement uncertainty against the limit. Record each finding, corrective action and retest.

## C33 sourcing and placement review

- [ ] Reconcile [every reference](manifest.csv) with the released drawings, reel labels and approved lot quantities. Confirm 91 shop placements, USB shell tabs, setup and hidden-joint inspection. Record the tape orientation for W.U5 LTC6994IS6-1#WTRMPBF (LTFCV). Verify W.U15 latch-off and W.U2 current limit by full order code and controlled functional test.
- [ ] Measure W.R22 12.6 kΩ and W.R23 11.3 kΩ on separate labelled strips before placement. Match lots and retain 0.2% total error including temperature, ageing and soldering. Keep W.R21 at 10 kΩ. Record actual OV_IN loading, delay and probe capacitance. Include sense delay in the 1 µs shutdown test.
- [ ] Resolve A.D24, W.R6, W.R14, W.C7, W.C8 and the panel reservoir with supplier part numbers, fit, leakage, pulse, thermal and working voltage checks as applicable. Verify A.C22–27 as 0603 X7R. Confirm pitch and polarity on all radials. Screen A.C502 to ≤10 µA. Screen A.C414 and A.C434 individually at operating bias and temperature to ≤0.30 µA. Record leakage versus time, measurement floor and rejection count. Reject insufficient yield and repeat recovery measurements with the fitted pair.
- [ ] Recheck minimums, stock and freight including each extra parcel. Reject any substitution until reviewed. The 106 distributor lots are a snapshot. Factory parts require separate confirmation even for identical part numbers.

## Loose harness acceptance

Use the [two-page meter sheet](harness.html) alongside the [wiring card](wiring.html). The screen applies to **six separate unconnected harnesses** with both ends clear of all boards. It covers 21 paths and 34 within-plug pairs. Keep them physically separate until checked. Verify labels and pin 1 against the connector drawings. Keep W.J24 cavity 2 empty and inspect for loose strands. Never apply a high-voltage insulation tester to assembled electronics.

- [ ] Confirm each pin reaches its labelled end, including the separate P.J4 returns. A continuity check catches gross miswiring. For resistance qualification use a calibrated four-wire measurement from a mated test header to the exposed tail. Subtract only fixture resistance outside the intended path. Record temperature, range and uncertainty. Include a gentle flex and reject intermittent contacts. Verify installed warm drops separately.
- [ ] Each upper limit in **mΩ** uses 60, 96 or 154 mΩ/m for 22, 24 or 26 AWG, a 20 mΩ mated contact and 4 mΩ for terminations. This is a preliminary path budget. The same method is extended to the P.J2 signal lead. A room-temperature pass cannot guarantee warm resistance.
- [ ] With conductors separated, check each listed pair using a low-voltage meter. The proposed **1 MΩ** lower screen is for gross leakage in loose wiring. Enter the verified numeric lower bound for an overrange indication and its absolute uncertainty. It cannot certify material insulation ratings. Reinspect all connections for bridges, pinch points and clearance after installation. Joined ground paths invalidate this loose-wire test.
- [ ] Record the worst reading, positive absolute error in the listed unit and raw evidence ID in a copy of [harness.csv](harness.csv). Check calibration and evidence separately. Quote the measurements with board service if needed. The estimate assumes owner instruments. Repeat for any reworked wire.

```sh
python3 c33/harness.py --template /path/to/new-unit.csv
python3 c33/harness.py --check /path/to/new-unit.csv
```

- [ ] Attach the [local heating assessment](protection.md#where-heat-can-appear) for each plausible site. Retain the 2.358 W steady branch envelope and separate series-contact review. Record actual limits, margins and uncertainty. Escalate any local hot spot or missing evidence for redesign before use.

## Controller permission tests

- [ ] Record the [C33 image identity](firmware/build-check.json), toolchain, bootloader, module revision and supply conditions. Obtain independent clearance for the low-energy fixture. Check D13, D26, D28, the manual poles, U24.9 and the actual K1 contacts together. Use an isolated logic emulator for abnormal feedback cases. Never drive an active output externally.
- [ ] Confirm the initial 12.5 s hold, eligibility and 550 ms rearm. Confirm a low D28 before D26 rises and acknowledgement before the 20 ms timeout across clock phases. Check callback worst-case load against 2,400 µs at 48 kHz with 128-frame blocks. Record deadline misses and any lost control scans.
- [ ] Exercise D28 high before request, high only at callback entry, missing, late, falling and bouncing after permission. Verify no fresh D26 rising edge on feedback rebound. If the request stays active require a latched fault after 20 ms of observed loss. Verify dry switch pole skew, rearm delay and fault persistence across control outages and mode changes. A stuck-high while idle must latch after the clearing interval.
- [ ] Independently review a physical D28-to-supply short, D26 stuck high or low, MCU reset and the actual transfer of both channels during supply loss. The relay gate can be energised by a forced D28 even while the controller reports a fault. Keep the hold until the physical fault response is resolved. Record clicks, leakage and dropout against the stereo limits below.

## C32 partial power review

The C33 matched set and criteria below take precedence over older assembly lists. Follow the [relay map](../c32/relay.svg) and [component locator](assembly.html). Disconnect all sources and verify capacitor discharge before attaching insulated leads. Use a separately reviewed, current-limited low-voltage fixture with independent shutdown for any future measurements. Do not connect an external source to a live logic output. Review absolute limits, reverse paths and current containment first.

- [ ] Identify U35 as TI SN74LVC1G17DBVR in DBV SOT-23-5. Match top code to reel, pin 1 upper left and isolated. With all sources removed verify the U35.5 and C33.1 supply is +3V3, U35.3 and C33.2 are ground, U35.2 receives U24.9 and U35.4 feeds R30. Confirm 10 kΩ at R29, 3.9 kΩ at R30, 34 kΩ at R31 and R56 and 1.5 kΩ at R55 before placement. C19 limits on the U35 5 V supply do not apply to C32.
- [ ] Verify D28 is a pulled-down input. At U24.9 require low ≤0.20 V, high ≥2.70 V with the actual cable. Measure U35.2 relative to U35.3, account for ≤100 mV combined noise and error, and check both Schmitt thresholds across local voltage and temperature. Check 15 µA total positive leakage, ≤150 pF and ≤0.40 V in 5 µs on release from 3.60 V with U24 undriven. Check total Seed regulator load and transients with C33 and the panel lit.
- [ ] Measure U25 and U27 rising and falling thresholds locally and verify CT/RESET timing. Check worst startup across repeated slow ramps, dips, load edges and both hot and cold limits. The calculated G33 rising limit leaves only 6.05 mV at 3.20 V. Budget all tolerances and noise. Require margin across observed and specified corners before accepting the supply.
- [ ] Check U27.5 with U27.6 off, U26.5 with U26.6 off, both RESET pins, USB and external audio clamps. Include U32, U33, U34, U37 and VREF. Characterise partial rails, MOSFET Miller coupling and leakage from all sources. With U35 and U27 undriven the static ≤0.40 V gate criterion allows 11.74 µA total source leakage. Obtain bounds or revise the circuit. Check for phantom power, false wet selection and unintended restart.
- [ ] Capture U26.5, PG_OK, U24.1/.9, U35.2/.4/.5, U27.1/.5/.6, Q1 gate relative to source, drain, coil current and both poles on commanded and manual bypass, stalls, supply loss and recovery. Require settled wet gate ≥2.50 V. Check U27 asserted against U35 high with ≤1 mA static sink and ≤0.40 V clamp. Measure flyback and actual peak stress on D1 and Q1. Check contact release and bounce on live and muted inputs. Confirm the [shutdown analysis](README.md#power-loss-and-restart) over actual rail trajectories.
- [ ] Measure coil and other insert currents separately at the highest rail and coldest intended temperature. Check ≤300 mA combined after charging. At the 0 °C winding stress point use ≤115 mA for electronics with all relays engaged. Check the 125 mA charging limit separately with the coils off. Verify hot pull-in, cold release, retention and heating.

### Gate assembly and fault cases

- [ ] Follow the [gate map](../c32/gates.svg). Inspect both AOS AO3400A parts against their reel and pinout. Check X0 and the lot code. Measure C34 and C35 at operating bias and temperature, 8–12 nF effective each. Verify R30 within ±1.5% and R31, R55, R56 within ±0.2% including drift. Distinguish A.C35 (10 nF) from W.C35 (100 nF).
- [ ] Verify active gate leakage ≤1 µA total per node and high-impedance source leakage ≤11 µA across temperature, including U35, U27, GPIO, contamination and wiring where applicable. Observe gate relative to source on both Q1 and Q2, the corresponding drains, current and actual contacts. Account for driver resistance and leakage at intermediate rails. Verify that a coil cannot remain powered with a floating gate. The calculated passive fall can exceed 2.3 ms before mechanical travel.
- [ ] On the approved independent fixture sweep power loss, start, recovery, reset, manual dry and gain changes. Measure actual injected charge at drain transitions and gate peaks with fast low-capacitance probes. Investigate excursions above 0.40 V on nominally low gates. Reject any false pickup, inadequate coil current, early change of gain while wet or delayed release. Confirm gate drive ≥2.50 V when on. Verify ≤250 µs from PG_OK falling to Q1 gate ≤0.40 V including ringing. Check the independent clamp separately. This is an allocation within the full fault limit.
- [ ] Check D14 high ≥2.70 V and low ≤0.20 V, peak charging current, partial-power injection and boot pull states at the actual Seed. Confirm the 20 ms dry wait and 30 ms gain settling window with both K2 and K3, including rapid toggles, brownout and watchdog reset. Verify K1 remains dry throughout range transfer.

### Logic supply capture

Use four synchronised differential channels with a common time reference. Measure P.A1.38 at the module before its socket relative to P.A1.40 and each A.U25, A.U27 and A.U37 SENSE pin 5 relative to its own ground pin 2. Check U35 separately. Capture **at least 50 ms** continuously after the supply settles, at ≥100 ksample/s per channel. Export the following header and columns in volts, with time in microseconds.

```csv
time_us,seed_V,u25_V,u27_V,u37_V
```

Run [restart.py](../c32/restart.py) with a positive bound on each channel's absolute error. Replace the example 2 mV with the measured uncertainty. The script counts that bound twice when checking source minus local voltage.

```sh
python3 c32/restart.py --capture restart.csv --error-mv 2
```

Require 3.260–3.600 V at the module, 3.200–3.600 V locally and ≤44 mV total loss including uncertainty. Qualify the normal allocation of ≤50 mA on the panel plus ≤10 mA in the insert on +3V3. Measure contact resistance and separate the positive feed drop from return offsets and ripple. Use the [model](README.md#logic-supply-distribution) to check those assumptions individually. Repeat with the display active, all controls, cold and warm starts, full processing and relay switching. Independently inspect wideband records for dips. Capture each reset output and SENSE through the full ramp and recovery to prove actual start and release. A steady voltage screen cannot establish reset timing.

### Wet to dry fault recording

Use [dropout.py](../c32/dropout.py) for sustained faults on a separately approved fixture. Make two matched recordings for each condition and repeat with the fault at different audio block and heartbeat phases. Keep the power sequence, fault slew, load and temperature fixed. For each record set time zero to the measured fault threshold crossing, before propagation delays. Bound threshold uncertainty, trigger skew and alignment in microseconds. Reject any unbounded timing reference. Capture from at least 1 ms before to 15 ms after, extending both ends by that uncertainty, with ≤1 µs between samples. Retain the full bandwidth captures and inspect intersample peaks and delayed reclosures.

1. Independently sense each contact on an isolated test load. Export `time_us,left,right,gate_V` with pole states `wet`, `open` or `dry` and Q1 gate-to-source voltage. Confirm wet before the fault. Both poles must settle dry and the gate must settle ≤0.40 V within 5 ms including uncertainty. A later reopening moves the settling time. Investigate all bounce.
2. Remove contact instrumentation that could inject a test signal. With the normal load and zero input, export `time_us,left_mV,right_mV` from the two outputs. Use the calibrated zero reference and retain DC shifts. Both absolute peaks including uncertainty must stay within 5 mV.
3. Replace the sample uncertainty values below with measured upper bounds. The script tests sampled values only. Independently verify fault timing, power trajectories, contact discrimination, ringing, absence of chatter, recovery and live-input audio.

```sh
python3 c32/dropout.py --contacts contacts.csv --audio outputs.csv --skew-us 10 --gate-error-mv 5 --audio-error-mv 0.5
```

### Eight settled states

Use a copy of [sequence.csv](../c32/sequence.csv) on the approved fixture in manual dry bypass. The first three binary columns identify which of the 3.3 V, insert 5 V and line 24 V sources are present. A disconnected rail must remain unforced so that a second source cannot hide backfeed. Record local voltages at U24.14, U27.6 and A.C54.1 relative to their own returns, D28 at U35.2 relative to U35.3 and Q1.1 relative to Q1.2. Use one row per settled combination. Confirm actual routing on each K1 pole independently and use 1 only for a verified dry path. Record a conservative positive uncertainty in mV and an evidence reference to the raw data for each row.

Use 3.20–3.60 V, 4.75–5.25 V and 22.10–24.96 V as local fixture screens for the three powered rails. Require −0.10 to 0.20 V on disconnected rails after discharge and −0.10 to 0.40 V for D28 and the gate in manual dry. These are engineering screens. Check rated limits and narrower system requirements separately. The script checks settled voltages and reported contact states. It cannot validate evidence, transients, leakage currents or thermal safety.

```sh
python3 c32/sequence.py --measurements /path/to/recorded-sequence.csv
```

## Before a prototype order

- [ ] Check the [matched set](README.md). Apply the [C19 inspection and qualification plan](../c19/TEST.md) and [C20 mechanical trials](../c20/TEST.md) including their component checks. Use the C21 panel with 163 factory placements, C33 firmware with the C15 cold hold, C32 insert with TI SN74LVC1G17DBVR at U35, C33 power, [wires](wires.csv) and [orders](orders.csv). This record supersedes earlier budgets, W circuitry, startup estimates, supply limits and stencil choices. Retain the stereo acceptance limits. Review all board plots independently with the vendor including through slots, drills, paste and panelisation. Record review of all 91 W placements and both hidden packages per the [service scope](service.md).
- [ ] Complete a copy of [quote.csv](quote.csv) with evidence for one complete build including GST, all minimum lots, assembly, inspection, materials and delivery to New Zealand. Verify the actual records and decide on the delivered price. NZ$650 is a target. A validated quote grants no authority to order.
- [ ] On a rated USB-C sink fixture with the intended sealed 5.1 V 3 A adapter and its captive lead, sense at the receptacle pads. Check no load through the recovery peak and up to the 2.88 A upper breaker estimate, steps, ripple, connector temperature, line range and warm operation. Keep mains equipment sealed. Qualify **4.845–5.355 V** including uncertainty and transients. Recalculate for any excursion. A 4.750 V input fails the modelled latch floor. Verify current advertisement and any higher measured startup demand before use.
- [ ] Check A.F1 1206L075/16WR on a coupon after intended reflow and hot soak at 300 mA. Use four-wire measurements. Require ≤200 mΩ including uncertainty on the finished insert. The 290 mΩ corner loses the minimum rail by 5.53 mV. Confirm derating and trip behaviour. Verify timing and supervisor resistors over temperature. Verify U4 capacitor effective values at bias, inductor saturation margin and resistor tolerances over temperature.
- [ ] Independently review regulator stability, switching loops, thermal paths and single faults. In particular, an open R17 can drive excessive output. A current-limited converter may sustain a fault below the A.F1 trip current. Establish safe disconnection or revise protection before release. Review W.U1 trip limits and W.U2 fault response at actual component corners. Do not assume a fuse clears either fault.

### Insert supply review before committing to the C33 supply

- [ ] Trace every single fault with an independent reviewer. Include an open or short at R17/R18, a loose insert plug, sense divider opens, a shorted bank capacitor, loss of reference, a failed output switch, disconnection of the common ground, U8 state loss, comparator saturation, stuck KILL, EN leakage and backfeed. Include resistive faults that keep REG5 above the trip point. U15 protects only its downstream path. The main latch monitors voltage and READY. Establish current, temperature and safe exposure bounds at each fault or revise the design.
- [ ] **Unplug W.J1 to isolate.** U8–U13 remain powered when SW1 is off. Review all PROTECTED copper and pre-U1 faults with the actual fuse, adapter foldback and worst thermal conditions. Confirm no unexpected start on connection, partial supplies or an intermittent USB-C contact. Measure standby current.
- [ ] Confirm the [window budgets](README.md#protection-window) using actual supplier limits and samples. Verify C14–16 plus C25–30 ≥50 µF effective locally at the fault voltage, temperature, age and frequency. Exclude the remote insert reservoir from that minimum. Check rated ripple, ESL, stability and inrush at maximum total capacitance with the insert connected. Confirm the C23 output capacitor meets the reference requirement, C24 is 80–120 nF and C1 is 0.8–1.2 µF through their working swings.
- [ ] Review raw PROTECTED and STAR5 coupling into the sense returns. Budget 7 mV total for input offset, noise and ground error. Review the 85 mm BAD_N and 118 mm KILL routing for crosstalk, return discontinuities, loading and ringing. Verify R33 at the driver. Confirm front and back clearance, especially under the projecting A1 module, harness, lid, standoffs and tool access to J4.
- [ ] Qualify operation on an independently protected low-energy fixture before ordering. Verify the actual response of U4 to EN, including current decay. Require separate approval of fixture containment, an independent cutoff and the test envelope before fault injection. Start by exercising sense and logic inputs with the energy source disabled. Stop if any limit cannot be established.

### C33 connector cutoff

- [ ] Check reel labels, package marks and pin 1 before reflow. U15 must be the latch-off TPS2553DBVR-1. U2 requires TPS2553DBVR. Verify R38 at 64.9 kΩ ±0.2% total, C16 bypass at U15 input, C35 at output and pin 4 left open. Confirm contact clearance with the mating plug 4.3 mm lower. Verify crimp tooling, cable bends, lid travel and access to adjacent W.J4 tails.
- [ ] Before applying power to a full assembly, independently review **partial power and backfeed**. A.U24 pin 9 drives A.U35 pin 2 directly and D28 through J6. The Seed reads the line. A.R29 is a pull-down. Check the exact part's clamp behaviour and worst injection when the 5 V feed disappears but the 3.3 V panel remains powered. Include external audio through D410/D412, USB power and relay flyback. Require bounded current, predictable bypass and no phantom powering. Resolve any undocumented or excessive input current before connection.
- [ ] Use the separately reviewed fixture described above. Verify true forward current, reverse current, thermal response, turn-on and latch reset with partial REG5 and precharged INSERT5. Check for oscillation or retry near input undervoltage. Verify 362–456 mA limiting, 3–11 ms overload deglitch and actual current cessation. Characterise the initial spike and stored energy separately. Check continuous hot switch resistance ≤135 mΩ.
- [ ] At cold start measure A.C500 and all downstream capacitance together. Require ≤125 µF effective and ≤125 mA excluding charging current until the output is charged. Keep coils off. Demonstrate margin to the 3 ms minimum with component spread, partial restarts and supply dips. The 158 mA load during initial charging and the 220 µF substitution each caused false trips in four simulations. After charging retain the full 300 mA rating and verify the actual audio performance and relay pull-in margin at minimum voltage.
- [ ] Compare the [8, 10 and 15 Ω cases](transient.csv) with bounded fixture measurements under independent current and energy limits. Include remote loads with both harness and hot fuse. Measure U15 local shutdown separately from main shutdown. All eight running 15 Ω trials remained on. Assess continuous dissipation of about 1.7 W at 5 V and bound heat over the full subthreshold load range, including higher fault power near the actual trip point. Reject any unbounded exposure. Confirm temperature, insulation and enclosure limits for subthreshold loads and a shorted U15. Verify U1 coordination during simultaneous boost recovery and insert overload. Do not credit the 67.4 mA normal recovery margin for these combined faults.
- [ ] Confirm that J3 voltage decays even if U15 opens and the load disappears, with R26 bias and all potential feed paths. Check residual REG5 against the actual U15 reset requirement before restoring power. Confirm SW1 cycling cannot leave the insert latched off while the rest of the unit enters wet operation. Retest with a missing insert supply and a disconnected return.

### Independent arming and reset checks

- [ ] Verify six-pin U13 against Figure 4-1 and the [TI DCK pin model](https://www.ti.com/lit/zip/scem252). Check U14 marking 39A, ground pin 1 and open-drain output at 2. Verify R34 6.81 kΩ, R35 68.1 kΩ and R37 33 kΩ within ±1.5% total. Require 5–12 µF effective at C34 with temperature, bias and ageing. Check the 2 mA provisional U13 and 1 mA RUN filter budgets.
- [ ] With PROTECTED settled and SW1 off for ≥2.5 s, require FILTERED_RUN within ±0.10 V and ON within ±0.20 V before RUN rises. Capture RUN, ON, MAIN_EN, STAR5, REG5, INSERT5, FILTERED_RUN, DEADLINE, ARM_N, ARM_KEEP, UV_ARM and KILL. Require REG5 to exceed the highest armed low threshold within 110 ms from RUN. Require INSERT5 to cross 4.356 V by 116 ms and remain regulated through arming. Expect UV_ARM between 130 and 439 ms. Confirm real timing with the slowest U1 ramp, heaviest inrush and all temperatures. Characterise precharged cases separately.
- [ ] Verify U14 RESET at the actual pull-up, slope, capacitance and overdrive. Check timer current ≤2 µA, net output leakage ≤6.5 µA and total released supply load ≤8.5 µA. Test the undefined U14 output below its power-on threshold and the delay restart on short interruptions. Record immunity to spikes at U13.3. Keep loading within the stated budgets.
- [ ] Compare the complete 10, 15, 20, 25, 30 and 40 ms off taps with [the simulation cases](transient.csv). Sweep longer and repeated taps. Verify UV_ARM remains high once armed while STAR5 stays valid. Confirm U8.13 sees ≥4.43 V at 4.50 V STAR5. Check sense leakage ≤2 µA total and backfeed through R37 under partial power. Inspect asynchronous overlap at shutdown and any release with precharged STAR5. Record the point where the main supply actually turns off.
- [ ] Verify that a missing READY cannot keep a cold short powered. Validate protection from RUN through actual current cessation at both timer extremes, including clock and comparator races. Independently verify U8.2 is high and READY_N clocks U8.3 on a falling READY. With REG5 still healthy and RUN asserted, force a supervisor reset on an isolated logic fixture. Require retained shutdown after the first valid falling edge. Repeat through the full 180–420 ms requalification delay, during chatter and at partial supplies. Check U2 remains off.
- [ ] Test 10 ms taps before and after arming, shorter and longer interruptions, contact bounce and rapid reclosure after a fault. Measure residual voltage after 2.5 s off and repeat at both temperatures. Check that the circuit stays off until deliberate reset after the fault clears. Investigate missed or spurious trips during reset release, precharge, connection with SW1 on and total upstream loss. U8 has no nonvolatile memory.

### Main and boost protection review

- [ ] Confirm R4 150 kΩ and R36 365 kΩ at ±1.5% total. Check both lands of U1 pin 1. Verify U12 powered leakage, including board and instrumentation. Allow 4.5 µA total at ON including ≤0.2 µA at MAIN_EN and ≤20 pF total at MAIN_EN. Use buffered probes. Confirm MAIN_EN stays within the operating range, reaches at least 2.91 V at steady enable and falls below 0.45 V in sustained shutdown. Check both resistance to ground and current through R36 before and after cleaning. Test recovery after R36 open or short only on an independently protected fixture. Confirm switching noise cannot retrigger U1.
- [ ] Check the 8.2 nF ramp capacitor within 5% total, delay to start of slew ≤8 ms, slew time ≤58.47 ms and additional time to REG5 clearance ≤10 ms. Measure actual input current, source foldback, stored energy and U1 safe operating area at slow and fast extremes. Recompute the timing and thermal budgets if conditions differ.

- [ ] Verify R5 54.9 kΩ and R10 130 kΩ at ±1.5% total, and R15 1.30 kΩ at ±0.2% total. Verify R8, R9, R13, R19 and R20 within ±1.5%, R14 and R21 within ±0.2% including drift. Check the actual [TPS259474L](https://www.ti.com/lit/ds/symlink/tps25947.pdf) trip range against 2.252–2.878 A using a suitable fixture. Check U2 limiting within 420–545 mA. Determine whether any source foldback or input sag resets either latch.
- [ ] Confirm the [2.5 A fuse](https://datasheet.lcsc.com/datasheet/pdf/f9d1e619648bc31dba3bcfa2e5e44d0c.pdf) survives the real steady and repetitive loads with temperature derating. Check W.F1, Q1 and U1 combined resistance ≤100 mΩ warm, corresponding to the model's 23 + 12 + 45 + 20 mΩ. At 110 mΩ the recovery case fails. Review the 2.878 A upper trip estimate against every conductor and termination, including the input path ahead of U1. The upstream fuse alone cannot clear all faults.
- [ ] Review the energy exposure at U2, W.A1, R6 and R7 with an independent engineer before any fault trials. Allow for 2.17 J of branch input energy for a fault held from startup at the assumed limit, plus the energy stored on each rail. Determine current and pulse dissipation per component. Include overtemperature resets, interruptions to FAULT_N, reverse current and intermittent faults that can exceed this estimate. Reject uncontrolled restart or damage.

- [ ] Confirm [U5](https://www.analog.com/media/en/technical-documentation/data-sheets/699412fb.pdf) is the rising delay -1 and [U6](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf) has the table 7-1 pinout with B high. Verify [U7](https://www.ti.com/lit/ds/symlink/tps3808.pdf) is the adjustable G01. Cross-check pin 1 of all three against [placements](service.csv). Check U5 supply decoupling and ground return, DIV below 100 pF, SET below 10 pF desired and clean after reflow. Bound board leakage at SET, DIV, UV and READY. Budget ≤50 nA extra at DIV, ≤25 nA at UV, ≤1 µA at READY and ≤1% combined timing error beyond timer and resistor limits.
- [ ] Independently analyse unreported short pulses, open or shorted R10, R14, R19, R20, R21, open FAULT_N, U5 stuck low, U6 stuck high, missing CT connection and EN during partial supplies. Failures can disable shutdown or arm too soon. A reset of U7 clears the local U3 latch. Its falling READY should separately set U8 and shut down U1. Establish a safe bound on all retries, including thermal and input foldback, or interlock the branch before approval.
- [ ] Before committing to a board, qualify the loose boost module, limiting switch and timing logic on an independently protected fixture. Check for supply starvation, repetitive limiting and source delay. Use a benign open-drain test signal to test the logic. Keep live fault energy tests separate and require review of the fixture and its independent disconnect.

## First article after separate prototype approval

Use current-limited low-voltage fixtures and dummy loads. Leave the mixer, speakers and headphones disconnected. Power down and verify discharge before changing wiring. Use differential probes for different local returns.

- [ ] Inspect joints and polarity, check placement and resistance of R5, R10, R14–R21, C18 and C19, confirm no bridge between INSERT5, REG5 or STAR5, and check J1 shell and CC connections. Follow the [wiring card](wiring.html). Verify every loose lead first. Confirm W.J24 cavity 2 empty, reservoir polarity, strain relief, four lid plugs, isolated RCA sockets and blocked service USB power. Repeat after lid service.
- [ ] Test W in isolation first. Ramp INSERT5 load from zero to 300 mA, then step the load across source limits. Capture startup, transition between buck and boost, unload, ripple, current and temperature. Compare REG5 static regulation with 4.927–5.170 V. Investigate overshoot, instability or excessive dissipation before connecting the insert. Characterise shorts and open feedback only on a protected sacrificial fixture with independent shutdown.
- [ ] Capture W.J1, both sides of W.F1, Q1, U1, STAR5, W.U2, both converters, panel feeds, both sides of A.F1 and local returns simultaneously where possible. Verify the following operating limits through maximum processing, lights, relay switching and hot soak. Check all absolute and recommended device limits separately, including startup and shutdown.

| Local point | C33 operating screen |
| --- | --- |
| W.U3, W.U5–U7, W.A1 input and W.U4 input | ≥4.50 V at latch, timer, logic and supervisor, ≥4.45 V at each converter. Keep all 5 V nodes below 5.50 V. |
| P.A1 and P.U1 | ≥4.25 V at Seed and ≥4.35 V at both display rails. Confirm logic margins, LED current, brightness and touch operation. |
| A.F1 output relative to A.J_PWR1.2 | 4.77–5.25 V at the fuse output and ≥4.75 V locally at U28 and U27. Verify 3.20–3.60 V locally at U35. Verify coil pull-in and release. |
| A.C54 and RAW24 | ≥22.10 V trough, additional sag and ripple ≤50 mV, RAW24 ≥23.04 V DC, insert load ≤26 mA and harness ≤0.50 Ω round trip. |

These are engineering screens. The lower controller and boost limits replace C21's blanket 4.75 V allocation. Check the [Seed3 supply range](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf), [LP5866 compliance](https://www.ti.com/lit/ds/symlink/lp5866.pdf) at actual LED forward voltages and boost efficiency ≥70% at the low input. The model assumes ≥80% efficiency for U4 under full load. Hold if assumptions fail and repeat the analysis.

- [ ] Measure cold start, inrush including the panel reservoir, brownout, rapid restart, latch reset, active-effect recovery and loss of each rail. Check display black during boot, coils off until permission, 12.5 s cold hold and 550 ms qualification per firmware. Exercise full lights during recovery. Record peak and sustained temperatures of W.U1–U14, L1, module, resistors, fuses, wires and plugs in the closed case.
- [ ] Record STAR5, READY, BOOST_EN, ARMED, FAULT_N, CLEAR_N, W.U2 input/output, W.A1 input voltage and current, RAW24 and W.J1 current. Verify timed delay from the rising supervisor threshold to READY of 180–420 ms. Check both falling and rising thresholds within the calculated combined 4.072–4.408 V envelope. Verify STAR5 reaches 4.50 V within 50 ms of crossing, stays within 4.50–5.50 V during operation, and U5 initialises with EN low. Verify command to ramp ≤50 ms and total delay from power-up to ramp ≤630 ms. Confirm U2 limit action at the actual module voltage. Check energy, startup timing and latch operation with the highest capacitance and rail load.
- [ ] Sweep supply interruption depth, duration, repetition and phase relative to enable, arming, fault and release. Include precharged rails, switch bounce, resets shorter than the supervisor response, thermal shutdown and load recovery. Verify no backfeed, uncommanded power pulses or repeated starts into a persistent fault. Capture short events with sufficient analogue bandwidth. Stop if any occur. The simulated reset intentionally demonstrates the possibility of re-enabling.
- [ ] Compare maximum measured steady and recovery demand against the modelled 1.8646 A and 2.1850 A including ripple, hot resistance and uncertainty. The main breaker floor has 67.4 mA modelled margin in recovery. Verify the actual margin at both temperature limits. Record all departures and repeat the analysis before acceptance.
- [ ] Run all inherited protection, bypass, return-path, contact bounce and stereo checks with the final firmware. Measure P.A1.20 relative to A.J_AUD1.5 and P.A1.40 relative to A.J_BP2.6 during display activity, service USB use, heartbeat, relay and lever events. Verify the 5 mV peak zero-input transient and 5 ms fault-to-dry limits. Save traces.

## Insert protection captures

Use the [protection probe map](protection.svg) to locate the pads. Disconnect W.J1 and verify discharge before attaching leads.

Use the [component map](assembly.html) for these front pads. Attach insulated leads with W.J1 disconnected and capacitors discharged. Use low-capacitance differential probes. Record local ground offsets as well as absolute levels. Include bandwidth, loading, channel skew, sample interval and measurement uncertainty in each result.

| Capture group | Signals and pads |
| --- | --- |
| Power and memory | PROTECTED C20.1, RUN R32.1, RESET_N C24.1, READY R8.2, READY_N U13.6, FILTERED_RUN C34.1, DEADLINE R35.2, ARM_N U13.4, ARM_KEEP R37.2, UV_ARM R27.1 |
| Voltage decision | REG5 R22.1 and U15.1, INSERT5 J3.1 and R24.1, REF25 C23.1, OV_IN R23.1, UV_IN R25.1, UV_REF R28.1, BAD_N R29.2 |
| Shutdown | CUT R33.1, KILL at both U11.2 and U12.2, REG_EN R30.2, ON C1.1, MAIN_EN R36.2, DUMP R31.2, STAR5 C9.1, U4 switching and current |

- [ ] Verify the two static thresholds independently. Expect OV at REG5 between 5.247 and 5.329 V, armed UV at INSERT5 between 3.160 and 4.356 V over the stated corners. Check the unarmed bias, reference rise, leakage and pulse sensitivity. Capture simultaneous /PRE and /CLR assertion and near-coincident release on both halves of U8. Reject any missed trip or accidental restart.
- [ ] Capture the fast shutdown path with suitable ≥100 MHz probes and ≥500 MS/s, increasing both as required. Measure from 20 mV comparator overdrive to cessation of energy delivery by the switches, including sense delay from REG5. Require ≤1 µs, peak inductor and charging currents ≤2.5 A, residual inductance ≤2.64 µH, extra ringing ≤15 mV and all affected rails below their own limits and 5.50 V. Allow for remaining stored energy. An EN edge alone cannot establish this result. Check all downstream ratings and actual peaks at the insert.
- [ ] Separately check U11 holds REG_EN below 0.4 V, U12 takes ON below 0.74 V in ≤1 ms and holds it below 0.13 V. Measure actual main current turn-off. Check R31 pulse stress, stored energy, U4 shutdown and temperature. Confirm U8 holds KILL after fault removal while PROTECTED is valid and SW1 stays on.
- [ ] Exercise all [startup and fault scenarios](transient.csv) and vary event phase. Include a cold short before READY, a slow discharge, a partial short, a 10 ms switch tap, a full reset, contact bounce, insertion with SW1 on, loss of READY only, collapse of PROTECTED and repeated adapter foldback. Determine worst-case exposure before arming, including a missing READY. Stop on an unsafe retry, excessive temperature or uncontrolled energisation. Confirm clearance before deliberate reset. Record separate high-speed and long-duration traces.

## Three timing captures

Use the [probe map](probes.svg) with Y down from the top left. Shop coordinates use Y up from the lower left. Use differential probes, secure insulated leads with power removed and keep loading within the budgets above. Record four simultaneous voltage channels at ≥10 ksample/s each, with ≥6 ms of stable STAR5 before enable and ≥1.5 s after enable. Use separate high-bandwidth records for narrow pulses, switching edges and current peaks.

1. **Start** from discharged RAW24. Record markers 1–4. Export CSV with the exact header `time_ms,star5_v,fault_n_v,boost_en_v,raw24_v`. Check every reported fault has cleared by 588.25 ms after enable. Investigate any interrupted flag. Independently confirm the actual rail trajectory and stable regulation.
2. **Held** uses markers 1, 2, 3 and 8 with header `time_ms,star5_v,fault_n_v,boost_en_v,armed_v`. On an isolated fixture with a benign load, assert FAULT_N with an open drain within 20 ms after enable, hold through shutdown, then release. Never drive it high. ARMED should rise after 644.70–719.68 ms, followed by EN falling within 1 ms, then ARMED returning low. Capture ≥250 ms of continued shutdown after release.
3. **Armed** uses the same second header. Assert FAULT_N at least 10 ms after ARMED rises. Require EN low within 1 ms after assertion. Independently confirm the ≤11 ms overcurrent reporting delay, latch persistence, and U2 actual turn-off and current decay.
4. Repeat with the low/high pulse widths in [logic.csv](../c29/logic.csv), including 10/10, 100/100 and 400/200 ms. Record CLEAR_N and U3 OK as well. Inspect pulse trains separately. Confirm one latched cutoff on the first qualified low after arming. Review isolated startup faults that clear during the grace period. Confirm no chatter, source reset or uncontrolled retry.

Run the [checker](capture.py) outside the simulation data directory. Replace both example uncertainties with calibrated absolute bounds per channel and time interval. It rejects ambiguities and repeated transitions. Passing sampled data cannot rule out missed events, thermal retries or hidden current limiting.

```sh
python3 c33/capture.py --test
python3 c33/capture.py --recordings bench/start.csv bench/held.csv bench/armed.csv --volts 0.005 --ms 0.05
```

## Listen and measure for new supply noise

Use the [bench protocol](../c12/TEST.md) and [analyser](../c12/bench.py). Match gains, sync markers, fixture, cable routing, loads and temperature across captures. Compare the same insert on a low-noise reference rail and on the C33 supply with the C32 insert. For the reference use an isolated, current-limited fixture with W.J3 disconnected and no backfeed path. Check both ranges, channels, dry and processed, display dark, lit and animated, idle and busy. Repeat at low and high supply. Inspect the high-frequency switching spectrum and audio band for mixing and aliases.

```sh
python3 c12/bench.py --test
python3 c33/tones.py --test
python3 c33/tones.py --compare reference.wav c33.wav
```

The [tone screen](tones.py) uses both half-second idle windows, 2 Hz spacing and five-bin Hann power. It flags repeated 20 Hz–20 kHz peaks above −140 dBr, 12 dB above the local median and 6 dB above the reference within ±6 Hz. Inspect up to ten reported lines per channel and the full recordings. Short bursts and drifting tones can escape it. Hold for any unexplained new tone, noise or THD+N rise over 3 dB, clipping, missing blocks, degraded headroom, crosstalk or latency. Verify gain within ±0.25 dB and response within ±0.5 dB at 40 Hz and 15 kHz. Record independent review and listening results before claiming parity.
