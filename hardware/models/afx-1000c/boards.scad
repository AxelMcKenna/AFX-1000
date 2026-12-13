// Board envelopes only. No electrical or chassis fit approval.
signal_outline = [[180.0, 47.0], [184.0, 47.0], [184.0, 44.0], [248.0, 44.0], [248.0, 47.0], [288.0, 47.0], [288.0, 53.0], [298.0, 53.0], [298.0, 104.0], [184.0, 104.0], [180.0, 104.0], [180.0, 105.0], [30.0, 105.0], [30.0, 42.0], [180.0, 42.0]];
module afx1000c(explode=0) {
    color("#16585b") linear_extrude(1.6) polygon(signal_outline);
    color("#247960") translate([116,108,explode]) cube([160,70,1.6]);
    // Transparent protected distribution bay. Its circuits are still required.
    color([1,0.53,0.12,0.35]) translate([30,108,0]) cube([81,70,1.6]);
}
afx1000c();
