// P06 rear contacts. XY fit candidates only. No thermal or electrical approval.
// KiCad coordinates, Y reflected. Pass travel=true to show the full motion envelope.
module rear_contacts(travel=false) {
  g = travel ? 0.15 : 0;
  translate([252.9-g, -120.3-g]) square([3.7+2*g, 3.9+2*g]); // P_U1
  translate([39.4-g, -171.7-g]) square([7.2+2*g, 5.4+2*g]); // P_U7
  translate([292.7-g, -129.3-g]) square([4.6+2*g, 4.6+2*g]); // P_U23
  translate([189.3-g, -131.6-g]) square([2.5+2*g, 3.2+2*g]); // P_U102
  translate([273.2-g, -138.6-g]) square([5.1+2*g, 6.4+2*g]); // P_U8
  translate([291.0-g, -139.8-g]) square([5.3+2*g, 2.4+2*g]); // P_U11
  translate([268.2-g, -115.2-g]) square([17.6+2*g, 5.8+2*g]); // P_U13
  translate([175.9-g, -134.0-g]) square([5.4+2*g, 2.3+2*g]); // P_U20
}
rear_contacts();
