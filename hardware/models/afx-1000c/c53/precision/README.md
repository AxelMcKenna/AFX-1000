# AFX-1000C · C53 Home 129k

**Engineering review only. Hold orders, fabrication, flashing and powered use.** This assembly uses a specified 129 kΩ resistor at W.R43. It removes hand selection from the 130 kΩ stock while keeping the C53 copper, stencil, harnesses, enclosure, audio circuit, controller and firmware. The startup circuit still needs bench qualification.

[Offline assembly map](assembly.html) · [One-unit estimate](estimate.csv) · [Power SMT list](power-smt.csv) · [Placement file](positions.csv) · [Kit checks](kit.json) · [Electrical results](results.json)

## Separate the two 0805 resistors

| Position | Order code | Value | Purpose |
| --- | --- | --- | --- |
| W.R43 | **KOA Speer RN73H2ATTD1293B25** | **129 kΩ, 0.1%, 25 ppm/°C** | U18 startup threshold |
| W.R10 | UNI-ROYAL 0805W8F1303T5E | 130 kΩ, 1% | U5 timing |

Keep W.R43 in its labelled tape until placement. The [KOA sheet](https://www.koaspeer.com/pdfs/RN73H.pdf) flags unmarked E192 values. Identify the part by its bag and verify its value before soldering. The manufacturer code has two consecutive Ts after 2A. The [Mouser NZ order code](https://nz.mouser.com/en/ProductDetail/KOA-Speer/RN73H2ATTD1293B25?qs=pJKkPLTLvBimHKawbvhWXw%3D%3D) is **660-RN73H2ATD1293B25**. Apply the assembly label **C53 Home 129k** beside the C53 POWER S2 identification. The silk alone cannot distinguish the two builds.

**NZ$801.52 for one DIY unit including 15% GST and delivery allowances.** The listing showed 1,434 available and NZ$0.677 for one cut-tape part before GST, rounded to NZ$0.78 including GST. The previous NZ$800.74 estimate already allowed NZ$30 for Mouser. The 100-piece purchase for W.R10 stays. Freight totals NZ$179.48 assuming free element14 delivery. Add NZ$29.90 if ineligible. The estimate assumes free printer access and paid filament. It excludes tools, labour, rework and qualification. Recheck all prices, stock and freight before ordering.

## Electrical limits

The installed allowance is ±0.5% on **each** of R43 through R46. For R43 that means 128.355–129.645 kΩ. Over 0–70 °C the nominal budget uses 0.1% initial tolerance and up to 0.1125% temperature change from 25 °C. This leaves about 0.287% for the combined effects of soldering, aging and other shifts. KOA specifies separate tests and qualifies several limits by resistance value. Confirm installed performance across the intended conditions for all four parts.

| Model check | Observed range or limit |
| --- | --- |
| 512 static combinations with 5 mV additional reference error in either direction | Enable at 4.0556–4.2526 V on VANA, reset at 2.9015–3.3534 V |
| [64 ramp, override and dip simulations](transients.csv) at two step sizes | Enable at 4.0665–4.2779 V on STAR5. After the 0.50 V dip EN stayed above 2.336 V from 50 µs onward. |
| [Eight faster starts](fast.csv) at 0.5355 V/ms | Minimum margin 18.33 mV for ±5 mV additional error, 9.98 mV for ±10 mV |
| Adverse static case with 10 mV additional error | **4.0473 V, below the 4.05 V target.** A fast ramp can hide this shortfall. |

The 5 mV allowance is a proposed limit on extra reference error beyond the original 2.5 V ±0.25% and ±12 mV offset budget. The modeled low endpoint leaves 5.61 mV. Adding the absolute contributions of the C53 copper offsets gives a conservative 2.27 mV across the sampled DC cases, leaving about **3.34 mV**. That calculation excludes switching noise and startup transients. The ±10 mV sensitivity case prevents a blanket pass. Check very slow ramps, reference settling, ground bounce and residual charge as well as fast ramps.

The [original circuit study](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c52/startup/gate/README.md) describes leakage and shutdown assumptions. The fixtures impose STAR5 and a settled reference. They do not close the loop with the real supply, eFuse and controller. A controller that stalls the input before U4 starts remains a risk. Verify the shared reference, U11 shutdown, repeated restarts, overload response, residual heating and boost headroom. Validate bypass, latency, distortion, noise and switching clicks with all controls and LEDs active.

## Matched files

Use the 129k ZIP as a set. The [base C53 review](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c53/README.md) describes the mechanics and harnesses. Its 130 kΩ selection instructions apply only to the earlier build. The 129k generator updates the value in the KiCad project, schematic PDF, symbol, BOM, placement data, locator and estimate. The PCB file differs only in the R43 value field.

1. Verify the ZIP against `SHA256SUMS`. Open `assembly.html` locally and choose W.R43. Confirm U18 pin 1 at lower right in the top view. Check R44 at 499 kΩ and R45 and R46 at 309 kΩ. Keep the U5 commercial timer within 0–70 °C.
2. Pair W with C49 audio on C47B, A.C500 at 47 µF, the C48B controller and the historical C49 firmware reference for drawing checks only. Check `non-smt.csv`, `wiring.html` and `harness.html`. W.J4 takes four direct-solder 22 AWG leads. Defer termination until after the fit review. Leave W.J24 pin 2 empty.
3. Review `fit/print.csv`, `fit/mounts.csv` and `fit/bundle.svg` before a fit trial. The bundled sheet uses staggered lengths for up to 30 mm of lift. The [separate 40 mm soft-cord trial](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c53/cord/README.md) uses a different route and marks. Neither verifies the scheduled four equal 170 mm leads. Keep the wires uncut. Verify actual cable clearance and lever return. The ZIP includes 37 meshes, three KiCad projects, schematic PDFs and application source. It excludes manufacturing plots, the SDK and flash images. The C49 reference retains bare-metal syscall and executable segment warnings.

The [C53 firmware candidate](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c53/firmware/README.md) bounds the heap and fixes a startup fault in the C49 reference. Under forced memory exhaustion C49 terminated before reaching its error handler. The revised candidate reached that handler in all 85 emulated audio allocation failures. The updated review ZIP includes source, RUNTIME.md and the ARM emulation results. Neither profile is cleared for flashing.

From the model directory with the repository root on PYTHONPATH, run `python3 verify_c53_precision.py`. Add `--spice` for the 72 transient fixtures. For the full archive use `--meshes PATH_TO_C49_REVIEW_ZIP --sdk PATH_TO_BUILT_LIBDAISY --archive NEW_OUTPUT_ZIP` with the Arm toolchain on PATH and Python 3.12 with `unicorn==2.1.4`.
