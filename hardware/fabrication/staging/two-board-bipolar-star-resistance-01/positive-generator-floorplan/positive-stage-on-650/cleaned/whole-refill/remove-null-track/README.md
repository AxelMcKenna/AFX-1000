# Remove the zero-length track at the 5 V via

Native DRC on the 263-open whole-board refill found one crossing marker and zero schematic-parity findings. The marker paired a zero-length F.Cu track at (41.75, 146.75) with an E28 master-enable track 0.39998 mm away. The entire zero-length copper shape lies inside the existing 5 V via at that position.

The patch deletes only the redundant track. The union of routed copper retains its exact area. An independent KiCad load of the corrected file reports 263 opens. The validation records both track identifiers, the via identifier and the original DRC marker. [Geometry and connectivity](fix.json) · [Exact incremental patch](remove-null-track.patch) · [Replay hashes](patch.json)
