# Positive divider and op-amp supply routing

The existing 100 kΩ +12 V lower-divider resistor P_R27 moves to the back at (59.0, 173.0) mm. Its feedback land reaches the amplifier feedback group in 18.727 mm with one transfer. Its ground land reaches the load-return contact E_J3 pin 2 in 22.459 mm with one transfer. The +19 V lower divider and the reference retain their separate connector pickups. On reopening the native file, P_R27 pin 1 joins P_C39 pin 2, P_R26 pin 2 and P_U5 pin 6.

The P_C59 100 nF bypass ground now uses a 1.057 mm, 0.4 mm wide front trace. Its existing ground via moves from (68.0, 165.0) to (69.4, 165.0) mm, giving 0.200 mm of drill-edge clearance to the nearest mounted land. The original ground conductor still reaches the via, which lies within the captured In1 and In6 ground fills. The 1 µF capacitor P_C60 joins P_C59 in 2.5 mm. P_C59 reaches the op-amp supply in 14.875 mm using three transfers. The 0.5 mm RAW_P22 supply branch reaches that group in 40.005 mm using one additional transfer.

KiCad reloaded the staged parent at 327 open connections and the incremental board at 323. The complete bypass, both dividers, all three connector pickups and the source branch passed the saved-board physical connection checks. Each checked conductor has its intended net and no dangling endpoint.

The same local changes were applied to the repaired paired-disconnect layout. All 143 geometry changes on that parent and 812 local changes survived the object-level merge. Its saved board has 318 open connections before the guarded refill. The assembly remains in staging. Dedicated Kelvin isolation after refill, +12 V power distribution, loop interaction, all remaining connectivity, and fabrication approval are open.

The binary patch reconstructs the local 323-open board on the exact parent in the directory above. The patch record includes SHA-256 hashes for forward and reverse replay. The paired-disconnect records describe its separate native integration.
