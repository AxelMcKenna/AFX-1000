# C48B · Does the insert return to dry audio in time?

**No physical test results yet. Hold orders, fabrication, flashing and powered use.** This is an offline test for the C47B insert paired with C48B. It checks recorded samples from a sustained loss of the insert's 5 V feed with 3.3 V logic maintained. A relay can settle within 5 ms of the fault threshold even if more than 5 ms have elapsed since disconnection. Record both times.

[Probe map](loss.svg) · [Relay contacts](../c47/relays.svg) · [Checker](loss.py) · [Synthetic tests](loss_test.py) · [Main supply study](POWER.md) · [Assembly](README.md)

## What to record

Use a separately cleared fixture. Disconnect both USB leads and confirm discharge before setting up. RUN does not isolate the supply. Locate connections by net and pad with the board cold. Use isolated instrumentation with controlled loading and a common capture timebase. Do not interrupt a live connector or force any output. Schedule the loss with the fixture. Check the actual disconnection instant in each recording.

1. Start with both K1 poles wet. Capture the 5 V feed loss with the insert's other supplies maintained and all other permissions valid. Measure the two sense inputs and 3.3 V in both recordings. Keep the original full-bandwidth traces including source, rails, reset outputs and coil current. Record test unit, gain range, temperature, load, firmware, heartbeat and audio phase, instrument configuration and uncertainty with the originals.
2. For the **contact recording**, observe each K1 pole on an isolated test load, PG_OK and Q1 gate to source. Confirm the two pole states independently. Pin 4 selects 6 dry or 8 wet. Pin 13 selects 11 dry or 9 wet. Use `open` only for neither contact conducting. Investigate any simultaneous closure, uncertain state or bounce in the original capture. Gate level alone cannot confirm the audio route.
3. For the **audio recording**, remove the contact instrumentation, use normal loading and silent inputs and repeat the same loss. Measure both audio outputs relative to calibrated zero. Retain polarity, DC offsets and short spikes. Do not average away peaks or normalise each trace. Review the pair for matching stimulus and loading.
4. Repeat at different audio and heartbeat phases, temperatures and both gain ranges. Give each matched pair a unique trial ID. Check short interruptions, other missing rails, total power loss, startup order, reclosure, recovery and live audio separately. A simultaneous logic collapse is outside this test.

![C47B top-side view with sense pins, gate and both contacts](loss.svg)

## Export two CSV files

Use plain UTF-8, one common clock per file, decimal values without units and the exact headers below. Repeat the same nonempty serial and trial on every row of both files. Keep records outside the original archive. The map is also in `review/loss.pdf` in the ZIP.

**contacts.csv**

```csv
time_us,serial,trial,entry_mV,local_mV,logic_mV,pg_mV,gate_mV,left,right
```

**audio.csv**

```csv
time_us,serial,trial,entry_mV,local_mV,logic_mV,left_mV,right_mV
```

| Field | Reference |
| --- | --- |
| time_us | Zero at independently observed feed removal for that run. Do not zero on reset, gate movement or relay motion. |
| entry_mV | U32.5 relative to U32.2. ENTRY_SENSE monitors FUSED5 before U39. |
| local_mV | U26.5 relative to U26.2. SENSE5 monitors the local supply after U39. |
| logic_mV | Local +3V3 at supervisor pin 6 relative to pin 2. Verify both supervisors stay within 3200–3600 mV including uncertainty. |
| pg_mV | PG_OK at U26.1 relative to U26.2. U32.1 is a different net. |
| gate_mV | Q1.1 relative to Q1.2 in **millivolts**. |
| left, right | Each is `wet`, `open` or `dry`. |
| left_mV, right_mV | Signed line-output readings including DC. |

Keep at least 1 ms before removal and 15 ms after the first confirmed falling threshold, extending both ends by the timing uncertainty. Include both supervisor crossings and the PG_OK fall even if this needs a longer capture. Export consecutive samples no more than 1 µs apart. Inspect intersample peaks and later events on the original traces.

## Run offline

Use Python 3.10 or newer from the model directory or extracted archive root. The first command runs only synthetic traces. Replace the example uncertainties in the second command with measured positive upper bounds. Use the largest relative timing error between **any two** channels or markers including trigger alignment and clock error. If individual channels may each be off by ±5 µs independently, allow at least 10 µs for the pair. Bound the sense, logic, gate and PG_OK channels together with the largest control error. Use a separate audio bound.

```sh
python3 -I c48/loss_test.py --test
python3 -I c48/loss.py --contacts contacts.csv --audio audio.csv --skew-us 10 --control-error-mv 5 --audio-error-mv 0.5
```

| Result | Interpretation |
| --- | --- |
| Exit 0 | Sampled limits met. Inspect all raw traces and every departure after first settling. No hardware release. |
| Exit 1 | A timing or voltage limit was missed or the two runs have disjoint crossing intervals. See `flags`. |
| Exit 2 | Unusable or out-of-scope record. Examples include a missing trigger, an ambiguous rebound, a logic supply collapse or mixed serials. Keep the evidence for investigation. |

The [TPS3808G18](https://www.ti.com/lit/ds/symlink/tps3808.pdf) falling interval is 1644.95–1695.05 mV at the **sense input**. Each crossing starts at the last sample definitely above the high end before a possible trip. It ends at the first sample definitely at or below the low end. The checker accounts for measurement error and takes the earlier of the two possible trips for timing. It reports both intervals and checks that the corresponding intervals in the two runs overlap. Overlap alone cannot establish matched loading or fault slew.

Both poles must remain dry and the gate must stay at or below **400 mV within 5000 µs** of the first possible trip. Each departure restarts that channel's settling time. The report also checks the **250 µs** gate allocation from the earliest PG_OK fall, using 2000 and 800 mV to bracket the [U22 logic input](https://assets.nexperia.com/documents/data-sheet/74LVC2G08.pdf). U32 can cause the gate to drop before PG_OK falls. A definite PG_OK fall before U26 could trip flags a possible second cause, such as U25 or manual reset. A negative delay counts as zero. The calculation adds the pairwise timing error once to each difference. The separate disconnection time covers the two physical contacts. Each silent-output absolute peak plus uncertainty must stay at or below **5 mV**.

The checker expects a sustained fall. A return above the definite-low boundary after a confirmed low requires separate review, as does a control sample outside the −100 to 3600 mV screen. These are record checks. They do not establish part ratings, confirm probe calibration or detect a transient between samples.

For other sustained faults with a separately established threshold, the [original checker](../c32/dropout.py) is included. It uses **different files**. Zero each trace at the independently measured fault threshold and bound that reference error. Use `time_us,left,right,gate_V` with gate in **volts**, and `time_us,left_mV,right_mV`. Use `--gate-error-mv` instead of `--control-error-mv`. It does not derive the threshold or report disconnection time. Keep the [full qualification procedure](../c37/TEST.md#wet-to-dry-fault-recording) and [C47B unit checks](../c47/README.md) in force.
