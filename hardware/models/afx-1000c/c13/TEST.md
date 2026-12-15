# C13 · Line supply acceptance

**All physical checks are open.** Use this supplement with the [C12 bench plan](../c12/TEST.md). The C13 insert replaces the C12 insert. Use the [C13 quote sheet](quote.csv). Do the unpowered sample checks first. Only use a protected low-voltage fixture with qualified bench support for electrical evaluation. Never connect a live mixer, speakers or headphones during bring-up.

## Before ordering boards

- [ ] Confirm the full STPS2L40AF suffix, F2L4 marking, dimensions and polarity against the ST drawing. Pad 1 is the cathode on A24. Check the supplied lot on a current-limited fixture at 20 mA over the intended ambient range. Record the highest steady forward voltage. The acceptance limit is 0.44 V. Do not substitute the original SS16 or confuse the two board positions.
- [ ] Check actual converter samples under representative load. Confirm the assumed 23.04 V minimum DC at RAW24 and the delivered voltages of the 5 V branches. Verify both directions of the harness together meet 0.50 Ω including connectors.
- [ ] Close the C12 switch sample, anchor, relay, display, supply protection, paste, narrow-pad and factory preview checks. Review maximum reverse transients, hot leakage and fault energy before committing a prototype. Obtain the delivered parts and fabrication quote.

## First article

Record a trace for cold power-on, warm restart, both gain settings, maximum display activity, both channels driven into 10 kΩ loads and the closed case after thermal soak. Label instrument bandwidth, ambient, serial number, supply and board revisions. Measure at C54 relative to local ground and across D24 with differential instrumentation.

| Measurement | Acceptance | Recorded result |
| --- | --- | --- |
| Steady insert supply current, excluding W.R12 | ≤20 mA design load. Recalculate and hold if exceeded. | Open |
| Forward drop of D24 at design load | ≤0.44 V | Open |
| Negative ripple and extra sag | ≤50 mV below loaded DC | Open |
| A24 trough after settling, before and during wet operation | ≥22.10 V C13 design screen, 22 V absolute project floor | Open |
| Peak reverse voltage on D24 at switch-off and cable events | Review margin to 40 V rating. Reject any approach to breakdown. | Open |
| Unpowered state | Verify reservoir discharge, no harmful backfeed, no relay chatter and reliable dry bypass. | Open |
| Stereo audio | Apply the C12 gain, response, transient and noise tests on both channels. | Open |

Keep the order or integration on hold if a check fails. An unmeasured value remains open.
