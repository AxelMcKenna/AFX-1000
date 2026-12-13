# AFX-1000C   /   C01 design study

**Hold fabrication and power-up.** C01 is a separate cost-reduction experiment for the standalone AFX-1000. The original [S06/P06 pair](../../cad/engineering-06/README.md), active profile, firmware and enclosure remain unchanged. Neither the price ceiling nor audio equivalence has been demonstrated.

![C01 board placement and reserved protection bay](overview.svg)

[Power project](power/afx1000c.kicad_pro) · [Schematic](power/afx1000c.kicad_sch) · [Board](power/afx1000c.kicad_pcb) · [BOM](power/bom.csv) · [S06 interface schedule](interfaces.csv) · [Open connections](opens.json)

## What changed

- A rectangular **160 × 70 mm, four-layer** source and monitoring board takes the place of those functions on P06. It combines the [P03 supply](../../electronics/power_distribution/p03/README.md) and [E13 monitoring circuit](../../electronics/rail_monitor/README.md) on one substrate. C01 has 435 BOM entries plus the bare probe J103. Its two-sided layout retains compatible outer and first two inner layer tracks, removes obsolete copper near U10 and U11, uses their corrected LT3090 DD assignments, and adds monitor routing. Check all four return paths, switching loops, copper weight, mounting clearances, via treatments and heat flow afresh. No P03 board qualification transfers to this construction.
- **89 resistor positions** move from 0.01% to a candidate 0.05%, 5 ppm/°C grade. Of those, 79 are monitor positions and 10 are raw bipolar divider positions. The allocation is 500 ppm initial + 325 ppm over a 65 °C excursion + 175 ppm for all remaining errors. That exhausts the 0.1% allowance. Verify part availability, self-heating, drift and solder shift before accepting any substitution. The monitor corner calculation checks threshold behaviour under that allocation. The ten raw-divider changes still need switch duty, ripple, tolerance and startup review. The other 37 precision positions retain 0.01%.
- The original [panel circuits](../../cad/two_board_controls_04/panel_electrical/README.md) are grouped in two translation-only arrays, [25 thin carriers](panels/array-06.kicad_pcb) at 0.6 mm and [nine thicker carriers](panels/array-16.kicad_pcb) at 1.6 mm. Both fit inside a 100 mm square before rails and tabs. [Offsets](panels/placement.csv) map back to each original. Copper, holes and relative LED positions stay intact. There are still 12 unique designs. Get fabrication pricing for mixed designs, tooling borders, tabs and separation. The separate sensor is outside these arrays.
- [Mechanical study](boards.scad) places S06 at its original XY datum, with 3 mm nominal board gap to C01. This tests bare outlines only. The 81 × 70 mm reserved area has no proven component fit, no mounting solution and no guard PCB. Do not use the P06 tray as a verified C01 housing.

## Power boundaries

Use a certified external 12 V supply as the design input. Retain the guarded P03 inlet, direct digital buck and separate preregulated quiet 5 V path. The source rating review must cover **2.4 A digital** and **251 mA analogue**, including startup and control loads. The earlier 1.8 A allowance missed the later P03 reserve. Keep the ±12 V pair at 150 mA per side and the ±19 V master pair at 25 mA per side pending load tests. The latter serves the OPA2992 rather than the entire audio chain.

**The guard is a required missing circuit.** Source outputs must pass through independent overvoltage disconnect, reverse-current blocking and sequenced startup before reaching S06. J501 and J502 sense the protected side. J503 returns the two bias measurements and J504 carries PRE_ANALOG_OK. Never bridge the source and sense headers to bypass the guard. The [interface schedule](interfaces.csv) associates logical endpoints, not approved physical leads or current ratings. The digital allocation is shared. The eFuse and voltage windows do not replace downstream isolation.

The target sequence starts dry, checks input and thermal conditions, qualifies the six sources, then closes the protected distribution paths under controlled inrush. Require all six load windows and both bias windows before enabling converter qualification. Preserve [E11](../../electronics/sequenced_bypass/README.md) settling, independent watchdog and manual bypass. The software truth table describes steady-state requirements only. Verify open, short, reverse feed, single-rail loss, brownout, startup, shutdown, stuck gate, cooling failure and watchdog loss on current-limited fixtures before connecting audio hardware. Keep active cooling in scope until the thermal design is demonstrated.

## Audio and controls

Use the original [S06](../../cad/engineering-06/signal/signal_main.kicad_pro), external ESS converter profile, full-memory Seed3, DSP, switches, 96 lighting channels, sensors, sample storage and lever. S06 still needs approved ESS lands and routing. The project preserves the same [audio targets](../../../research/hardware/audio-design-history.md). With a 10 kΩ load, master requires 12.283 V RMS (17.37 V peak) and send/return 3.162 V RMS for 20 dB headroom. Compare the same signal board on reference bench supplies and the candidate supply at matched gain with both channels driven, full lighting, SD access, relay switching and temperature extremes. Measure clipping, response, noise spectrum, channel separation, THD+N, latency and switching transients. Neither board has a measured baseline yet.

## Cost decision

The NZ$880 allocation leaves NZ$20 below the strict NZ$900 limit for one DIY unit. **C01 misses the power allocation.** [IC inputs](ic-prices.csv) alone model NZ$273.53 including GST against NZ$170 for all power components, protection and adapter. Holding the other six categories at their limits gives NZ$983.53 before the other power parts. This is a sensitivity calculation, not a delivered quote or a minimum price.

The inputs use TI quantity 1–99 pricing, assumed Analog Devices small-order multipliers and unquoted allowances as of 13 December 2026. Conversion uses NZ$1.856944 per US dollar and 15% GST. Enter complete, non-overlapping delivered category quotes in [quotes.csv](quotes.csv), including minimum order quantities. Count paid tools and labour separately if required. [Cost check](cost-check.json) keeps unquoted lines visible. The next cost decision is the bipolar regulation and precision-reference topology. Obtain quotes for those devices and the ESS converter before investing in final routing. Preserve the voltage, protection and noise envelopes when screening substitutes.

## Verification

The [review record](verification.json) reports 73,728 conditional monitor cases. Electrical checks and schematic-to-board parity pass. Both arrays pass KiCad DRC. The power layout has **147 opens** and 387 warnings including dangling copper and footprint library differences. These must be resolved before release. The design has no manufacturing outputs.

From the repository root, use Python 3.11+ without optimization and KiCad 9.0.2 with its standard footprint libraries for this study. S06 itself remains in KiCad 10 format. The model reads its pinned geometry and board locator without rewriting S06.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 costs.py
python3 verify.py
```

To regenerate C01 in a clean checkout use the following sequence. It replaces only the generated files in this model directory. The board generator expects Debian's /usr/share/kicad/footprints. The second command uses the interpreter providing KiCad's pcbnew bindings.

```sh
python3 board.py
/usr/bin/python3 refill.py
python3 panel.py
python3 model.py
python3 view.py
python3 costs.py
python3 verify.py
```

The stored monitor routes use named nets and 0.1 mm grid coordinates from the board's top left. The build preserves signal and panel source designs. Review any native CAD edits before regeneration. A passing verification run permits the recorded incomplete state and checks for regressions. It does not authorize manufacture.

### S07 compatibility

The separate [S07 signal candidate](https://github.com/AxelMcKenna/AFX-1000/blob/945bdbadfb531a2a693dad35aec5ff1f4ab8878e/hardware/cad/engineering-07/signal/signal_main.kicad_pcb) appeared after the branch was cut. All 24 logical rows in the interface schedule matched S07 pad numbers and net names at board SHA-256 `8d5c45c3db50caec8fbd651ca33815ef04d24d0e1a2cdc4a2e930905bd199124`. Repeat with `python3 check_signal.py /path/to/signal_main.kicad_pcb` using the same environment as above. This test covers the named electrical endpoints only. It leaves the S06 baseline in place and makes no claim about harness reach, board fit or converter performance.
