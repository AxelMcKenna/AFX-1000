# Negative 19 V watchdog timing capacitor

N_C1 sits on the back of the board near watchdog N_U3. A 3.40 mm, 0.20 mm timing trace connects the capacitor to pin 2 through a conventional 0.60 mm via with a 0.30 mm drill. A 3.55 mm, 0.30 mm lead connects the capacitor ground to the existing ground via. Shifting the adjacent auxiliary supply via preserves both original 0.30 mm and 0.40 mm supply branches. The layout adds one through via overall. [Native route geometry](native-partitions.json)

The capacitor body clears the board outline and mounting holes by 1.068 mm. The nearest same-side courtyard is N_R9 at 0.567 mm. The minimum fixed-copper spacing on the changed objects is 0.214 mm, and the new drill edges clear the closest pad opening by 0.189 mm. [Assembly clearance](mechanical.json) · [Copper and drill measurements](copper-clearance.json)

KiCad finds 263 opens on this layout and 264 on its parent. Removing the new timing via restores the prior physical pad groups with N_C1 translated to its measured pose. Whole-board copper refill, DRC and fabrication exports remain pending for this study. [Independent route cut](branch-cut.json)

Apply `git apply --unidiff-zero watchdog-timing.patch` in a directory containing the parent PCB named `power_protection.kicad_pcb`. The parent SHA-256 is `bcbcf17e6de2ee4b6765eb31787457673997e37ac95cec0596de7a83ff1f286f` and the resulting study SHA-256 is `0adf33facfbdc6740c658d0be80e8ab84bc7002176201c4f13432d2bcb80a4e2`. [Layout patch](watchdog-timing.patch) · [Parent power board](../two-board-negative-translator-supplies-653/README.md)
