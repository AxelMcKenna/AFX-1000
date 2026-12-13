# AFX-1000 · Prototype measurements

**Status — no physical data.** Complete ESS, assembly, thermal and electrical review before ordering a prototype. Follow a separately reviewed bring-up procedure with supply limits, stop conditions and verified isolation. No automatic pass is inferred from this toolkit.

## Capture record

Keep a folder per serial number, configuration and condition. Record PCB hashes, BOM deviations, firmware commit, clock source, load, ambient, instrumentation, probe locations, calibration date, voltage and timing limits with their source revisions, raw captures and reviewer. Use an analyzer loopback baseline and take measurements both idle and during simultaneous LED, SD, cooling and peak DSP activity. Keep generated stimuli separate from returned recordings.

1. **Unpowered checks.** Verify the received board stack and plating by coupon, cross-section and fabrication report. Check the codec marking, via fill and pad 49 soldering by inspection and X-ray. Inspect the LED drivers, polarity, shorts, mating fit and isolation. Measure the jack and switch travel, board gaps and thermal contact pressure. Stop on inconsistencies.
2. **Rail behavior.** Confirm the two GND1 domains with isolated instruments. Review the power tree before connecting probes. Capture startup, sequencing, ripple, current, brownout, shutdown and protection behavior. Check stability and loaded voltage at each rail against the component and system limits.
3. **Local resistance.** Use calibrated four-wire differential measurements at P_U22.10 and P_J24.1 for analog, P_L20.2 and P_J23.1 for digital. Record settled, positive current through the measured branch, not input current. Account for any parallel feeds, meter offset and uncertainty. Do not heat the assembly to 85 °C solely because the model uses that temperature. Check the 1 mΩ allocation at the applicable temperature and include uncertainty before drawing conclusions.
4. **Timing.** Capture A_R214.2 and the actual clock receiver via D_U1001.35. Capture corresponding data and word select at the same receiving device with the correct edge and threshold for the interface. Measure pulse widths, undershoot, overshoot, jitter and setup/hold on both edges as applicable. Compare 33 Ω and 47 Ω under identical loading. Retain timestamps and raw waveforms. Follow the [clock procedure](../../engineering-06/qualification.md#audio-clock-comparison-on-a-qualified-prototype).
5. **Audio and firmware.** Use a calibrated safe input level, unity path and a shared 48 kHz clock. Capture settled left, right and terminated-input silence. The supplied silence WAV drives digital zero only. Compare gain, THD+N, crosstalk, noise and interference with analyzer loopback and the agreed audio budget. Check DMA errors, bypass and clock loss. Collect F06 block count, maximum callback duration and missed deadlines. The existing guard is 2,400 µs and zero misses.
6. **Thermal.** Measure interface thickness, compression, contact imprint and insulation at gap extremes. Record hotspot, ambient and accessible case temperatures with realistic enclosure and load. Verify against derated limits, including uncertainty. Confirm the cooling fault response under the approved test plan.

## Offline commands

Run inside this directory with NumPy and SciPy. Replace the sample filenames with recordings. Supply measured values in the environment variables. The stimulus command requires a new directory. It creates three 10-second, 48 kHz stereo signed 32-bit WAVs with a −12 dBFS coherent 997 Hz sine on one channel at a time or digital zero.

~~~sh
python prototype.py stimuli ./generated
python prototype.py power analog.csv
python prototype.py power digital.csv
python prototype.py clock data.csv --threshold "$RECEIVER_V" --edge "$SAMPLE_EDGE"
python ../bench.py recorded-left.wav left --counters "$BLOCKS" "$MAX_US" "$MISSES"
python ../bench.py recorded-right.wav right
python ../bench.py recorded-terminated.wav silence
~~~

Use exact headers with numeric rows and increasing time. The power CSV header is `time_s,feed_A,source_V,load_V`. The clock CSV header is `time_ns,clock_V,data_V`. The sample edge is `rising` or `falling`. This quick analysis uses one common threshold and linear interpolation. It reports only clock edges bracketed by data transitions. Review glitches, ambiguous logic levels, different thresholds and unbracketed edges directly on the scope. Threshold crossings alone cannot establish timing compliance.
