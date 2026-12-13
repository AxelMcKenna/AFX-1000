// 2D fit study in mm, KiCad board datum with Y reflected. No fabrication approval.
travel = false; // true shows the full swept area under +/-0.15 mm placement error
module p06_trial_strips(travel=false) {
    t = travel ? 0.15 : 0;
    translate([195.5-t, -124.6-t]) square([2.5+2*t, 1.5+2*t]); // P_U101
    translate([229.25-t, -143.75-t]) square([3.5+2*t, 1.5+2*t]); // P_U22
}
p06_trial_strips(travel);
