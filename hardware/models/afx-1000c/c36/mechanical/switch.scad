// AFX-1000C, rear RUN slider. mm. Frame as in C12, +Y points into case.
// Local origin at (63.5, 0, 10.2). Print views put a flat face on the bed.
part="runFrame";
travel=0; // preview, -1.25 to 1.25 for nominal loaded detents
$fn=48;

module block(w,y0,y1,h,zc=0){
    translate([-w/2,y0,zc-h/2]) cube([w,y1-y0,h]);
}

// Key the stationary back plate. Two lugs above the slot, one below.
// Keep the adhesive on the stationary lands well away from the channel.
module keys(relief=0){
    for(x=[-5.6,5.6])translate([x,0,0])
        block(2.4+2*relief,.6,2.05+relief,1.35+2*relief,4.525);
    block(3+2*relief,.6,2.05+relief,1.6+2*relief,-4.4);
}
module frame(){
    difference(){
        union(){
            block(22,-2.9,0,14);
            block(17.4,-.1,.7,10.4);
            keys();
        }
        // The smaller shoulder at the outside traps the paddle.
        block(7.8,-3,-1.3,4.4,.4);
        block(16,-1.4,.8,4.4,.4);
    }
}
module keeper(){
    difference(){
        block(17.4,.7,2.1,10.4);
        block(9.6,.6,2.2,4.9,.4);
        keys(.2);
    }
}
module paddle(){
    // Full height slot in the fork. No friction fit on the switch.
    difference(){
        union(){
            block(4,-5.8,-1.1,3.8,.4);
            block(12,-1.2,.5,3.8,.4);
            block(5.2,.4,3.35,3.8,.4);
        }
        block(2,.5,3.5,4,.4);
    }
}
module gauge(){
    // World coordinates. Two feet seat on the coupon floor. No USB socket.
    difference(){
        union(){
            translate([12,2.7,6.4])cube([63,10,1.6]);
            for(x=[24,70])translate([x,3,2.4])cube([4,9,4.2]);
        }
        translate([16,6.7,6])cylinder(d=3.2,h=3);
        for(x=[61,63.5,66],y=[4.4,7.7])
            translate([x,y,6])cylinder(d=1.1,h=3);
    }
}

if(part=="runFrame")translate([0,0,2.9])rotate([90,0,0])frame();
if(part=="runKeeper")translate([0,0,-.7])rotate([90,0,0])keeper();
if(part=="runPaddle")translate([0,0,1.5])paddle();
if(part=="runGauge")translate([-12,12.7,8])rotate([180,0,0])gauge();

if(part=="assembly"){
    assert(abs(travel)<=1.25);
    color("teal")gauge();
    translate([63.5,0,10.2]){
        color("slategray")frame();
        color("silver")keeper();
        color("orange")translate([travel,0,0])paddle();
        color("black")block(9,4.05,8.05,3.5,-.45);
        color("dimgray")translate([travel*.8,0,0])block(1.5,2.05,4.05,1.5,.3);
    }
}
