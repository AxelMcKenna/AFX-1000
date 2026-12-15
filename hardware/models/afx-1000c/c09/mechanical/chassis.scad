// Millimetres. Frame coordinates in locations.scad look down on the assembled unit.
include <locations.scad>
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
module socket(x,y,h,t=1.3){
    difference(){box(x+2*t,y+2*t,h);translate([0,0,-.1])box(x,y,h+.2);}
}
// 0.9 mm elastic loop. A 45-degree lip keeps the loop on each post.
module springPost(h){
    bore(3.8,h);
    translate([0,0,h-.9])cylinder(d1=3.8,d2=5.2,h=.7);
    translate([0,0,h-.21])bore(5.2,.21);
}
module releaseMount(){
    // Shallow supports for sensor bridge. Centre AS5600 on the bearing axis.
    at(pivot){
        translate([0,0,32.5])bore(16,6.3);
        for(x=[-15,15]) translate([x,0,23.6])bore(7,15.2);
        for(a=stops)rotate(a) translate([25.5,0,40.9])bore(5,7);
    }
    at(springAnchor,40.9)springPost(8.6);
}
module releaseBores(){
    at(pivot){
        translate([0,0,31])bore(10.1,12);
        for(x=[-15,15])translate([x,0,23])bore(2.55,11);
    }
}
module keyMount(p){at(p,35.4)socket(6.45,6.45,3.4,1.15);}
module keyBore(p){at(p,37)bore(5.5,6);}
// Standalone fit coupon. Use the same dimensions and modules as the lid.
module fit(){
    pair=[[249,78],[249+keys[4][0]-keys[3][0],78]];
    difference(){
        union(){
            translate([241,47,roof])cube([88,55,top-roof]);
            releaseMount();
            for(p=pair)keyMount(p);
        }
        releaseBores();
        for(p=pair)keyBore(p);
    }
}
module lid(){
    difference(){
        union(){
            translate([0,0,roof])rounded(2.4);
            for(p=pots)at(p,32.9)socket(10.3,11.7,5.9);
            for(p=keys)keyMount(p);
            for(p=slides)at(p,35.6)socket(p[2],p[3],3.2);
            releaseMount();
            // Three separate digit apertures with a shared rear retaining rail.
            at([158,25],33.6)socket(47.5,20.0,5.2);
            // Glue-in ribs under the long edges of the hand surface.
            for(y=[96,121]) translate([9,y,34])cube([168,1.6,4.8]);
        }
        for(p=screws)at(p,37)bore(3.4,6);
        for(p=pots)at(p,37)bore(8.3,6);
        for(p=keys)keyBore(p);
        for(p=leds)at(p,37)bore(3.25,6);
        for(p=digits)at(p,37)box(13.2,19.5,6);
        for(p=slides)at(p,37)box(p[4],p[5],6);
        // Eight foil electrodes go in the shallow top recess below a continuous film.
        at([109,135],40.35)box(76,17,1);
        for(i=[0:7])at([77.5+i*9,141],37)bore(1.8,6);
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
            // Seed carrier 80 x 48 on the left of the service well.
            for(x=[123,197],y=[27,69])translate([x,y,0])bore(6,8.4);
            // Retaining rails for the protected power branch and breakouts.
            for(x=[119,157])translate([x,84,2.2])cube([2,47,6]);
            for(x=[188,216])translate([x,92,2.2])cube([2,34,6]);
        }
        for(p=screws)at(p,25)bore(2.55,16);
        for(b=boards)at(b)for(x=[4,96],y=[4,96])translate([x,y,1.6])bore(2.55,8);
        for(x=[123,197],y=[27,69])translate([x,y,1.6])bore(2.55,8);
        for(x=[235,259,294,318]){
            translate([x,-1,20])rotate([-90,0,0])bore(9,6);
            translate([x,7.6,6.9])box(10.6,10.4,20);
        }
        // Low voltage module windows. Confirm actual supplier breakouts before printing.
        for(a=[[31,20,12,7],[59,20,13,9],[162,20,14,8]])
            translate([a[0],1,a[1]-a[3]/2])box(a[2],6,a[3]);
        for(x=[26:8:98])translate([x,d-3,13])cube([3,5,14]);
        for(x=[230:8:310])translate([x,d-3,13])cube([3,5,14]);
    }
}
module keycap(){
    // B3F-1000 projection 0.9 nominal. Leave room for stroke and overlay.
    translate([0,0,3.1])bore(11,2.6);
    bore(5.05,3.25);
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
    translate([0,0,-11.7])bore(9.6,11.9);
    hull(){bore(16,4);translate([25.5,0,0])bore(12,4);}
    translate([25.5,0,0])bore(12,12);
    translate([springRadius,0,3])springPost(5);
}
module keeper(){
    difference(){bore(14,5);translate([0,0,-.1])bore(6.25,2.2);translate([0,0,2.5])bore(9.85,3);}
}
module bridge(){
    difference(){
        box(37,24,2.4);
        for(x=[-15,15])translate([x,0,-1])bore(3.4,5);
        translate([0,0,-1])box(14,12,5);
        // A recessed seat sets the height of the 21 mm AS5600 breakout.
        translate([0,0,1.5])box(21.6,21.6,1.2);
    }
}
module splice(){box(16,60,2.4);}
module split(n){
    intersection(){
        translate([seam*n,-1,-1])cube([n==0?seam:w-seam,d+2,70]);
        children();
    }
}
translate([0,d,0])mirror([0,1,0]){
    if(part=="fit")translate([-241,-47,-23.6])fit();
    if(part=="baseL")split(0)tray();
    if(part=="baseR")split(1)tray();
    if(part=="lidL")translate([0,0,-32.9])split(0)lid();
    if(part=="lidR")translate([0,0,-23.6])split(1)lid();
    if(part=="assembly"){
        color("#343943")tray();
        color("#252932")lid();
        for(i=[0:9])color("#707981")at(pots[i],top+1)knob(i>=2 && i<=5);
        for(p=keys)color("#d9d9d0")at(p,39.5)keycap();
        for(p=leds)color("#ffae34")at(p,39)bore(3,3);
        for(b=boards)color("#07554d")at(b,b[0]>200?6.4:8.4)cube([100,100,1.6]);
        at(pivot,41.5)color("#f8903a")rotate(-leverLimit)lever();
        at(pivot,27.1)keeper();
        at(pivot,21.2)bridge();
    }
}
if(part=="dial")knob(true);
if(part=="knob")knob();
if(part=="keycap")keycap();
if(part=="lever")translate([0,0,11.7])lever();
if(part=="keeper")keeper();
if(part=="bridge")bridge();
if(part=="splice")splice();
