# LT3090 DD-10 manufacturer solder lands

P_U10 and P_U11 use Analog Devices drawing 05-08-1699 Rev C for the 3 × 3 mm DD package. The ten rectangular peripheral lands measure 0.700 × 0.250 mm on 0.500 mm pitch. Their outside span is 3.550 mm and the inside gap is 2.150 mm. The exposed pad measures 1.650 × 2.380 mm. Four stencil windows cover 63.1% of the exposed pad. The preceding generic footprint used 0.850 mm long peripheral lands. [Manufacturer drawing, page 33](https://www.analog.com/media/en/technical-documentation/data-sheets/3090fa.pdf#page=33) · [Library and mounted geometry](package.json)

KiCad preserves all physical pad groups through the package substitution, with 209 connections still open. All 3,420 assembled pad nets retain their assignments. Only the footprint references of these two regulators change. The nearest unrelated copper lies 0.223 mm from the evaluated lands. Their top courtyards have at least 0.400 mm clearance at P_U10 and 0.320 mm at P_U11. The closest via drills to package openings measure 0.475 and 0.160 mm respectively. [KiCad project](power_protection.kicad_pro) · [Assembled netlist comparison](netlist-comparison.json) · [Physical pad groups](topology.json) · [Copper gaps](land-clearance.json)

E14 and P03 generate the same package pattern and report zero ERC violations. Their 417 and 692 numbered pad-net assignments respectively match their original netlists. The complete hierarchy retains its two watchdog ERC warnings. [Standalone source checks](canonical-checks.json) · [Assembly ERC](erc.json)

Whole-board refill and strict design-rule verification are in progress.
