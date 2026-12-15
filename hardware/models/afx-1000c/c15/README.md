# AFX-1000C · C15 recovery after power loss

**Superseded. Hold fabrication.** See the [C16 power-loss review](../c16/REVIEW.md). This insert can produce a large transient before bypass when the supply falls during processing.

This revision keeps the C12 controller, case, harness and C14 supply. It adds one 0805 capacitor to the insert and changes the firmware's cold-start delay. The lid still connects with four plugs. No extra wires or controls are required.

[Acceptance checklist](TEST.md) · [Verification results](checks.json) · [Recovery simulations](recovery.csv) · [Cold starts](startup.csv) · [Parts to order](orders.csv) · [Cost model](cost-check.json)

| Use together | Files | Build notes |
| --- | --- | --- |
| A · C15 insert | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [BOM](audio/bom.csv) | Fit C55 beside U33. Do not omit it. Fit the stripe of D24 to A24, with 604 kΩ at R53 and 845 kΩ at R59. |
| W · C14 supply | [PCB](../c14/power/power.kicad_pcb) · [BOM](../c14/power/bom.csv) | The two pulse resistors differ. R6 is 8.2 Ω, R7 is 6.8 Ω. R10 is 75 kΩ and C11 is 4.7 µF. |
| P · C12 controller | [PCB](../c12/controller/panel.kicad_pcb) · [Assembly](../c12/ASSEMBLY.md) · [Harness](../c12/harness.csv) | Choose one complete placement and stencil option. Owner-162 requires hand fitting U16. |
| Seed · c15 | [Cold hold](firmware/Timing.h) · [Binary checks](firmware/build-check.json) | Use the c15 application profile. Verify the exact Seed3 65 MB and bootloader on a fixture before programming. |

## What changed

When the processor is already running in manual dry bypass, the 24 V audio supply can disappear and recover without a processor reboot. D28 reports the permission latch, which is already low in dry bypass. The processor has no separate indication of how long the supply has been healthy. The manual delay alone cannot ensure that the output capacitors have settled.

C55 sets a hardware delay on pin 4 of [U33](https://www.ti.com/lit/ds/symlink/tps3808.pdf). Its trace is 1.91 mm long. The nominal delay from TI equation 1 is 8.57 s at 1.5 µF. A physical assembly must demonstrate **7.25–10.0 s** from rail qualification to release over temperature, ageing and repeated dips. TI specifies timing at selected capacitor values. The nominal equation cannot guarantee this window. Leakage, incomplete discharge and residue on the timing node need particular attention.

- **Power-on** adds five seconds to the former delay. The processor waits 12.5 s before audio startup. A separate 550 ms eligibility check still applies.
- **Manual bypass with healthy rails** keeps the existing 550 ms delay. The switch does not restart U33.
- **A rail fault while processing** removes hardware permission. Missing permission can latch a processor fault. Trying to engage effects before qualification can also leave the unit dry until a power cycle. Do not count on automatic re-entry.

## What the models show

The recovery sweep uses a muted left-channel model, two gain modes, 22.1 and 24.65 V rails and independent ±20% corners on C51, C413 and C414. It covers a dip to 15 V, a full outage and a late supply ramp. Each of 96 cases compares two hypothetical contact closure times after the earliest nominal-divider threshold crossing.

| Assumed closure after crossing | Cases over the 5 mV target | Largest modelled peak |
| --- | ---: | ---: |
| 550 ms | 96 of 96 | 8.55 V |
| 7.25 s | 0 of 96 | **0.455 mV** |

The first row illustrates a possible mistimed switch. The real manual delay starts from eligibility, which can occur at any point relative to rail recovery. The second row assumes a working timer. The model uses an ideal switch and a clamped amplifier. It does not predict real relay bounce, physical CT discharge, audible severity or every possible fault.

A separate 192-case cold-start sweep includes a 35 µA C51 leakage screen. The latest crossing of the conservative 0.428 V sense threshold is 2.037 s, leaving 463 ms beyond the longest accepted 10 s delay. The minimum settled A24 is 22.162 V before the 50 mV ripple allowance. The supply calculation still gives 22.120 V at 26 mA. The combined A24 and VMID threshold provides weaker protection against a midpoint-only fault than a dedicated monitor. Test it separately. The 7.47 ms calculated loss-of-rail window at nominal MAIN level also requires real contact timing. Audio performance remains unmeasured.

## One-unit cost and sourcing

The DIY estimate is **NZ$649.46** including GST, delivery and a roll of filament with free printer access. NZ$369.49 is based on allowances. A 10% increase in those allowances gives NZ$686.41. Factory fitting U16 gives NZ$658.12. The NZ$0.54 margin is too small to rely on before checkout. Complete a copy of [quote.csv](quote.csv) and check it with `python3 quote.py path/to/copy.csv`.

| Position | Part | Listed minimum charged |
| --- | --- | ---: |
| C55 | [TDK C2012X7R1E155KT000N](https://www.lcsc.com/product-detail/C338028.html), 1.5 µF, 25 V X7R, 0805 | 2 × US$0.1132 |
| C500, C51, C54 | [Rubycon 35ZLH100MEFC6.3X11](https://www.lcsc.com/product-detail/C109392.html), 100 µF, 35 V, radial | 10 × US$0.0674 |

The three radial positions share one lot. Fit positive to pad 1. Keep C502 separate for its low-leakage reference duty. The [Rubycon data sheet](https://www.rubycon.co.jp/wp-content/uploads/catalog-aluminum/ZLH.pdf) gives a 35 µA leakage limit after two minutes at rated voltage. Confirm actual startup leakage. Allow a 6.8 mm diameter and 12.5 mm height. Each cylinder clears the nearest unrelated pad by at least 1.84 mm. Check actual bodies and lid clearance. The [G01 supervisor listing](https://www.lcsc.com/product-detail/C19653.html) showed zero stock when checked. U26 and U33 require a confirmed source for TPS3808G01DBVR. Both remain allowances.

[TI direct](https://www.ti.com/product/TPS3808/part-details/TPS3808G01DBVR) also showed no stock. The [RS NZ search](https://nz.rs-online.com/web/c/?searchTerm=TPS3808G01DBVR) displayed a five-piece pack for NZ$17.20 excluding GST, but the [pack page](https://nz.rs-online.com/web/p/voltage-supervisors/2184666) showed unavailable. At that price the total would be **NZ$661.24** before any extra freight. The [small-reel DBVT variant](https://nz.element14.com/texas-instruments/tps3808g01dbvt/supervisory-cct-3808g01-sot-23/dp/3123925) has the same electrical part, DBV package and AVW marking per TI's packaging table. It was listed to order with a 13-week lead time. Two at NZ$5.32 each excluding GST would put the total at NZ$653.70 before extra freight. Neither listing establishes a purchasable sub-NZ$650 build.

## Reproduction

From the repository root with KiCad 9.0.2 and its Python bindings, a C++20 compiler and ngspice 44.2, use a fresh output directory. The design script overwrites the derived insert from the C14 master.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c15_design.py
python3 verify_c15.py --review /tmp/c15-review --spice
cmp c15/checks.json /tmp/c15-review/checks.json
```

For the firmware use a full checkout, ARM GCC 14.2.1 and built libDaisy at f715e4875b2d28445d0c11a0a17f064a248f69d0. From the repository root run the following with LIBDAISY_DIR set to the absolute library path.

```sh
cd hardware/firmware/full_engine
make PROFILE=c09 LIBDAISY_DIR="$LIBDAISY_DIR"
make PROFILE=c15 LIBDAISY_DIR="$LIBDAISY_DIR"
python3 ../../models/afx-1000c/c15/firmware/check_pair.py build-c09/afx_1000c_c09.elf build-c15/afx_1000c_c15.elf
```

The two 832,900-byte packed images differ only in the four-byte delay instruction at 0x24005408. The checker also validates the packed sections, reset vector, CRC and hashes. Review the inherited SRAM RWX segment and newlib stub warnings before deployment. The intermediate ELF and HEX are unsuitable for flashing. No target has been programmed or bench tested.
