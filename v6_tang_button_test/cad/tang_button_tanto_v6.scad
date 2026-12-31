// ============================================================================
// Instant Double Tanto v6.0 — Video-2 Z-Direction Blade-Tang Push-Button Lock
// Verification Prototype (Scheme A · Straight Short Tanto · Zero Supports!)
// ============================================================================

include <params_v6.scad>;

PART = "assembly_open"; // blade_trainer | tang_button | handle_mid_frame | handle_shell_own | handle_shell_comp | print_plate_1x | assembly_closed | assembly_open

// ----------------------------------------------------------------------------
// Straight Rectangular-Rounded Handle 2D Profile
// ----------------------------------------------------------------------------
module handle_2d_base() {
    union() {
        // 1. Main rectangular Tsuka body (X in [-98, 0], Y in [-17, +17])
        polygon([
            [  0.0, -17.0], [  0.0,  17.0],
            [-93.5,  17.0], [-96.2,  15.6], [-97.6,  13.0], [-98.0,  9.5],
            [-98.0,  -9.5], [-97.6, -13.0], [-96.2, -15.6], [-93.5, -17.0]
        ]);
        // 2. Twin Compact Front Guard Ears (Marten prototype style)
        for (sy = [-1, 1]) {
            hull() {
                translate([ -4.6, sy * 15.0]) circle(r = 4.8);
                translate([ -1.8, sy * 16.5]) circle(r = 1.8);
                translate([ -1.5, sy * 11.5]) circle(r = 1.5);
                translate([-11.5, sy * 14.5]) circle(r = 2.6);
            }
        }
    }
}

module handle_2d_ext_front() {
    union() {
        handle_2d_base();
        translate([0, -17.0]) square([4.5, 34.0]);
    }
}

module frame_outer_2d() {
    intersection() {
        offset(delta = -SEPT_INSET) handle_2d_ext_front();
        translate([-110, -30]) square([110.0, 60.0]);
    }
}

module handle_2d(inset = 0) {
    if (inset <= 0.01) {
        handle_2d_base();
    } else {
        intersection() {
            offset(delta = -inset) handle_2d_ext_front();
            translate([-110, -30]) square([110.0 - min(inset, 0.35), 60.0]);
        }
    }
}

// Rectangular cross-section with smooth 1.6 mm rounded outer corners (strictly flush Z!)
module handle_slab_rect_rounded(z0, z1, r_top = 0, r_bot = 0) {
    h = z1 - z0;
    steps = 3;
    if (r_top > 0) {
        translate([0, 0, z0])
            linear_extrude(height = h - r_top + 0.02)
                handle_2d(0);
        dz = r_top / steps;
        for (i = [0 : steps - 1]) {
            frac = (i + 1) / steps;
            ins = r_top * (1 - sqrt(1 - frac * frac));
            h_step = (i == steps - 1) ? dz : (dz + 0.02);
            translate([0, 0, z1 - r_top + i * dz])
                linear_extrude(height = h_step)
                    handle_2d(ins);
        }
    } else if (r_bot > 0) {
        dz = r_bot / steps;
        for (i = [0 : steps - 1]) {
            frac = (steps - i) / steps;
            ins = r_bot * (1 - sqrt(1 - frac * frac));
            translate([0, 0, z0 + i * dz])
                linear_extrude(height = dz + 0.02)
                    handle_2d(ins);
        }
        translate([0, 0, z0 + r_bot])
            linear_extrude(height = h - r_bot)
                handle_2d(0);
    } else {
        translate([0, 0, z0]) linear_extrude(height = h) handle_2d(0);
    }
}

// Zero-Snap 45-deg Chamfered Box-Tray Alignment Rim
module box_tray_rim(z_base, dir_z) {
    n_s = 3;
    for (i = [0 : n_s - 1]) {
        h_seg = RIM_H / n_s;
        z_seg = dir_z > 0 ? (z_base - 0.04 + i * h_seg) : (z_base + 0.04 - (i + 1) * h_seg);
        taper = (i == 0) ? 0.0 : (i == 1 ? 0.25 : 0.50);
        translate([0, 0, z_seg])
            linear_extrude(height = h_seg + 0.04)
                difference() {
                    handle_2d_base();
                    offset(delta = -(RIM_WALL - taper)) handle_2d_ext_front();
                }
    }
}

// Helper: Chunky Chamfered Pre-Snap Alignment Dowel
module alignment_dowel(xy, z_base, dir_z) {
    h_cyl = DOWEL_H - 0.45;
    if (dir_z < 0) {
        translate([xy[0], xy[1], z_base - h_cyl])
            cylinder(d = DOWEL_DIA, h = h_cyl + 0.25);
        translate([xy[0], xy[1], z_base - DOWEL_H])
            cylinder(d1 = DOWEL_DIA - 0.70, d2 = DOWEL_DIA, h = 0.48);
    } else {
        translate([xy[0], xy[1], z_base - 0.25])
            cylinder(d = DOWEL_DIA, h = h_cyl + 0.25);
        translate([xy[0], xy[1], z_base + h_cyl - 0.03])
            cylinder(d1 = DOWEL_DIA, d2 = DOWEL_DIA - 0.70, h = 0.48);
    }
}

// Helper: Wide M2x5 Free-Clearance Bore + Ø5.50 Flat-Head Countersink
module m2_screw_bore(xy, z_outer, z_inner, z_cbore, dir_from_outer) {
    cone_h = 1.20;
    if (dir_from_outer < 0) {
        translate([xy[0], xy[1], z_inner - 0.5])
            cylinder(d = M2_CLEAR_D, h = (z_outer - z_inner) + 1.0);
        translate([xy[0], xy[1], z_cbore])
            cylinder(d = M2_HEAD_D, h = (z_outer - z_cbore) + 0.5);
        translate([xy[0], xy[1], z_cbore - cone_h])
            cylinder(d1 = M2_CLEAR_D, d2 = M2_HEAD_D, h = cone_h + 0.02);
    } else {
        translate([xy[0], xy[1], z_outer - 0.5])
            cylinder(d = M2_CLEAR_D, h = (z_inner - z_outer) + 1.0);
        translate([xy[0], xy[1], z_outer - 0.5])
            cylinder(d = M2_HEAD_D, h = (z_cbore - z_outer) + 0.5);
        translate([xy[0], xy[1], z_cbore - 0.02])
            cylinder(d1 = M2_HEAD_D, d2 = M2_CLEAR_D, h = cone_h + 0.02);
    }
}

// ----------------------------------------------------------------------------
// PART 1: Straight Short Tanto Verification Blade (L_B = 174 mm, B_T = 5.0 mm)
//   - Printed flat on its +Z face (Z_local = +B_T/2 -> bed Z = 0) so the 0.80 mm
//     integral tang backing roof sits DIRECTLY ON THE BED (ZERO SUPPORTS!)
//   - 5-sided enclosed button pocket opens straight upward during printing!
// ----------------------------------------------------------------------------
module blade_2d_profile() {
    difference() {
        union() {
            // 1. Wide Symmetric Rear Tang (x in [0, 15.0], Y in [-10.7, +10.7])
            polygon([
                [0.0,         -TANG_W/2 + 0.7], [0.7,          -TANG_W/2],
                [TANG_L - 0.5,-TANG_W/2],       [TANG_L,       -TANG_W/2 + 0.5],
                [TANG_L,       TANG_W/2 - 0.5], [TANG_L - 0.5,  TANG_W/2],
                [0.7,          TANG_W/2],       [0.0,           TANG_W/2 - 0.7]
            ]);

            // 2. Full-Width Straight Japanese Short Tanto Blade (Y in [-7.5, +7.5], x in [12, 174])
            polygon([
                [12.0,  -B_W/2],
                [152.0, -B_W/2],
                [173.4,  4.4],
                [174.0,  5.9],
                [173.5,  6.9],
                [172.2,  B_W/2],
                [12.0,   B_W/2]
            ]);
        }

        // 3. +Y Spine Asymmetric Pull-Out Detent Notch at x_local = 158.0 (initial-version compliant beam!)
        d_n = DET_DEPTH;
        dx_tang = d_n / tan(30); // ~2.17 mm
        dx_tip  = d_n / tan(50); // ~1.05 mm
        fh = 0.65;
        polygon([
            [DET_BLADE_X - fh - dx_tang, B_W/2 + 0.5],
            [DET_BLADE_X - fh,           B_W/2 - d_n],
            [DET_BLADE_X + fh,           B_W/2 - d_n],
            [DET_BLADE_X + fh + dx_tip,  B_W/2 + 0.5]
        ]);
    }
}

module part_blade_trainer() {
    // Centered at Z = 0 (Z in [-2.50, +2.50] -> in Handle A sits at Z in [+0.20, +5.20]!)
    pock_l = BTN_LEN + 0.60; // 11.60 mm (0.30 mm/side slip fit)
    pock_w = BTN_W + 0.50;   // 18.80 mm (0.25 mm/side slip fit, leaves 1.30 mm solid outer tang cheeks!)
    difference() {
        translate([0, 0, -B_T/2])
            linear_extrude(height = B_T)
                blade_2d_profile();

        // 1. Enclosed 5-Sided Z-Direction Push-Button Pocket (opens toward -Z face!)
        //    Stops at Z = +B_T/2 - TANG_ROOF_T (+1.70 local -> +4.40 handle!), leaving 0.80 mm solid integral roof!
        translate([BTN_X_LOCAL - pock_l/2, -pock_w/2, -B_T/2 - 0.5])
            cube([pock_l, pock_w, (B_T - TANG_ROOF_T) + 0.5]);

        // 2. Crisp Safe Blunt Edge Chamfer on upward-facing -Z edge ONLY (Y < -6.2 -> 100% outside
        //    the Y in [-5.6, +5.6] button push-pad zone, while keeping +Z print-bed face 100% dead-flat!)
        translate([32.0, -B_W/2 - 0.5, -B_T/2 - 0.45])
            rotate([-45, 0, 0])
                cube([122.0, 2.0, 2.0]);
        translate([151.0, -B_W/2 - 0.4, -B_T/2 - 0.45])
            rotate([0, 0, 30])
                rotate([-45, 0, 0])
                    cube([28.0, 2.0, 2.0]);
    }
}

// ----------------------------------------------------------------------------
// PART 2: Video-2 Z-Direction Blade-Tang Push-Button (tang_button.stl)
//   - Printed upside-down on its flat +Z face (BTN_Z_TOP -> bed Z = 0):
//     100% ZERO OVERHANGS (28-deg ramps taper UPWARD into a self-supporting trapezoid!)
//   - Internal Ø4.65 mm blind pocket houses Ø4.0 x 7.0 mm ballpoint-pen coil spring!
// ----------------------------------------------------------------------------
module part_tang_button_local() {
    // Handle-relative coordinates centered at X = 0, Y = 0, LOCKED state (dz = 0)!
    // Z spans [BTN_Z_PAD (-2.40), BTN_Z_TOP (+1.70)] -> height = 4.10 mm!
    difference() {
        union() {
            // 1. Main Guided Body + Double Symmetric Side Lock Ears (Z in [-1.60, +1.70])
            //    X in [-5.5, +5.5], Y in [-9.15, +9.15] -> 1.30 mm wide ears on BOTH Y=±8.5!
            translate([-BTN_LEN/2, -BTN_W/2, BTN_Z_EAR])
                cube([BTN_LEN, BTN_W, BTN_Z_TOP - BTN_Z_EAR]);

            // 2. Center Push-Pad with Smooth 28° Self-Supporting Ramps (Z in [-2.40, -1.60])
            //    Y in [-5.60, +5.60] -> sits squarely over Blade B!
            //    Extruded along Y from X-Z trapezoid profile!
            translate([0, BTN_PAD_W/2, 0])
                rotate([90, 0, 0])
                    linear_extrude(height = BTN_PAD_W)
                        polygon([
                            [-BTN_LEN/2,     BTN_Z_EAR + 0.05],
                            [ BTN_LEN/2,     BTN_Z_EAR + 0.05],
                            [ BTN_PAD_FLAT/2, BTN_Z_PAD],
                            [-BTN_PAD_FLAT/2, BTN_Z_PAD]
                        ]);
        }

        // 3. Internal Ballpoint-Pen Coil-Spring Pocket (Ø4.65 mm from Z_TOP=+1.70 down to SPR_FLOOR_Z=-1.10!)
        //    Leaves 1.30 mm solid floor to -2.40 push-pad!
        translate([0, 0, SPR_FLOOR_Z])
            cylinder(d = SPR_BORE_D, h = (BTN_Z_TOP - SPR_FLOOR_Z) + 0.5);
    }
}

module part_tang_button_in_handle(ext = X_TRAVEL, dz = 0.0) {
    translate([X_REAR_CL + ext + BTN_X_LOCAL, 0, dz])
        part_tang_button_local();
}

// ----------------------------------------------------------------------------
// PART 3: Video-2 Open Perimeter Lock Frame (handle_mid_frame.stl, Z in [-2.60, 0.00])
//   - 100% flat 2.60 mm thick 0-support open O-frame!
//   - Center (Y in [-7.75, +7.75], X in [-94.0, +2.0]) is OPEN so Blade A & B face each other!
//   - Solid side rails (|Y| >= 7.75 mm) support Blade A's wide tang AND house BOTH square lock pockets!
//   - Houses all 8x 3-stage anti-clog M2x2x3 brass heat-set inserts!
// ----------------------------------------------------------------------------
module part_handle_mid_frame() {
    difference() {
        translate([0, 0, Z_FRAME_N])
            linear_extrude(height = T_FRAME)
                frame_outer_2d();

        // 1. Central Open Cutout (Y in [-7.75, +7.75], X in [-94.0, +2.0]) — Video 2 Open O-Frame!
        translate([-94.0, -(B_W/2 + TOL_SLIDE), Z_FRAME_N - 0.5])
            cube([96.0, B_W + 2*TOL_SLIDE, T_FRAME + 1.0]);

        // 2. Double Symmetric Square Side-Rail Lock Pockets (X in [-24.10, -12.40], |Y| in [7.70, 9.60])
        //    Through-cut across full 2.60 mm frame thickness -> ZERO overhangs, 1.00 mm bottom clearance!
        for (sy = [-1, 1]) {
            translate([POCK_X0, sy > 0 ? POCK_Y0 : -POCK_Y1, Z_FRAME_N - 0.5])
                cube([POCK_X1 - POCK_X0, POCK_Y1 - POCK_Y0, T_FRAME + 1.0]);
        }

        // 3. 8x 3-Stage Anti-Clog M2x2x3 Brass Heat-Set Insert Bores (4 from +Z Own, 4 from -Z Comp!)
        for (p = M2_OWN_POS) {
            translate([p[0], p[1], Z_FRAME_N - 0.5])
                cylinder(d = M2_INS_CHIM_D, h = T_FRAME + 1.0);
            translate([p[0], p[1], -2.10])
                cylinder(d1 = M2_INS_BOT_D, d2 = M2_INS_TOP_D, h = 1.67);
            translate([p[0], p[1], -0.45])
                cylinder(d = M2_INS_LEAD_D, h = 0.55);
        }
        for (p = M2_COMP_POS) {
            translate([p[0], p[1], Z_FRAME_N - 0.5])
                cylinder(d = M2_INS_CHIM_D, h = T_FRAME + 1.0);
            translate([p[0], p[1], Z_FRAME_N + 0.43])
                cylinder(d1 = M2_INS_TOP_D, d2 = M2_INS_BOT_D, h = 1.67);
            translate([p[0], p[1], Z_FRAME_N - 0.10])
                cylinder(d = M2_INS_LEAD_D, h = 0.55);
        }

        // 4. 4x Alignment Dowel Locator Bores (Ø3.45 mm through-holes)
        for (p = concat(DOWEL_OWN_POS, DOWEL_COMP_POS)) {
            translate([p[0], p[1], Z_FRAME_N - 0.5])
                cylinder(d = DOWEL_SOCK_D, h = T_FRAME + 1.0);
        }
    }
}

// ----------------------------------------------------------------------------
// PART 4: Own-Blade Handle Shell (+Z in [0.00, +7.20], printed flat on Z = +7.20)
// ----------------------------------------------------------------------------
module part_handle_shell_own() {
    difference() {
        union() {
            handle_slab_rect_rounded(Z_SPLIT, Z_OUTER_P, r_top = CORNER_R);
            box_tray_rim(Z_SPLIT, -1);

            // 2x Front Alignment Lugs (flat on bed at Z in [+5.4, +7.2])
            for (sy = [-1, 1]) {
                translate([0, sy * ALIGN_Y, Z_OUTER_P - 1.8])
                    linear_extrude(height = 1.8)
                        polygon([[-0.5, -1.5], [2.5, -1.0], [2.5, 1.0], [-0.5, 1.5]]);
            }

            // 2x Pre-Snap Alignment Dowels (pointing -Z into handle_mid_frame!)
            for (p = DOWEL_OWN_POS) {
                alignment_dowel(p, Z_SPLIT, -1);
            }
        }

        // 1. Blade A Straight Channel (Z in [0.00, +5.40])
        //    1a. Wide Rear Tang Track (X in [-95.0, -10.8], Y in [-10.95, +10.95])
        translate([X_OWN_REAR, -(TANG_W/2 + TOL_SLIDE), Z_SPLIT - 0.1])
            cube([X_STOP_FWD - X_OWN_REAR, TANG_W + 2*TOL_SLIDE, T_CHAN + 0.1]);
        //    1b. Front Blade Mouth Neck (X in [-12.0, +2.0], Y in [-7.80, +7.80] -> 0.30 mm/side zero-wobble!)
        translate([X_STOP_FWD - 1.2, -(B_W/2 + 0.30), Z_SPLIT - 0.1])
            cube([2.0 - (X_STOP_FWD - 1.2), B_W + 0.60, T_CHAN + 0.1]);

        // 2. 4x M2x5 Flat-Head Counterbores (entering from +Z outer +7.20!)
        for (p = M2_OWN_POS) {
            m2_screw_bore(p, Z_OUTER_P, Z_SPLIT, M2_CBORE_OWN, -1);
        }
    }
}

// ----------------------------------------------------------------------------
// PART 5: Companion-Sheath Handle Shell (-Z in [-7.20, -2.60], printed flat on Z = -7.20)
//   - Houses Blade B channel (Z in [-5.40, -2.60] here + [-2.60, 0.00] in mid-frame!)
//   - Features proven integral compliant pull-out detent beam at X = -64.0 (+Y spine, NO ball plunger!)
// ----------------------------------------------------------------------------
module part_handle_shell_comp() {
    beam_y0 = B_W/2 + 0.30; // +7.80 mm
    union() {
        difference() {
            union() {
                handle_slab_rect_rounded(Z_OUTER_N, Z_FRAME_N, r_bot = CORNER_R);
                box_tray_rim(Z_FRAME_N, +1);

                // 2x Pre-Snap Alignment Dowels (pointing +Z into handle_mid_frame!)
                for (p = DOWEL_COMP_POS) {
                    alignment_dowel(p, Z_FRAME_N, +1);
                }
            }

            // 1. Blade B Straight Companion Sheath Channel (X in [-80.5, +2.0], Y in [-7.80, +7.80], Z in [-5.40, -2.60])
            translate([X_COMP_END, -(B_W/2 + 0.30), Z_CHAN_N])
                cube([2.0 - X_COMP_END, B_W + 0.60, (Z_FRAME_N - Z_CHAN_N) + 0.2]);

            // 2. 3-Sided Relief Slit around Integral Pull-Out Compliant Detent Beam (X in [-82, -61], Y in [+7.80, +9.40])
            //    100% clear of all M2 screws (nearest +Y screw is at -34.0 and -91.5 -> huge margin!)
            translate([-82.0, beam_y0 + 1.60, Z_OUTER_N - 0.5])
                cube([22.5, 1.40, (Z_FRAME_N - Z_OUTER_N) + 1.0]);
            translate([-61.0, beam_y0 - 0.5, Z_OUTER_N - 0.5])
                cube([1.50, 3.50, (Z_FRAME_N - Z_OUTER_N) + 1.0]);

            // 3. 2x Front Alignment Sockets (receiving Knife B's front lugs!)
            for (sy = [-1, 1]) {
                translate([0, sy * ALIGN_Y, Z_OUTER_N - 0.1])
                    linear_extrude(height = 2.1)
                        polygon([[0.5, -1.85], [-2.9, -1.35], [-2.9, 1.35], [0.5, 1.85]]);
            }

            // 4. 4x M2x5 Flat-Head Counterbores (entering from -Z outer -7.20!)
            for (p = M2_COMP_POS) {
                m2_screw_bore(p, Z_OUTER_N, Z_FRAME_N, M2_CBORE_COMP, +1);
            }
        }

        // 5. Integral Pull-Out Detent Nub protruding into Blade B +Y Spine Notch at X = -64.0
        nub_d   = DET_DEPTH + 0.20;
        dx_deep = nub_d / tan(50);
        dx_out  = nub_d / tan(30);
        translate([X_DET_COMP, beam_y0, Z_CHAN_N + 0.30])
            linear_extrude(height = (Z_FRAME_N - Z_CHAN_N) - 0.60)
                polygon([
                    [-0.55 - dx_deep,  0.4],
                    [-0.55,           -nub_d],
                    [ 0.55,           -nub_d],
                    [ 0.55 + dx_out,   0.4]
                ]);
    }
}

// ----------------------------------------------------------------------------
// Print-Bed Oriented Single Parts (Z >= 0, 100% Flat, ZERO Supports!)
// ----------------------------------------------------------------------------
module print_blade_trainer() {
    // Flipped so +Z integral tang backing roof lies 100% FLAT on the print bed (ZERO supports!)
    translate([0, 0, B_T/2])
        rotate([180, 0, 0])
            part_blade_trainer();
}

module print_tang_button() {
    // Flipped so +Z flat top lies on print bed -> 28-deg ramps taper UPWARD (ZERO overhangs!)
    translate([8, 12, BTN_Z_TOP])
        rotate([180, 0, 0])
            part_tang_button_local();
}

module print_handle_mid_frame() {
    translate([L_H + 1.0, 0, -Z_FRAME_N])
        part_handle_mid_frame();
}

module print_handle_shell_own() {
    translate([L_H + 1.0, 0, Z_OUTER_P])
        rotate([180, 0, 0])
            part_handle_shell_own();
}

module print_handle_shell_comp() {
    translate([L_H + 1.0, 0, -Z_OUTER_N])
        part_handle_shell_comp();
}

// Complete single-knife print plate (ONLY 5 parts! Fits 180x180 mini bed! Print 2 plates!)
module print_plate_1x() {
    translate([1,   12, 0]) print_blade_trainer();
    translate([1,   54, 0]) print_handle_shell_own();
    translate([1,   98, 0]) print_handle_mid_frame();
    translate([1,  142, 0]) print_handle_shell_comp();
    translate([120, 60, 0]) print_tang_button();
}

// ----------------------------------------------------------------------------
// Straight Kinematic Assembly Preview
// ----------------------------------------------------------------------------
module knife_unit(ext = X_TRAVEL, btn_dz = 0.0) {
    color("#334155") part_handle_shell_own();
    color("#94a3b8") part_handle_mid_frame();
    color("#1e293b") part_handle_shell_comp();
    color("#f97316") part_tang_button_in_handle(ext = ext, dz = btn_dz);
    color("#cbd5e1") translate([X_REAR_CL + ext, 0, Z_BLADE_A]) part_blade_trainer();
}

module assembly_pair(pull_x = 0) {
    ext = min(pull_x, X_TRAVEL);
    dz  = (pull_x > 130.0) ? 0.0 : 2.20;
    knife_unit(ext = ext, btn_dz = dz);
    translate([pull_x, 0, 0])
        rotate([0, 180, 0])
            knife_unit(ext = ext, btn_dz = dz);
}

if      (PART == "blade_trainer")     print_blade_trainer();
else if (PART == "tang_button")       print_tang_button();
else if (PART == "handle_mid_frame")  print_handle_mid_frame();
else if (PART == "handle_shell_own")  print_handle_shell_own();
else if (PART == "handle_shell_comp") print_handle_shell_comp();
else if (PART == "print_plate_1x")    print_plate_1x();
else if (PART == "assembly_closed")   assembly_pair(0);
else if (PART == "assembly_open")     assembly_pair(150);
