# Ground return at the disconnect permission receiver

The OK_5 route joins E_U12 pin 4 to E_U11 pin 8 on the regulator-enable trial. Reshaping a neighboring PWR_N12_OV_OK trace on In1 shortens that section from 7.75 mm to 5.11 mm and restores ground beneath the front-layer receiver trace. The only remaining interruptions in direct ground coverage are the approximately 0.50 mm clearances around the route’s own two vias. [Refilled ground coverage](ground.json)

KiCad counted 272 open connections before and after a full refill. The saved board produced zero geometry violations and zero schematic-parity differences. All other physical land groups retained their prior connectivity. [Physical groups before refill](preflight.json) · [Full refill](comparison.json)

In a copy of the power project, apply the patch to the board with SHA-256 `a049db93ec4a9a599861c9f3b9885c79646bd40570a2c5189e4b32e4ca662f4e`. The resulting PCB has SHA-256 `fa7f890a3698d0c99860ae6e5b48d7414a5cfb74a7a7c25275bdbc68723202ac`. Applying and reversing the patch reproduced both files exactly. [Board patch](grounded.patch)
