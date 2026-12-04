# Analog output supervisor trace

The In5.Cu bend on ANA_OUTPUT_OK moves 0.120 mm in each axis to match power revision 656. Minimum measured spacing from the two edited trace sections to foreign fixed copper is 0.3100 mm. KiCad reopened the centered-divider layout with all physical pad groups preserved and 240 open connections. Full refill and board-wide DRC on this revision are pending.

Apply `git apply --unidiff-zero analog-output.patch` in a copy of the parent PCB directory. The verified result SHA-256 is `67bbb4bc278211f505fd55db56ac78c6279976fbe4be952a2a6ba830d0f8be3f`. [Parent layout](../power_protection.kicad_pro) · [Route and connectivity](route.json) · [Copper clearance](clearance.json) · [Patch](analog-output.patch)
