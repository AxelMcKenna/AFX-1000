// Millimetres. Frame coordinates in locations.scad look down on the assembled unit.
include <../../c10/mechanical/locations.scad>
// C12 power board, independent of the insert and the tray joint.
carrier=[12,2.7];
pwrHoles=[[4,4],[90,4],[4,54],[90,54]];
keyHole=10; flange=11.4; flangeTop=1.8;
assert(roof-36-flangeTop>0.75 && keyHole-9>=1 && flange-keyHole>=1.3);
part="assembly";
$fn=36;
w=334; d=157; floor_z=2.4; roof=38.6; top=41; seam=186;
module rounded(h,r=5,inset=0) {
    hull()for(x=[5,w-5],y=[5,d-5])translate([x,y,0])bore(2*(r-inset),h);
}
pivot=[292,78]; stops=[-39,39];
module at(p,z=0){translate([p[0],p[1],z]) children();}
module box(x,y,h){translate([-x/2,-y/2,0]) cube([x,y,h]);}
module bore(d,h){cylinder(d=d,h=h);}
// Boss shoulder is the PCB top datum, 10 mm below the deck.
module boss(p){
    at(p,31)difference(){bore(6.6,7.8);translate([0,0,-.2])bore(2.55,6);}
}
// 0.9 mm elastic loop. A 45-degree lip keeps the loop on each post.
module springPost(h){
    bore(3.8,h);
    translate([0,0,h-.9])cylinder(d1=3.8,d2=5.2,h=.7);
    translate([0,0,h-.21])bore(5.2,.21);
}
module releaseMount(){
    at(pivot){
        for(a=stops)rotate(a) translate([25.5,0,40.9])bore(5,7);
    }
    at(springAnchor,40.9)springPost(8.6);
}
module releaseBores(){
    at(pivot){
        translate([0,0,37])bore(10.1,6);
    }
}
module keyBore(p){at(p,37)bore(keyHole,6);}
// Standalone fit coupon. Use the same dimensions and modules as the lid.
module fit(){
    pair=[[249,78],[249+keys[4][0]-keys[3][0],78]];
    difference(){
        union(){
            translate([241,47,roof])cube([88,55,top-roof]);
            releaseMount();
            for(p=[[248,58],[264,58]])boss(p);
        }
        releaseBores();
        for(p=pair)keyBore(p);
    }
}
module displayBores(){
    for(p=digits)at(p,37)box(13.6,20,6);
}
module lid(){
    difference(){
        union(){
            translate([0,0,roof])rounded(2.4);
            for(p=mounts)boss(p);
            for(p=leds)at(p,32.6)bore(3.95,6.2);
            releaseMount();
            // Recessed touch well. Film lies on solder mask, not suspended on the lid.
            at([109,135],31.5)box(80,21,7.4);
        }
        for(p=screws)at(p,37)bore(3.4,6);
        for(p=pots)at(p,37)bore(8.3,6);
        for(p=keys)keyBore(p);
        for(p=leds)at(p,32.4)bore(2.7,9);
        displayBores();
        for(i=[0:3])at(slides[i],37)box(slots[i][0],slots[i][1],6);
        at([109,135],30.9)box(76,17,11);
        releaseBores();
    }
}
module tray(){
    difference(){
        union(){
            difference(){
                rounded(roof);
                translate([0,0,floor_z])rounded(roof,5,2.4);
            }
            for(p=screws)at(p)bore(8,roof);
            for(b=boards)at(b)for(x=[4,96],y=[4,96])translate([x,y,0])bore(7.6,b[0]>200?6.4:8.4);
            // Each RCA is trapped radially by the back wall and axially by the rear rail.
            for(x=[235,259,294,318]) {
                translate([x-5.7,2.2,2.3])cube([11.4,13.5,4.7]);
                for(j=[-6.75,5.35])translate([x+j,2.2,6.8])cube([1.4,14,15]);
                translate([x-5.7,12.8,6.8])cube([11.4,2,14]);
            }
            at(carrier)for(q=pwrHoles)at(q)bore(7.6,6.4);
        }
        at(carrier)for(q=pwrHoles)at(q,1.6)bore(2.55,8);
        for(p=screws)at(p,25)bore(2.55,16);
        for(b=boards)at(b)for(x=[4,96],y=[4,96])translate([x,y,1.6])bore(2.55,8);

        for(x=[235,259,294,318]){
            translate([x,-1,20])rotate([-90,0,0])bore(9,6);
            translate([x,7.6,6.9])box(10.6,10.4,20);
        }
        // Low voltage module windows. Confirm actual supplier breakouts before printing.
        for(a=[[35.5,9.8,17,10],[63.5,10.2,18,11],[162,20,14,8]])
            translate([a[0],1,a[1]-a[3]/2])box(a[2],6,a[3]);
        for(x=[26:8:98])translate([x,d-3,13])cube([3,5,14]);
        for(x=[230:8:310])translate([x,d-3,13])cube([3,5,14]);
    }
}
module keycap(){
    // Install from the rear. The flange is captured between the PCB and roof.
    bore(4.2,1.2);
    translate([0,0,.95])bore(flange,flangeTop-.95);
    translate([0,0,1.7])bore(9,6.8);
}
module slidecap(dry=false){
    // Pocket fits the switch fin. Broad flange prevents the cap falling out.
    difference(){
        union(){
            box(5.5,6,dry?3.35:1.9);
            translate([0,0,dry?3.2:1.8])box(dry?3.65:4,dry?3.6:3.9,6);
        }
        translate([0,0,-.2])box(dry?1.8:2.32,dry?1.8:2.32,dry?2.6:4.6);
    }
}
module knob(big=false){
    r=big?14:9;
    difference(){
        union(){
            bore(2*r+1,14);
            for(i=[0:23])rotate(15*i)translate([r,0,1])bore(1.6,11);
        }
        translate([0,0,-.1])bore(6.5,5.6);
        translate([0,0,5.3])intersection(){bore(6.35,7.1);translate([-4,-1.68,0])cube([8,6,7.1]);}
        translate([-.6,3,13])cube([1.2,r,2]);
    }
}
module lever(){
    // Slip through the lid from above, bond lower magnet carrier after insertion.
    translate([0,0,-4.6])bore(9.6,4.8);
    hull(){bore(16,4);translate([25.5,0,0])bore(12,4);}
    translate([25.5,0,0])bore(12,12);
    translate([springRadius,0,3])springPost(5);
}
module keeper(){
    // Bottom pocket faces the sensor. Top recess fits the rotating shaft.
    difference(){bore(14,4.1);translate([0,0,-.1])bore(6.25,2.2);translate([0,0,2.5])bore(9.85,2);}
}
module splice(){box(16,60,2.4);}
module split(n){
    intersection(){
        translate([seam*n,-1,-1])cube([n==0?seam:w-seam,d+2,70]);
        children();
    }
}
translate([0,d,0])mirror([0,1,0]){
    if(part=="fit")translate([-241,-47,-31])fit();
    if(part=="baseL")split(0)tray();
    if(part=="baseR")split(1)tray();
    if(part=="lidL")translate([0,0,-31])split(0)lid();
    if(part=="lidR")translate([0,0,-31])split(1)lid();
    if(part=="assembly"){
        color("#343943")tray();
        color("#252932")lid();
        for(i=[0:9])color("#707981")at(pots[i],top+1)knob(i>=2 && i<=5);
        for(p=keys)color("#d9d9d0")at(p,36)keycap();
        for(p=leds)color("#ffae34")at(p,31)bore(2.3,10.2);
        for(b=boards)color("#07554d")at(b,b[0]>200?6.4:8.4)cube([100,100,1.6]);
        color("#16433c")at(carrier,6.4)difference(){
            cube([94,58,1.6]);
            for(q=pwrHoles)at(q,-.1)bore(3.2,2);
        }
        // Capacitor and socket height envelopes, including cable bends.
        at(carrier,8){
            color("navy")at([80.5,36])bore(10,16);
            color("navy")at([85,18])bore(5,12);
            color("green")translate([67.5,16.3,2.5])cube([13.5,8.5,4]);
            color("ivory")for(q=[[40.75,36],[52,36],[89,40]])at(q)box(13,7,18);
        }
        at(pivot,41.4)color("#f8903a")rotate(-leverLimit)lever();
        at(pivot,34.3)keeper();
        color("#06524d")translate([0,0,29.4])linear_extrude(1.6)difference(){
            polygon(panel);
            for(p=mounts)at(p)circle(d=3.2);
        }
        for(i=[0:3])at(slides[i],i==2?34.9:36.45)slidecap(i==2);
        for(p=digits)at(p,31)box(12.6,19,8);
        at([184.62,66.13],15)box(18,52,14.4);
    }
}
if(part=="dial")knob(true);
if(part=="knob")knob();
if(part=="keycap")keycap();
if(part=="lever")translate([0,0,4.6])lever();
if(part=="keeper")keeper();
if(part=="slide")slidecap();
if(part=="dry")slidecap(true);
if(part=="splice")splice();

// Fit parts reuse the actual cut geometry and rear datums.
if(part=="digitsFit")translate([-131,40,-roof])mirror([0,1,0])difference(){
    translate([131,10,roof])cube([54,30,top-roof]);
    displayBores();
}
module rearFit(x,width,depth,height){
    translate([-x,depth,0])mirror([0,1,0])intersection(){
        translate([x,0,0])cube([width,depth,height]);
        tray();
    }
}
if(part=="powerFit")rearFit(9,68,14,19);
if(part=="rcaFit")rearFit(224,22,18,29);
if(part=="serviceFit")rearFit(149,26,10,29);
