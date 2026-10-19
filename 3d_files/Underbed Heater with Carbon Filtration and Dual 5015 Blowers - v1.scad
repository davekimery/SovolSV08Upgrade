// ============================================================================
// SOVOL SV08 UNDER-BED DUAL-5015 SLOT HEATER, 4x1 ANYCUBIC CARBON SCRUBBER
// & STEALTHCHANGER / TACO-BED 10MM BED RISER KIT (COMPLETE REVISION 5)
// ============================================================================
// Material Recommendation: PET-CF (Annealed at 105C optional), 4 walls, 25% infill
// Supports Required: NONE (100% self-supporting geometry across all 4 parts)
//
// HOW TO EXPORT STLs IN OPENSCAD:
// 1. Change part_select below to:
//    - "assembly"    -> 3D visualization with 5015 fans, carbon blocks, raised SV08 bed & airflow arrows
//    - "cutaway"     -> Cross-section view showing internal air paths, snout sockets & under-bed jet
//    - "part_a"      -> Top 4x1 Anycubic Carbon Filter Cassette Tray (with full-depth finger scoops)
//    - "part_b"      -> Bottom Dual-5015 Suction Plenum + 7mm Under-Bed Slot Nozzle
//    - "part_c"      -> 80mm Rear Enclosure Exhaust Port Blanking Plug
//    - "part_d"      -> SV08 10mm Bed Riser & Anti-Taco Center Support Spacer Kit (9 pieces)
//    - "print_plate" -> Parts A, B, and C laid flat on the SV08 350x350 build plate
// 2. Press F6 (Render) -> File -> Export -> Export as STL.
// ============================================================================

/* STREAMING_CHUNK:Configuring user-adjustable Customizer parameters and tolerances... /
/ [Render & View Selection] */
// Select which component or visualization to render
part_select = "assembly"; // ["assembly", "cutaway", "part_a", "part_b", "part_c", "part_d", "print_plate"]

// Explode distance (mm) for "assembly" mode (set to 0.0 to see fully seated assembly)
explode_mm = 22.0; // [0:1:40]

// Show visual-only 5015 blowers, carbon blocks, raised SV08 bed & airflow arrows
show_hardware_visuals = true;

// Enable full-depth thumb/finger pull scoops on Part A for removing tight carbon blocks
enable_scoops = true;

/* [Anycubic AirPure Carbon Block Dimensions] */
// Nominal Anycubic block is 38.5 x 38.5 x 18.0 mm; +0.3 mm XY clearance for slip fit
carbon_xy = 38.8;
carbon_z  = 18.5;
// Width of bottom support perimeter shelf under each carbon block
ledge_width = 3.0;

/* [Main Housing & Plenum Geometry] */
// Wall thickness between adjacent carbon cells
cell_wall = 3.6;
// Total X span across the 4 linear carbon pockets (4 * 38.8 + 3 * 3.6 = 166.0 mm)
cells_span_x = 4 * carbon_xy + 3 * cell_wall;
// Outer X width of Part A and Part B (180.0 mm)
body_width_x = 180.0;
// Outer Y depth of Part A and Part B (56.0 mm — fits cleanly inside 58 mm SV08 rear trough)
body_depth_y = 56.0;
// Floor thickness under carbon pockets in Part A
tray_floor_z = 2.5;
// Total Z height of Part A (21.0 mm)
part_a_height = tray_floor_z + carbon_z;

/* STREAMING_CHUNK:Defining Dual-5015 blower cradle and under-bed slot jet parameters... /
/ [Part B: Dual-5015 & Under-Bed Slot Nozzle Parameters] */
// Base floor thickness of Part B (houses 4x 10x2mm magnets)
floor_base_z = 2.6;
// 5015 Radial Blower Pocket Height (15.0 mm blower + 0.4 mm clearance)
fan_pocket_z = 15.4;
// Upper Suction Equalization Plenum Height above the 5015 blowers
suction_plenum_z = 10.0;
// Total Z height of Part B main body (28.0 mm)
part_b_height = floor_base_z + fan_pocket_z + suction_plenum_z;

// X positions of the two 5015 radial blowers
fan_centers_x = [-45.0, 45.0];

// Converging Front Diffuser & Under-Bed Horizontal Slot Nozzle (-Y direction)
diffuser_len_y   = 10.0; // Y transition from main box (Y=-28) to slot entrance (Y=-38)
slot_len_y       = 26.0; // Horizontal slot projection under raised bed (Y=-38 to Y=-64)
slot_outer_z     = 7.0;  // 7.0 mm tall outer slot (clears 10.0 mm raised bed gap by 3.0 mm)
slot_floor_z     = 1.2;  // Bottom floor thickness of slot nozzle
slot_roof_z      = 1.2;  // Top roof thickness of slot nozzle
slot_channel_z   = slot_outer_z - slot_floor_z - slot_roof_z; // 4.6 mm internal jet height
slot_side_wall_x = 2.4;  // Left/right outer wall thickness of slot
vane_count       = 5;    // 5 internal splitter vanes = 6 parallel channels (zero-support bridging)
vane_thick_x     = 1.2;  // Thickness of each internal splitter vane

/* [Fasteners, Magnets & SV08 Bed Riser Dimensions] */
m3_clear_d       = 3.4;  // M3 screw clearance hole
m3_cbore_d       = 6.5;  // M3 socket head cap screw counterbore
m3_cbore_h       = 3.5;
m3_insert_d      = 4.7;  // Bore for M3 x 5mm OD x 4mm Voron-style heat-set insert
m3_insert_h      = 6.0;
magnet_d         = 10.2; // Pocket diameter for 10x2mm neodymium disc magnet
magnet_h         = 2.2;  // Pocket depth for 10x2mm magnet

// Corner M3 post coordinates (outside carbon pockets in both X and Y)
post_x = body_width_x / 2 - 3.5; // +/- 86.5 mm
post_y = body_depth_y / 2 - 4.5; // +/- 23.5 mm

// SV08 Bed Riser Height (10.0 mm lift for StealthChanger + Under-Bed Slot Clearance)
bed_raise_z = 10.0;

$fn = 64;

/* STREAMING_CHUNK:Creating reusable geometric helper modules for rounded boxes and arrows... */
// ============================================================================
// HELPER MODULES
// ============================================================================

// Centered X/Y box with rounded vertical edges, sitting on Z = 0
module rounded_box(wx, wy, hz, r) {
hull() {
for (sx = [-1, 1], sy = [-1, 1]) {
translate([sx * (wx / 2 - r), sy * (wy / 2 - r), 0])
cylinder(r = r, h = hz);
}
}
}

// 3D Flow Arrow for visualizing air movement in Assembly / Cutaway views
module flow_arrow_vertical(len = 14, r_shaft = 1.3, r_head = 3.2, h_head = 5.0) {
translate([0, 0, -len / 2]) {
// Arrowhead pointing -Z (downward)
cylinder(r1 = 0, r2 = r_head, h = h_head);
// Shaft
translate([0, 0, h_head])
cylinder(r = r_shaft, h = len - h_head);
}
}

module flow_arrow_horizontal_neg_y(len = 18, r_shaft = 1.3, r_head = 3.0, h_head = 5.5) {
rotate([90, 0, 0]) {
cylinder(r1 = r_shaft, r2 = r_shaft, h = len - h_head);
translate([0, 0, len - h_head])
cylinder(r1 = r_head, r2 = 0, h = h_head);
}
}

/* STREAMING_CHUNK:Building Part A (4x1 Anycubic Carbon Filter Cassette with full-depth finger scoops)... */
// ============================================================================
// MODULE: PART A — 4x1 ANYCUBIC CARBON FILTER CASSETTE TRAY
// Prints flat on Z=0 with ZERO supports. Includes full-depth finger scoops.
// ============================================================================
module part_a_carbon_cassette() {
wall_thickness_y = (body_depth_y - carbon_xy) / 2; // 8.6 mm front/rear wall thickness
wall_center_y    = (carbon_xy / 2) + (wall_thickness_y / 2); // 23.7 mm

difference() {
    // 1. Main Outer Block with Rounded Vertical Corners
    rounded_box(body_width_x, body_depth_y, part_a_height, 4.0);

    // 2. Four Individual 38.8 x 38.8 mm Filter Pockets & Lower Airflow Openings
    start_x = -cells_span_x / 2 + carbon_xy / 2;
    for (i = [0 : 3]) {
        cell_cx = start_x + i * (carbon_xy + cell_wall);

        // Upper Pocket for Anycubic Carbon Block (38.8 x 38.8 x 18.5 mm)
        translate([cell_cx, 0, tray_floor_z])
            linear_extrude(height = carbon_z + 1.0)
                square([carbon_xy, carbon_xy], center = true);

        // Lower Airflow Through-Hole (leaves 3.0 mm perimeter support ledge)
        flow_xy = carbon_xy - 2 * ledge_width; // 32.8 x 32.8 mm opening
        translate([cell_cx, 0, -0.5])
            linear_extrude(height = tray_floor_z + 1.0)
                square([flow_xy, flow_xy], center = true);

        // Full-Depth Semicircular Thumb/Finger Pull Scoops on Front & Rear Top Rim
        // Cuts completely through the 8.6 mm front & rear walls into each pocket
        // so you can directly pinch the carbon block to lift it out.
        if (enable_scoops) {
            for (sy = [-1, 1]) {
                translate([cell_cx, sy * wall_center_y, part_a_height])
                    rotate([90, 0, 0])
                        cylinder(d = 16.0, h = wall_thickness_y + 4.0, center = true);
            }
        }
    }

    // 3. Four Corner M3 Mounting Clearance Holes + SHCS Counterbores
    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([sx * post_x, sy * post_y, -0.5])
            cylinder(d = m3_clear_d, h = part_a_height + 1.0);

        translate([sx * post_x, sy * post_y, part_a_height - m3_cbore_h])
            cylinder(d = m3_cbore_d, h = m3_cbore_h + 0.5);
    }
}


}

/* STREAMING_CHUNK:Building Part B (Dual-5015 Suction Plenum and 7mm Under-Bed Slot Nozzle)... */
// ============================================================================
// MODULE: PART B — DUAL-5015 SUCTION PLENUM & 7MM UNDER-BED SLOT JET NOZZLE
// Prints flat on Z=0 with ZERO supports.
// Features:
//  - Solid 3.2 mm rear & side walls (zero rear slots)
//  - Contoured 5015 blower cradles + internal snout receiver sockets
//  - Airtight tapered converging front ramp (zero roof slots)
//  - 6-channel vane-supported 7.0 mm tall under-bed slot nozzle
// ============================================================================
module part_b_dual5015_slot_plenum() {
y_front_box  = -body_depth_y / 2;                       // -28.0 mm
y_slot_start = y_front_box - diffuser_len_y;            // -38.0 mm
y_slot_tip   = y_slot_start - slot_len_y;               // -64.0 mm
ramp_start_z = floor_base_z + fan_pocket_z;             // 18.0 mm outer ramp start height

difference() {
    // --------------------------------------------------------------------
    // 1. OUTER SOLID SHELL (Main Plenum Box + Converging Ramp + Slot Jet)
    // --------------------------------------------------------------------
    union() {
        // A. Main Rear Plenum Box (180 x 56 x 28 mm)
        rounded_box(body_width_x, body_depth_y, part_b_height, 4.0);

        // B. Converging Front Diffuser Ramp (Y = -28 to -38 mm)
        // Slopes cleanly from Z = 18.0 mm at box front down to Z = 7.0 mm at slot
        hull() {
            translate([0, y_front_box + 0.5, ramp_start_z / 2])
                cube([body_width_x, 1.0, ramp_start_z], center = true);
            translate([0, y_slot_start, slot_outer_z / 2])
                cube([body_width_x, 0.2, slot_outer_z], center = true);
        }

        // C. Horizontal Under-Bed Slot Jet Nozzle (Y = -38 to -64 mm, Z = 7.0 mm)
        translate([0, (y_slot_start + y_slot_tip) / 2, slot_outer_z / 2])
            cube([body_width_x, slot_len_y, slot_outer_z], center = true);
    }

    // --------------------------------------------------------------------
    // 2. UPPER SUCTION EQUALIZATION PLENUM (Z = 18.0 to 28.0 mm)
    // Collects filtered air from all 4 carbon blocks above and feeds both
    // 5015 circular intakes below.
    // --------------------------------------------------------------------
    translate([0, 0, floor_base_z + fan_pocket_z])
        linear_extrude(height = suction_plenum_z + 1.0)
            offset(r = 3.0)
                offset(r = -3.0)
                    square([cells_span_x, carbon_xy], center = true);

    // --------------------------------------------------------------------
    // 3. CONTOURED DUAL-5015 RADIAL BLOWER CRADLES (Z = 2.6 to 18.0 mm)
    // Rear inner wall at Y = +24.8 mm leaves a solid 3.2 mm rear wall.
    // --------------------------------------------------------------------
    for (fcx = fan_centers_x) {
        // Main 5015 Scroll Housing Cavity (centrifugal snail shell + mounting ears)
        translate([fcx, 2.3, floor_base_z]) {
            // Circular scroll body (D = 50.0 mm)
            cylinder(d = 50.0, h = fan_pocket_z + 0.5);
            // Square corner relief for 5015 mounting ears (51.0 x 45.0 mm)
            translate([0, 0, (fan_pocket_z + 0.5) / 2])
                cube([51.2, 45.0, fan_pocket_z + 0.5], center = true);
        }

        // Tangential Exit Snout Receiver Socket (Left side of each 5015 fan)
        // Snout outer width = 20.4 mm, plugs into front bulkhead down to Y = -25.5 mm
        snout_cx = fcx - 15.0;
        translate([snout_cx, -14.0, floor_base_z + (fan_pocket_z + 0.5) / 2])
            cube([20.6, 23.0, fan_pocket_z + 0.5], center = true);

        // Top-Rear Cable Exit Notch (3.5 x 4.0 mm at top of rear wall)
        translate([fcx - 12.0, body_depth_y / 2, part_b_height - 2.0])
            cube([3.5, 10.0, 4.5], center = true);
    }

    // --------------------------------------------------------------------
    // 4. SEALED TAPERED DIFFUSER & 6-CHANNEL UNDER-BED SLOT PASSAGES
    // Smoothly transitions from the internal 5015 snout throats (Z = 2.6..13.6)
    // at Y = -25.5 mm down into the 6 horizontal slot channels (Z = 1.2..5.8)
    // so that the angled outer ramp roof remains 100% solid and uncut.
    // --------------------------------------------------------------------
    // A. Tapered Snout-to-Manifold Transition Passages (Y = -25.0 to -31.0 mm)
    for (fcx = fan_centers_x) {
        snout_cx = fcx - 15.0;
        hull() {
            // At 5015 snout exit face (Y = -25.0 mm): 16.5 mm wide x 11.0 mm tall
            translate([snout_cx, -25.0, floor_base_z + 5.5])
                cube([16.5, 1.0, 11.0], center = true);
            // Inside converging header (Y = -31.0 mm): widens to 76 mm & drops ceiling to Z = 10.5 mm
            translate([fcx, -31.0, slot_floor_z + 4.6])
                cube([76.0, 1.0, 9.2], center = true);
        }
    }

    // B. Full-Width Cross-Equalizer & 6 Vane-Divided Channels (Y = -30.5 to -65.0 mm)
    total_inner_x = body_width_x - 2 * slot_side_wall_x; // 175.2 mm
    num_channels  = vane_count + 1;                      // 6 channels
    chan_width_x  = (total_inner_x - vane_count * vane_thick_x) / num_channels;
    chan_start_x  = -total_inner_x / 2 + chan_width_x / 2;

    for (c = [0 : num_channels - 1]) {
        ch_x = chan_start_x + c * (chan_width_x + vane_thick_x);

        // Converging section per channel (Y = -30.5 to -38.0 mm)
        hull() {
            translate([ch_x, -30.5, slot_floor_z + 4.5])
                cube([chan_width_x, 1.0, 9.0], center = true);
            translate([ch_x, y_slot_start, slot_floor_z + slot_channel_z / 2])
                cube([chan_width_x, 0.5, slot_channel_z], center = true);
        }

        // Straight Horizontal Slot Channel under Bed (Y = -38.0 to -65.0 mm)
        translate([ch_x, (y_slot_start + y_slot_tip - 1.0) / 2, slot_floor_z + slot_channel_z / 2])
            cube([chan_width_x, slot_len_y + 2.0, slot_channel_z], center = true);
    }

    // --------------------------------------------------------------------
    // 5. FOUR CORNER M3 HEAT-SET INSERT BORES (Top Face of Part B)
    // --------------------------------------------------------------------
    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([sx * post_x, sy * post_y, part_b_height - m3_insert_h])
            cylinder(d = m3_insert_d, h = m3_insert_h + 0.5);
    }

    // --------------------------------------------------------------------
    // 6. FOUR BOTTOM NEODYMIUM MAGNET POCKETS (10x2 mm Disc Magnets)
    // Anchors unit to the SV08 ferromagnetic steel deck without drilling.
    // --------------------------------------------------------------------
    for (mx = [-68.0, 68.0], my = [-16.0, 18.0]) {
        translate([mx, my, -0.2])
            cylinder(d = magnet_d, h = magnet_h + 0.2);
    }
}


}

/* STREAMING_CHUNK:Building Part C (80mm Rear Enclosure Exhaust Blanking Cover) and Part D (10mm Bed Spacers)... */
// ============================================================================
// MODULE: PART C — 80MM REAR ENCLOSURE EXHAUST PORT BLANKING PLUG
// Seals the rear 80mm exhaust fan cutout on pre-cut SV08 enclosure kits during
// ABS/ASA/PA/PPS prints so warm chamber air cannot leak out the back.
// ============================================================================
module part_c_rear_exhaust_plug() {
plate_xy   = 84.0;
plate_z    = 3.0;
hole_pitch = 71.5; // Standard 80mm fan M3 bolt spacing
plug_od    = 75.6; // Fits inside 76-80mm rear fan cutout
plug_lip_z = 4.0;

difference() {
    union() {
        // Flat sealing flange
        rounded_box(plate_xy, plate_xy, plate_z, 6.0);
        // Inner pilot ring
        translate([0, 0, plate_z])
            cylinder(d = plug_od, h = plug_lip_z);
    }
    // Hollow inner recess (saves filament while keeping 3.0 mm solid face)
    translate([0, 0, plate_z])
        cylinder(d = plug_od - 4.8, h = plug_lip_z + 1.0);

    // 4x M3 mounting holes (71.5 x 71.5 mm standard 80mm fan pattern)
    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([sx * hole_pitch / 2, sy * hole_pitch / 2, -0.5])
            cylinder(d = m3_clear_d, h = plate_z + plug_lip_z + 1.0);
    }
}


}

// ============================================================================
// MODULE: PART D — SV08 10MM BED RISER & "TACO BED" FIX SPACER KIT (9 PIECES)
// Raises the SV08 bed by 10.0 mm for StealthChanger Z-clearance and opens a
// 10.0 mm channel underneath the bed for the Part B 7.0 mm slot nozzle.
// ============================================================================
module part_d_bed_riser_spacers() {
// 1. Six Outer M4 Mount Spacers (Left & Right bed edges, M4x35mm SHCS)
// Includes 1.25 mm upper pilot boss that seats into the recessed SV08 bed frame pockets
for (i = [0 : 5]) {
col = i % 3;
row = floor(i / 3);
translate([(col - 1) * 22.0, row * 22.0, 0]) {
difference() {
union() {
cylinder(d = 14.0, h = bed_raise_z);
translate([0, 0, bed_raise_z])
cylinder(d = 10.2, h = 1.25);
}
translate([0, 0, -0.5])
cylinder(d = 4.4, h = bed_raise_z + 2.5);
}
}
}

// 2. Three Center-Spine Anti-Taco Support Pucks (30 mm OD)
// Sit along X=0 (front, center, rear) under the 3 internal bed pan screws
// to prevent the SV08 bed from sagging 1 mm in the middle at 105-110C.
for (j = [0 : 2]) {
    translate([(j - 1) * 36.0, -28.0, 0]) {
        difference() {
            cylinder(d = 30.0, h = bed_raise_z + 1.75);
            // Top pocket clears the protruding pan screw head while supporting the boss
            translate([0, 0, bed_raise_z - 1.25])
                cylinder(d = 10.0, h = 4.0);
        }
    }
}


}

/* STREAMING_CHUNK:Creating visual-only 3D models of 5015 blowers, carbon blocks, SV08 bed, and arrows... */
// ============================================================================
// VISUAL-ONLY HARDWARE MODELS (Shown in "assembly" and "cutaway" modes)
// ============================================================================

// Visual 5015 Centrifugal Blower (50 x 50 x 15 mm with top intake & -Y snout)
module visual_5015_blower() {
color([0.82, 0.16, 0.16, 0.92])
difference() {
union() {
// Main snail scroll housing
translate([0, 2.3, 0])
cylinder(d = 48.8, h = 15.0);
// Tangential exit snout pointing toward -Y
translate([-15.0, -14.0, 7.5])
cube([19.8, 22.0, 15.0], center = true);
// Mounting lugs
for (ang = [45, -135]) {
rotate([0, 0, ang])
translate([26.0, 0, 0])
cylinder(d = 7.5, h = 15.0);
}
}
// Top circular intake opening (D = 31 mm) + impeller hub preview
translate([0, 2.3, 3.0])
cylinder(d = 31.0, h = 13.0);
// Snout exit bore
translate([-15.0, -20.0, 7.5])
cube([16.5, 12.0, 11.8], center = true);
}
// Inner impeller hub
color([0.25, 0.25, 0.28, 1.0])
translate([0, 2.3, 2.0])
cylinder(d = 18.0, h = 10.5);
}

// Visual Anycubic Activated Carbon Honeycomb Block (38.5 x 38.5 x 18.0 mm)
module visual_carbon_block() {
color([0.20, 0.21, 0.23, 0.94])
translate([0, 0, 9.0])
cube([38.4, 38.4, 18.0], center = true);
}

// Visual Raised SV08 Heated Bed Rear Section + 10mm Spacers + Airflow Arrows
module visual_environment_and_airflow(exp) {
start_x = -cells_span_x / 2 + carbon_xy / 2;

// 1. Four Anycubic Carbon Blocks (lifted in exploded view)
for (i = [0 : 3]) {
    cell_cx = start_x + i * (carbon_xy + cell_wall);
    translate([cell_cx, 0, part_b_height + tray_floor_z + 1.8 * exp])
        visual_carbon_block();

    // Stage 1 Light-Blue Intake Arrows (Chamber Air -> Carbon Blocks)
    color([0.35, 0.78, 1.0, 0.9])
        translate([cell_cx, 0, part_b_height + part_a_height + 2.2 * exp + 14.0])
            flow_arrow_vertical(len = 14);
}

// 2. Two 5015 Radial Blowers (drop into Part B cradles)
for (fcx = fan_centers_x) {
    translate([fcx, 0, floor_base_z + 0.5 * exp])
        visual_5015_blower();

    // Stage 2 Cyan Plenum Arrows (Carbon Outlet -> 5015 Circular Intakes)
    color([0.0, 0.90, 0.90, 0.9])
        translate([fcx, 2.3, floor_base_z + fan_pocket_z + 6.0 + 0.8 * exp])
            flow_arrow_vertical(len = 11);
}

// 3. Stage 4 Orange High-Velocity Under-Bed Slot Jet Arrows (-Y direction)
color([1.0, 0.45, 0.10, 0.95]) {
    for (ax = [-70, -35, 0, 35, 70]) {
        translate([ax, -body_depth_y / 2 - diffuser_len_y - slot_len_y - 4.0, slot_outer_z / 2])
            flow_arrow_horizontal_neg_y(len = 20);
    }
}

// 4. Ghost Preview of Raised SV08 Heated Bed (10.0 mm gap above Z=0 floor)
color([0.30, 0.75, 0.40, 0.85]) {
    for (sx = [-1, 1]) {
        translate([sx * 82.0, -54.0, 0])
            cylinder(d = 14.0, h = bed_raise_z);
    }
}
color([0.55, 0.60, 0.68, 0.32]) {
    // Rear section of SV08 bed carrier pan sitting at Z = 10.0 mm
    translate([0, -68.0, bed_raise_z + 4.0])
        cube([196.0, 56.0, 8.0], center = true);
}


}

/* STREAMING_CHUNK:Rendering the selected view or exportable STL component... */
// ============================================================================
// MASTER RENDER DISPATCHER
// ============================================================================
if (part_select == "assembly") {
// Part B on the bottom deck (Z = 0)
color([0.18, 0.20, 0.24, 1.0])
part_b_dual5015_slot_plenum();

// Part A seated on top of Part B (or exploded upward by explode_mm)
color([0.26, 0.54, 0.96, 1.0])
    translate([0, 0, part_b_height + explode_mm])
        part_a_carbon_cassette();

if (show_hardware_visuals) {
    visual_environment_and_airflow(explode_mm);
}


}
else if (part_select == "cutaway") {
// Seated cross-section slicing open the right half (X > 45 mm)
difference() {
union() {
color([0.18, 0.20, 0.24, 1.0])
part_b_dual5015_slot_plenum();
color([0.26, 0.54, 0.96, 1.0])
translate([0, 0, part_b_height])
part_a_carbon_cassette();
}
translate([45.0, -80.0, -1.0])
cube([100.0, 140.0, 80.0]);
}
if (show_hardware_visuals) {
visual_environment_and_airflow(0.0);
}
}
else if (part_select == "part_a") {
part_a_carbon_cassette();
}
else if (part_select == "part_b") {
part_b_dual5015_slot_plenum();
}
else if (part_select == "part_c") {
part_c_rear_exhaust_plug();
}
else if (part_select == "part_d") {
part_d_bed_riser_spacers();
}
else if (part_select == "print_plate") {
// Ready-to-slice layout for the SV08 350x350 build plate (zero supports)
translate([0, 50.0, 0])
part_a_carbon_cassette();
translate([0, -25.0, 0])
part_b_dual5015_slot_plenum();
translate([0, -125.0, 0])
part_c_rear_exhaust_plug();
}