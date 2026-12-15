# C33 controller firmware

**Engineering review only. No flashing or power approval.** Select `PROFILE=c33` for the C21 panel, C34 or legacy C32 insert and C33 supply. This profile retains the C15 12.5 s cold hold, the 550 ms rearm time and the existing effect processing. It changes how the Seed qualifies the permission signal from the insert.

## Relay signals

| Pin | Direction at Seed | Purpose |
| --- | --- | --- |
| D13 | Output | Heartbeat toggled by the healthy audio callback |
| D26 | Output | Software requests processing. The callback alone may raise this line. |
| D28 | Input with pull-down | Permission from U24.9, also driving U35.2 |
| D14 | Output | Range selection, unchanged |

D28 reports the state of the hardware permission latch. Only an independent measurement at K1 can show which audio path the contacts selected. The [C34 insert](../../c34/README.md#relay-feedback) adds U38 and R73 in the feedback path plus an external R74 pull-down. Use its [physical checks](../../c34/TEST.md#controller-permission-tests). On the earlier C32 insert, a short to 3.3 V at D28 could also drive U35 directly. Software can withdraw its request and stop the heartbeat but cannot force that node low against a short. Review this as a separate hardware fault.

### Failure cases

The C15 monitor accepted high feedback on the first request. It also accepted a high sample immediately after a missing sample, even after withdrawing the request. The [C33 guard](Permission.h) requires a low sample before requesting processing, checks again in the audio callback immediately before raising D26 and rejects an acknowledgement seen without a software assertion.

| Observed condition | C33 response |
| --- | --- |
| Feedback already high on a new request | Inhibit and latch a fault |
| Feedback high for 20 ms while processing is inhibited | Latch a fault after allowing for turn-off |
| No acknowledgement before the 20 ms request deadline | Withdraw D26 and latch a fault, including an acknowledgement first sampled at the deadline |
| D28 falls after confirmation | Withdraw the request at the observing poll. A later high cannot re-enable the same request. |
| The other manual switch pole requests dry during the 20 ms grace period | Cancel the request. A new request requires another full 550 ms of eligibility. |
| Processing stays requested through the grace period | Latch a fault until restart |

The timer uses unsigned milliseconds and observes samples in the foreground. A sampling gap can hide a short excursion. The full hardware watchdog and rail checks still apply. The stored assertion state reflects a command, without independent verification of the D26 pad. For the C32 insert use the [release record](../TEST.md#controller-permission-tests) for physical checks.

## Evidence

[Host tests](permission_test.cpp) exercise 1,048,576 sampled dropout histories, all 19 intermediate binary samples at two time origins, 2,560 clock cases and 40 manual transitions. The clock model uses 128 frames at 48 kHz, two initial heartbeat polarities and 320 phase offsets. It excludes the coincident first edge. Tests also cover a late first acknowledgement, feedback stuck high, failed callback precheck and the earlier monitor's two counterexamples. Host tests do not measure MCU latency or relay behaviour.

The [ARM build record](build-check.json) includes the packed image checksum, size and linked sections. C33 uses 411,392 of 491,520 bytes of application SRAM and 63,193,476 of 67,108,864 bytes of SDRAM in the link report. The 832,900-byte packed image has 308,612 bytes from offset 0x80000 onward identical to C15, including the live data region, CRC and boot tables. The C09 and C15 reference builds reproduce their recorded hashes. Review the inherited linker warning about the RWX SRAM segment, newlib syscall stubs, runtime headroom, callback duration and bootloader placement before deployment.

## Reproduction

Use a full repository checkout with ARM GCC 14.2.1 and a built libDaisy at `f715e4875b2d28445d0c11a0a17f064a248f69d0`. Set LIBDAISY_DIR to the absolute path of that checkout. Use clean, separate profile directories. Run from the repository root.

```sh
cd hardware/firmware/full_engine
models=../../models/afx-1000c
g++ -std=c++20 -O2 -Wall -Wextra -Werror -DAFX_C08 -I.. "$models/c33/firmware/permission_test.cpp" -o /tmp/c33-permission
/tmp/c33-permission
make PROFILE=c15 LIBDAISY_DIR="$LIBDAISY_DIR"
make PROFILE=c33 LIBDAISY_DIR="$LIBDAISY_DIR"
python3 "$models/c33/firmware/check_image.py" build-c15/afx_1000c_c15.elf build-c33/afx_1000c_c33.elf
```

The [image check](check_image.py) compares packed sections to each ELF, validates the vector and CRC, compares both profile hashes and checks the data regions. The normal board verifier runs the host tests and records the reference image metadata. It does not rebuild the ARM application. The review archive includes the guard and build references. Use the full repository for the engine and external dependencies.
