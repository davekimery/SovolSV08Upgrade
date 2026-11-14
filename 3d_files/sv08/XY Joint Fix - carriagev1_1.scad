d_stock = 2.0; // Replace with your caliper measurement (mm) from stock plate MGN12H face to belt back
/* [offsets] */
// [x,y] positve x is to the center of the build area, positvie y is to the rear of the printer
ofsRearLeftPulley = [0.2,-1.2 + d_stock];
// [x,y] positve x is to the center of the build area, positvie y is to the rear of the printer
ofsRearRightPulley = [-0.3,-1.55 + d_stock];
// [x,y] positve x is to the center of the build area, positvie y is to the rear of the printer
ofsFrontLeftPulley = [2,-2.9 + d_stock];
// [x,y] positve x is to the center of the build area, positvie y is to the rear of the printer
ofsFrontRightPulley = [2,-3.1 + d_stock];

/* [settings and options] */

// generate the parts for the right side, otherwise it's for the left side. don't use the mirror function of the slicer - they're not identical
generateRight = false;
// generates a small calibration part that allows testing of hole sizes and the alignment tab that goes into the 2020 extrusion
generateTest = false;
// this option sets the M4 insert for the screw that gets underneath the extruder deeper so you can use the original M4x35 screw with the insert. Only use this if you have no M4x40 or longer with a button head at hand. Recessed inserts are a pain to install by hand
recessedInsert = false;
// if you use pins with a limited length and a bigger head, you can use this option
pinWithHead = true;
// default chamfer size 
defChamfer = 0.9; //.05
// default radius on vertical corners
edgeRad = 1.5; //.05
// big radius around the pulley to the fron
edgeRadPull = 9.4;//.1
// basePosXBackplateEndbig inner radius in the cut section
edgeRadInner = 4.5;//.05
// smaller chamfer for vertical holes
holeChamfer = 0.3; //.05
// hole diameter for M3 screws passing through
holeDiaM3=3.15; //.05
// diameter of M3 screw head. Generates the support for the outward facing holes of the carriage
headDiaM3 = 6.1; //.1
// diameter for M4 screw holes
holeDiaM4=4.3; //.1
// diameter of m4 screw head
headDiaM4 = 7.4;//.1
// i used furniture nuts as 5mm shaft and had to recess them. Only relevant with option "pinWithHead"
headDiaPin = 4.35;//.1
// the usable length of the pin, Only relevant with option "pinWithHead"
pinLen = 40;//.1
// heigth of m4 screw heads - button head
headHM4= 3;//.05
// hole size for threaded M4 heatset insert
holeDiaM4Insert=5.55;//.01
// hole length for threaded M4 heatset insert
holeLenM4Insert=8.1;//.1
// diameter of holes for the 5mm pins holding the pulleys
holeDia5mmShaft = 5;//.01
// diameter of holes for the 5mm pins holding the pulleys in the top part (close but loose fit)
holeDia5mmShaftTop = 5.03;//.01
// the rough spacing between the parts
partSpacing= 3; //.25
// width of the profile alignment pin
baseWProfilePin = 6.2;//.01

// thickness of the cover plate
topThickness = 6; //.1
// the space between the extrudermotor and the gantry underneath minus some clearance - this was as far as i wanted to go. There is less than a mm left
topThicknessExtruder = 4.5;//.1 
// height of start of screw head under the extruder. 2mm is the same as the original
topZScrewheadExtr = 2;//.1
// unless i fucked up there is no parameter below that should need changes

/* [dimensions base] */
// entire len
baseL = 75.15;//.05
// overall width - might increase depending on y offsets
baseW = 45.65;//.05
// height from the bottom of the part to the bottom of the x-axis extrusion 
baseH = 18;//.05
// height from the bottom to the top of the lower pulley standoff
baseHPullLower = 18.6;//.05
// height from the bottom to the top of the higher pulley standoff
baseHPullUpper = 27.7;//.05
// the max height of the base. this is the vertical position where the top cover rests on
baseHmax = 38.2;//.05
// height of the alignment bar in the 2020 extrusion - the test piece will use this also for calculating the height on it
baseHProfilePin = 24.15;//.05
// lenght of the tab
baseLProfilePin = 31;//.1
// x position where the top plate support ends (it always starts at the end of the cut)
basePosXBackplateEnd = 44.1;//.05
// y position of top plate support at start
basePosYBackplateStart = 30;//.05
// y position of top plate support at end
basePosYBackplateEnd = 23.3;//.05
// with of these small vertical stubs that the 2020 extrusion will sit against
baseProfileContactPadW=1.6;//.05
// how far theese pads stick out from the surface
baseProfileContactPadL=1.0;//.05
// heigth s calculated by default
baseProfileContactPadH=baseHmax-defChamfer;
// distance between the to pads center to center
baseProfileContactPadDist=12.5;//.1
// radius of the small bump the tool head will home against
baseBumpStopR = 1.5;//.05
// len of the base to the cutout. Affected also by x offset of the frontroller
baseLB = 49;//.1
// length to the vertical wall against the 2020 extrusion
baseLStartProf = 45.15;//.05
// witdth of the cut out section 
baseWCut =23.3;//.05


/* [dimensions rail carriage] */
// Lenght of that MGN9H carriage in this coordinate system (perpendicular to the rail)
carL = 20.45;//.05
// width of the MGN9H Carriage (along the rail)
carW = 40.3; //.05
// height at which to cut into the base
carbaseH = 8;//.1
// height at which further room is made;
carbaseH2 = 10;//.1
// the length to that relief cut torwards the pulles
carL2 = 25.65;//.05
// tiniy radius in the horizontal corner of the 90 degree step for the carriage
carbaseHRad = 0.5;//.05

/* [dimensions GT2 20T] */
// diameter of contact surfaces 
gtContactDia = 7;//.1
// room for play in the pulley bearings. if your pulley is grinding somewhere you will want to increase this
gtContactH = 0.6;//.1
// heigth of a gt2 pulley
gtH = 9;//.1
// diameter of inner front pulley
gtDia=17;//.1
// diameter of the rear outward pulley
gtDiaRear=18.2;//.1
// diameter of pulley standoffs
gtStandDia = 10;//.1
// radius at bottom for smooth surface attachement
gtStandDiaR = 1.3;//.1

/* [positions] */ 
// unless sovol makes changes to their design there shouldn't be a reason to change any of these positions 
// hole positions for the y carriages - you might have to chage theese if you replace the carriage
posRailCarriageHoles = [[2.65,12.15],[2.65,28.15],[17.65,12.15],[17.65,28.15]];
// position of the rear outward pulley - based on cad - cange with the offsets
posShaftRearPulley = [30.15, 18.8]; //21.75
// position of the front inward pulley - based on cad - cange with the offsets
posShaftFrontPulley = [42.15,6.8];
// holes for the x-axis 2020 extrusions
posXProfileHoles = [[50.15,35.3],[70.15,35.3]];
// additional hole for more rigidity
posExtraHole = [30.15,35.3];
// hole for the bolt in the tensioner on the left side - gains approx 1mm of y travel
posTensionScrewLeft = [30.6,-10,21];
// placement of that small bump stop
posBumpStop = [50.1,10];
// height of the small spacer/washer
posZPulleyTop = 1.1;
// position of where to begin with the reduced height to keep some space for the extrudermotoer
posTopStartRecess = baseL -15;
/*[quality]*/
// minimal angle segment in degrees $fn = 360/$fa for large radi
$fa = 1;
// minimal feature size - keeps $fn smaller for small round features
$fs = 0.1;

// xofs rear pulley
ofsXRP = generateRight ? ofsRearRightPulley[0] : ofsRearLeftPulley[0];
// yofs rear pulley
ofsYRP = generateRight ? ofsRearRightPulley[1] : ofsRearLeftPulley[1];//-1.6
// xofs front pulley
ofsXFP = generateRight ? ofsFrontRightPulley[0] : ofsFrontLeftPulley[0];//2
// yofs front pulley
ofsYFP = generateRight ? ofsFrontRightPulley[1] : ofsFrontLeftPulley[1];//-2.9


module base2d(ofs = 0){
    offset(r=ofs)difference() {
        union() {
            points = [[0,edgeRad],[edgeRad,0],[carL2+edgeRad,0],[baseLB-edgeRadPull+ofsXFP,ofsYFP],[baseLB+ofsXFP ,edgeRadPull+ofsYFP],[baseLB+ofsXFP,baseWCut-edgeRadInner],[baseLB+ofsXFP+edgeRadInner, baseWCut],[baseL-edgeRad,baseWCut],[baseL,baseWCut+edgeRad],[baseL,baseW-edgeRad],[baseL-edgeRad,baseW],[basePosXBackplateEnd-edgeRad,baseW],[carL2+edgeRad,carW],[0+edgeRad,carW],[0,carW-edgeRad]];
            polygon(points = points);
            for (p = [[edgeRad,edgeRad],[edgeRad,carW-edgeRad],[baseL-edgeRad,baseW-edgeRad],[baseL-edgeRad,baseWCut+edgeRad]]) {
                translate(p)circle(edgeRad);               
            }
            translate([baseLB-edgeRadPull+ofsXFP, edgeRadPull+ofsYFP])circle(edgeRadPull); 
        }
        translate([baseLB+edgeRadInner+ofsXFP,baseWCut-edgeRadInner])circle(edgeRadInner);
    }
}


module cover2d(ofs = 0){
    offset(r=ofs)difference() {
        union() {
            points = [[baseLB-2*edgeRadPull+ofsXFP,ofsYFP+edgeRadPull],[baseLB+ofsXFP ,edgeRadPull+ofsYFP],[baseLB+ofsXFP,baseWCut-edgeRadInner],[baseLB+ofsXFP+edgeRadInner, baseWCut],[baseL-edgeRad,baseWCut],[baseL,baseWCut+edgeRad],[baseL,baseW-edgeRad],[baseL-edgeRad,baseW],[basePosXBackplateEnd-edgeRad,baseW],[carL2+edgeRad,carW]];
            polygon(points = points);
            for (p = [[baseL-edgeRad,baseW-edgeRad],[baseL-edgeRad,baseWCut+edgeRad]]) {
                translate(p)circle(edgeRad);               
            }
            hull(){
                translate([carL2+edgeRad, carW-edgeRad])circle(edgeRad); 
                translate([carL2+edgeRad, posShaftRearPulley[1]+ofsYRP-edgeRad*3])circle(edgeRad); 
                translate([basePosXBackplateEnd-edgeRad,baseW-edgeRad])circle(edgeRad); 
               translate([baseLB-edgeRadPull+ofsXFP, edgeRadPull+ofsYFP])circle(edgeRadPull); 
            }
        }
        translate([baseLB+edgeRadInner+ofsXFP,baseWCut-edgeRadInner])circle(edgeRadInner);
    }
}


module chamHole(r,h,c=holeChamfer,el=0.01){
    rotate_extrude()polygon([[0,-el],[r+c+el, -el],[r,c],[r,h-c],[r+c+el,h+el],[0,h+el]]);
}
module chamPin(r,h,c=holeChamfer,el=0.00){
    rotate_extrude()polygon([[0,-el],[r-c-el, -el],[r,c],[r,h-c],[r-c-el,h+el],[0,h+el]]);
}

module m3(l,d=holeDiaM3,c=holeChamfer,el=0.01) {
    chamHole(r = d/2, h = l, c=c, el=el);
}

module m4(l,d=holeDiaM4,c=holeChamfer,el=0.01) {
    chamHole(r = d/2, h = l, c=c, el=el);
}
module m4Head(l,d=holeDiaM4,dh= headDiaM4, lh = headHM4,c=holeChamfer,el=0.01) {
    
    rotate_extrude()polygon([[0,-el],[dh/2+c,-el],[dh/2,c],[dh/2,lh],[d/2+c,lh],[d/2,lh+c],[d/2,l-c],[d/2+c,l+el],[0,l+el]]);

}

module m4Insert(l, c=holeChamfer, cb = defChamfer, el=0.01) {
    rIns = holeDiaM4Insert/2;
    ra = rIns + c +el;
    rh = holeDiaM4/2;
    hc = holeLenM4Insert + rIns-rh +cb;
    rotate_extrude() polygon([[0,-el],[ra,-el],[rIns,cb],[rIns, holeLenM4Insert+cb],[rh,hc],[rh,l-c],[rh+c+el,l+el],[0,l+el]]);
}

module m4InsertRecess(h=baseHmax+topZScrewheadExtr-35,toolDia = 8, el=0.01, c=holeChamfer) {
    
    rIns = holeDiaM4Insert/2;
    ra = toolDia/2 + c +el;
    r = toolDia/2;
    ht = h+holeLenM4Insert;
    hc = h +rIns-r;

    rotate_extrude() polygon([[0,-el],[ra,-el],[r,c],[r,hc],[rIns,h],[rIns,ht],[0,ht]]);
}

module pin(l=baseH,d=holeDia5mmShaft,c=holeChamfer,head,headLen = baseHmax+topThickness - pinLen,headDia = headDiaPin,el=0.01) {
    r = d/2;
    rh = headDia/2;
    if (head){
        rotate_extrude()polygon([[0,-el],[rh+c+el,-el],[rh,c],[rh,headLen],[r,headLen],[r,l-c],[r+c+el,l+el],[0,l+el]]);
    } else {
        chamHole(r = d/2, h = l, c=c, el=el);
    }
}

module carriageCut(el=0.01,rz=0.6) {
    h= carbaseH+el;
    c=defChamfer;
    difference() {
        translate([-el,-el, carbaseH-defChamfer]) cube([carL2+edgeRad+el,carW+2*el,baseH-carbaseH+defChamfer+el]);
        translate([0,0,-el])minkowski() {
                    translate([0,0,0]) rotate_extrude()polygon([[0,0],[c,c],[0,c*2]]);
                    translate([0,0,0]) linear_extrude(height = h-2*c) base2d(-c);
        }
        hull() {
            for (x=[carL + edgeRad+el], y=[edgeRad,carW-edgeRad]) {
                translate([x,y])chamPin(edgeRad+el,carbaseH2); 
            }
            for (x=[carL2 + edgeRad+el], y=[edgeRad,carW-edgeRad]) {
                translate([x,y])chamPin(edgeRad+el,baseH, c=defChamfer); 
            }
        }
        translate([carL-rz,edgeRad,carbaseH])difference(){
            union() {
                translate([0,el,0])cube([max(rz,defChamfer),carW-2*el-2*edgeRad, rz]);
                translate([rz,el,0]) cube([rz,carW-2*el-2*edgeRad,max(rz,defChamfer)]);
            }
            cs = rz*1.44;
            translate([0,0,rz]) rotate([-90,0,0])rotate_extrude()difference(){
                polygon([[0,0],[rz+cs,0],[rz,cs],[rz,carW-cs-2*edgeRad],[rz+cs,carW-2*edgeRad],[0,carW-2*edgeRad]]);
                for (y=[cs,carW-cs-2*edgeRad]) {
                  translate([rz+cs,y])circle(cs); 
                }
            } 
        }
        hull()for(x=[carL2+edgeRad], y=[carW-edgeRad, basePosYBackplateStart+edgeRad])translate([x,y])cylinder(baseHmax,r=edgeRad); 
    }
  
}
module gt2(h=gtH, d=gtDia) {
    rc = gtContactH;
    ri = gtContactDia/2;
    r = d/2;
    rotate_extrude(){
        polygon([[0,0],[ri,0],[ri,-gtContactH],[r-rc,-gtContactH],[r,0],[r,h],[r-rc,h+rc],[ri,h+rc],[ri,h],[0,h]]);
    }
}

module gtStandTall(h=baseHPullUpper-baseH, el=0.01) {
    ri = holeDia5mmShaft /2;
    ra = gtStandDia/2;
    rotate_extrude() {
        difference(){
            polygon([[ri,-el],[ra+gtStandDiaR,-el],[ra,gtStandDiaR],[ra,h],[ri,h]]);
            translate([ra+gtStandDiaR,gtStandDiaR])circle(gtStandDiaR); 
        }
    }
}
module gtStandShort(h=baseHPullLower-baseH, el=0.01) {
    ri = holeDia5mmShaft /2;
    ra = gtStandDia/2;
    rotate_extrude() {
            polygon([[ri,-el],[ra,-el],[ra,h],[ri,h]]);
    }
}

module contactPad(h=baseProfileContactPadH,el=0.01) {

    linear_extrude(height = h)difference(){
        union(){
            hull() {
                for(y=[baseProfileContactPadW/2,-baseProfileContactPadW/2])translate([baseProfileContactPadL/2,y])circle(d=baseProfileContactPadL);
                
            }
            translate([-el,-baseProfileContactPadW/2-baseProfileContactPadL])square([el+baseProfileContactPadL/2,2*baseProfileContactPadL+baseProfileContactPadW]);
        }
        for(y=[baseProfileContactPadW/2+baseProfileContactPadL,-baseProfileContactPadW/2-baseProfileContactPadL])translate([baseProfileContactPadL/2,y])circle(d=baseProfileContactPadL);
    }  
}

module base(h=baseH, c = defChamfer) {
    difference() {
        union() {
            minkowski() {
                    translate([0,0,0]) rotate_extrude()polygon([[0,0],[c,c],[0,c*2]]);
                    translate([0,0,0]) linear_extrude(height = h-2*c) base2d(-c);
            }
            intersection() {
                color("green")translate(posShaftFrontPulley)translate([ofsXFP,ofsYFP, baseH]){ 
                    
                    if (generateRight == true) {
                        gtStandTall(); 
                        } 
                    else {
                        gtStandShort();
                    }
                }
                translate([ofsXFP+baseLB-edgeRadPull,ofsYFP+edgeRadPull])cylinder(baseHmax,r=edgeRadPull-defChamfer); 
            }
            color("green")intersection() {
                translate([carL2+defChamfer,0,0])cube(max(baseL,baseW, baseHPullUpper)); 
                translate(posShaftRearPulley)translate([ofsXRP,ofsYRP, baseH]){
                    if (generateRight) {
                        gtStandShort();}
                    else {
                        gtStandTall();
                    }
                }
            }
            hull()for (x=[baseL-baseWProfilePin/2, baseL - baseLProfilePin]) {
                echo(x);
                translate([x,posXProfileHoles[0][1],0])chamPin(r=baseWProfilePin/2,h=baseHProfilePin,c=defChamfer,el=-0.01); 
            }

            for (x=[basePosXBackplateEnd], y=[posXProfileHoles[0][1]+baseProfileContactPadDist/2,posXProfileHoles[0][1]-baseProfileContactPadDist/2]) {
                echo(x);
                translate([x,y,0])contactPad(); 
            }

            for (p = posRailCarriageHoles) {
                translate(p)cylinder(defChamfer, d= headDiaM3);
                translate(concat(p,[defChamfer-0.01]))cylinder(carbaseH-2*defChamfer, d1 = headDiaM3, d2 = min(headDiaM3,posRailCarriageHoles[0][0]*2));  
            }   
            translate(posBumpStop)translate([0,ofsXFP])chamPin(r= baseBumpStopR, h= baseH, c=defChamfer, el=0); 
            hull(){
                for(p =[[carL2+edgeRad, basePosYBackplateStart+edgeRad],[carL2+edgeRad,carW-edgeRad],[basePosXBackplateEnd-edgeRad,baseW-edgeRad],[basePosXBackplateEnd-edgeRad,basePosYBackplateEnd+edgeRad]/*,[basePosXBackplateStartWide+edgeRad,basePosYBackplateEnd+edgeRad]*/])translate(p)chamPin(r=edgeRad,h=baseHmax, c=defChamfer, el=0);
            }
        }
        for (p = posRailCarriageHoles) {
            translate(p)m3(carbaseH); 
        }

        for (p=posXProfileHoles){
            translate(p)m4Insert(baseHProfilePin); 
        }
        if(recessedInsert)translate(posXProfileHoles[1])m4InsertRecess();
        translate(posExtraHole)m4Insert(baseHmax);
        translate(posShaftFrontPulley)translate([ofsXFP,ofsYFP]){
            pin(baseHPullUpper+defChamfer, head=pinWithHead);
            hs = generateRight ? baseHPullUpper : baseHPullLower;
            translate([0,0,hs])gt2(h= baseHmax); 
        }
        translate(posShaftRearPulley)translate([ofsXRP,ofsYRP]){
            pin(baseHPullUpper+defChamfer, head=pinWithHead);
            hs = generateRight ? baseHPullLower : baseHPullUpper;
            translate([0,0,hs])gt2(d=gtDiaRear, h= baseHmax); 
        }
        carriageCut();

    }
}

module cover(h=topThickness, c = defChamfer) {
    difference() {
        union() {
            minkowski() {
                    translate([0,0,0]) rotate_extrude()polygon([[0,0],[c,c],[0,c*2]]);
                    translate([0,0,0]) linear_extrude(height = h-2*c) cover2d(-c);
            }
            /*if(generateRight==true)color("green")translate(posShaftFrontPulley)translate([ofsXFP,ofsYFP, h])gtStandShort(h=posZPulleyTop);
            if(generateRight==false)color("green")intersection() {
                translate([carL2+defChamfer,0,0])cube(max(baseL,baseW, baseHPullUpper)); 
                translate(posShaftRearPulley)translate([ofsXRP,ofsYRP, h])gtStandShort(h=posZPulleyTop);
            }*/
        }
        /*for (p=posXProfileHoles){
            translate(p)m4Head(topThickness); 
        }*/
        translate(posXProfileHoles[0])m4Head(topThickness);
        translate(posXProfileHoles[1])m4Head(l=topThickness, lh = topThickness-topZScrewheadExtr);
         
        translate(posExtraHole)m4Head(topThickness);
        hs = topThickness+posZPulleyTop;
        translate(posShaftFrontPulley)translate([ofsXFP,ofsYFP]){
            pin(topThickness, d=holeDia5mmShaftTop, head=false);
            //if(generateRight==true)translate([0,0,hs])gt2(h= topThickness); 
        }
        translate(posShaftRearPulley)translate([ofsXRP,ofsYRP]){
            pin(topThickness, d=holeDia5mmShaftTop, head=false);
            //if(generateRight==false)translate([0,0,hs])gt2(d=gtDiaRear, h= topThickness); 
        }
        difference() {
            translate([posTopStartRecess-edgeRad,-0.01,-0.01])cube([baseL,baseW+0.02,topThickness-topThicknessExtruder+defChamfer+0.01]); 
            hull(){
                for (x=[posTopStartRecess-edgeRad], y=[baseW-edgeRad, baseWCut+edgeRad]) {
                    translate([x,y])chamPin(r=edgeRad,c=defChamfer,h=topThickness); 
                }
                for (x=[posTopStartRecess+topThickness-topThicknessExtruder], y=[baseW-edgeRad, baseWCut+edgeRad]) {
                    translate([x,y, topThickness-topThicknessExtruder])chamPin(r=edgeRad,c=defChamfer,h=topThickness); 
                }
            } 
            hull(){
                for (x=[posTopStartRecess+topThickness-topThicknessExtruder, baseL -edgeRad], y=[baseW-edgeRad, baseWCut+edgeRad]) {
                    translate([x,y, topThickness-topThicknessExtruder])chamPin(r=edgeRad,c=defChamfer,h=topThickness); 
                }
            } 
        }
    }
}

module testpiece(){
    h = holeLenM4Insert +2 ;
    w = 20;
    l = baseLProfilePin + 20;

    hp = h + baseHProfilePin -baseH;
    
    difference() {
        union() {
            hull()for( x = [l/2,-l/2]) translate([x,0])chamPin(h=h, r=w/2,el=0,c=defChamfer); 
            
            hull()for( x= [baseLProfilePin/2,-baseLProfilePin/2])translate([x,0])chamPin(h=hp, r=baseWProfilePin/2,el=0, c=defChamfer);             
        }
        for (x=[baseLProfilePin/2 -3 ,-baseLProfilePin/2 +3]) {
            translate([x,0])m4Insert(hp); 
        }
        translate([-l/2,0])m3(l=h); 
        translate([l/2,0])pin(l=h+holeChamfer, head=pinWithHead);
    }

}

module spacer(h= 10.3, da = 9, di=holeDia5mmShaft+0.1, dat=7, hdat = 0.6, c=holeChamfer){
    rotate_extrude()polygon([[di/2+c,0],[da/2,0],[da/2,h-hdat],[dat/2,h-hdat],[dat/2,h],[di/2,h],[di/2,c]]);

}

m = generateRight? 1: 0;
mn =  generateRight? 0: 1;
if(generateTest==false)mirror([0,m,0])translate([0,-ofsYFP])base();
if(generateTest==false)mirror([0,mn,0])translate([2*baseL-baseLB+partSpacing,-ofsYFP+partSpacing-baseWCut,topThickness])/*rotate([0,0,180])*/rotate([0,180,0])cover();
ys = generateRight==false ? -4.5-partSpacing : 4.5 +partSpacing;
if(generateTest==false)translate([4.5,ys])spacer();
if(generateTest==false)translate([13.5+partSpacing,ys])spacer(h=posZPulleyTop);
if(generateTest==true)testpiece();
