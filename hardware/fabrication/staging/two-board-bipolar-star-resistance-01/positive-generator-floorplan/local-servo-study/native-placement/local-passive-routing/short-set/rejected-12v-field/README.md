# Rejected +12 V copper trial

A full KiCad refill of 601 zones tested the existing local +12 V regulator and disconnect placement using six current-carrying layers. The source section used 93 plated transfers, the common-source section used five, and the output section used two.

Only the regulator-to-first-MOSFET section connected. Its calculated copper resistance at 85 °C and 70 µm copper was 0.8813 mΩ, 0.8161 mΩ and 0.8074 mΩ at mesh spacings of 0.25, 0.15 and 0.10 mm. The common-source lands and the second-MOSFET-to-output lands remained in different native KiCad pad groups. Checks at 0.15, 0.10 and 0.075 mm also found both sections open. The +12 V path therefore has no finite end-to-end resistance in this layout.

The comparison patch reconstructs the rejected native board on the corrected short-SET floorplan in the parent directory. The trial itself began on an earlier saved board that still had four unrelated +19 V SET conductors assigned to the wrong net. The corrected branch and the newer dual-regulator staging retain their proper assignments. Use the patch only to reproduce the recorded +12 V failure.
