// C20 replacement right tray, AV-5 coupon and sliding keys. All dimensions in mm.
// The unmirrored frame looks down with the rear wall at Y=0.
use <../../c12/mechanical/chassis.scad>
$fn=48;
part="rcaFit";
stations=[235,259,294,318];
deck=12;
slotY=12.95;
slotDepth=3.2;
keyThickness=2.8;
// Optional pad built up in the print Z direction. Dry fit the flat key first.
takeup=0;
assert(takeup>=0 && takeup<=1.4);
assert(slotY-2.4>10.2 && slotDepth-keyThickness>=0.39);

// Open at the top until the jack is in place. The two feet carry the body.
// The central 6.2 mm channel stays open below the key for insulated leads.
module cradle(x) {
    translate([x,0,0])difference(){
        union(){
            for(side=[0,1])scale([side==0 ? 1 : -1,1,1]){
                translate([3.1,2.3,2.3])cube([4.9,17,deck-2.3]);
                translate([5.45,2.3,deck-.1])cube([2.55,17,20.6-deck+.1]);
            }
            // Flat strain relief land, behind the two termination tabs.
            translate([-4,19,2.3])cube([8,6,1.3]);
        }
        translate([-6.85,slotY,deck])cube([13.7,slotDepth,10]);
    }
}

// Print on its broad face. Two corner chamfers lead into the capture slots.
module jackKey(){
    linear_extrude(height=keyThickness)
        polygon([[-5.9,0],[5.9,0],[6.5,.6],[6.5,10],[-6.5,10],[-6.5,.6]]);
    if(takeup>0)translate([-4,1,keyThickness-.1])cube([8,8,takeup+.1]);
}
module installedKey(x){
    translate([x,slotY+slotDepth,deck])rotate([90,0,0])jackKey();
}
module rearTray(){
    difference(){
        union(){
            difference(){
                tray();
                // Excise the C12 fixed saddle only. Preserve wall, posts and floor.
                for(x=stations)translate([x-6.8,2.4,2.4])cube([13.6,14,19.6]);
            }
            for(x=stations)cradle(x);
        }
        for(x=stations){
            translate([x,-.1,20])rotate([-90,0,0])cylinder(d=9.6,h=3,$fn=64);
            // Plug shoulder relief. Keep 1.6 mm wall behind the recess.
            translate([x,-.1,20])rotate([-90,0,0])cylinder(d=15.2,h=.9,$fn=64);
        }
    }
}
module coupon(){
    intersection(){
        translate([224,0,0])cube([22,29,29]);
        rearTray();
    }
}
if(part=="jackKey")jackKey();
if(part=="rcaFit")translate([-224,29,0])mirror([0,1,0])coupon();
if(part=="baseR")translate([0,157,0])mirror([0,1,0])split(1)rearTray();
if(part=="review"){
    color("#3e5260")rearTray();
    for(x=stations)color("#fa9d44")installedKey(x);
}
// Avoid a tangent to the x=179 mm screw post at the old coupon's right edge.
// The installed service window and its 162 mm centreline are unchanged.
if(part=="serviceFit")rearFit(150,24,10,29);
