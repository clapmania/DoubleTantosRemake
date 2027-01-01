// ============================================================================
// Instant Double Tanto v7.0 — 100% Faithful Video-2 (GLPTGsuwjsw) Replication
// Straight Verification Edition:
//   - Plate #1: handle_keyhole_plate.stl (racetrack keyhole lock plate seated in Own Shell)
//   - Plate #2: handle_center_spacer.stl (slotted center separator between blades)
//   - Dumbbell Lock Core: unlock_ramp.stl + lock_cap.stl + M2x5 + M2x2x3 + Ø4.0x7mm pen spring
//   - Pull-Out Coupler: integral compliant detent beam in handle_shell_comp.stl
// ============================================================================

include <params_v7.scad>;

PART = "assembly_open"; // blade_trainer | handle_keyhole_plate | handle_center_spacer | unlock_ramp | lock_cap | handle_shell_own | handle_shell_comp | print_plate_1x | assembly_closed | assembly_open

// ----------------------------------------------------------------------------
// 2D Helper Profiles
// ----------------------------------------------------------------------------
module stadium_2d(x0, x1, w) {
    r = w / 2;
    hull() {
        translate([x0 + r, 0]) circle(r = r);
        translate([x1 - r, 0]) circle(r = r);
    }
}

module handle_2d_base() {
    union() {
        // Main straight rectangular Tsuka grip (X in [-98, 0], Y in [-15.8, +15.8])
        polygon([
            [  0.0, -15.8], [  0.0,  15.8],
            [-93.5,  15.8], [-96.2,  14.4], [-97.6,  11.8], [-98.0,  8.5],
            [-98.0,  -8.5], [-97.6, -11.8], [-96.2, -14.4], [-93.5, -15.8]
        ]);
        // Twin compact front guard ears (Video-2 silhouette)
        for (sy = [-1, 1]) {
            hull() {
                translate([ -4.6, sy * 13.8]) circle(r = 4.6);
                translate([ -1.8, sy * 15.2]) circle(r = 1.8);
                translate([ -1.5, sy * 10.5]) circle(r = 1.5);
                translate([-11.8, sy * 12.4]) circle(r = 4.4);
            }
        }
    }
}

module handle_2d_ext_front() {
    union() {
        handle_2d_base();
        translate([0, -15.8]) square([4.5, 31.6]);
    }
}

module spacer_outer_2d() {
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

module box_tray_rim(z_base, dir_z) {
    n_s = 2;
    for (i = [0 : n_s - 1]) {
        h_seg = RIM_H / n_s;
        z_seg = dir_z > 0 ? (z_base - 0.04 + i * h_seg) : (z_base + 0.04 - (i + 1) * h_seg);
        taper = (i == 0) ? 0.0 : 0.40;
        translate([0, 0, z_seg])
            linear_extrude(height = h_seg + 0.04)
                difference() {
                    handle_2d_base();
                    offset(delta = -(RIM_WALL - taper)) handle_2d_ext_front();
                }
    }
}

module alignment_dowel(xy, z_base, dir_z) {
    h_cyl = DOWEL_H - 0.40;
    if (dir_z < 0) {
        translate([xy[0], xy[1], z_base - h_cyl])
            cylinder(d = DOWEL_DIA, h = h_cyl + 0.25);
        translate([xy[0], xy[1], z_base - DOWEL_H])
            cylinder(d1 = DOWEL_DIA - 0.65, d2 = DOWEL_DIA, h = 0.43);
    } else {
        translate([xy[0], xy[1], z_base - 0.25])
            cylinder(d = DOWEL_DIA, h = h_cyl + 0.25);
        translate([xy[0], xy[1], z_base + h_cyl - 0.03])
            cylinder(d1 = DOWEL_DIA, d2 = DOWEL_DIA - 0.65, h = 0.43);
    }
}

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
// PART 1: Straight Parallel Short Tanto Blade (L_B = 174 mm, B_W = 15.0, B_T = 3.6)
//   - Constant 15.0 mm width all the way to rear tail (Video-2 style, NO T-lug!)
//   - Rear U-notch (x in [0, 4.5], Y in [-3.8, +3.8]) hugs rear M2 post (Video-2 09:51!)
//   - Tang lock chamber (x in [6.2, 20.6], Y in [-4.05, +4.05]) opens to -Z, with
//     0.80 mm solid integral +Z floor (printed flat on bed -> ZERO supports!)
//   - Rear Ø3.85 mm bore for Ø3.40 Lock Cap neck; front solid floor for Ø4.0 pen spring!
// ----------------------------------------------------------------------------
module blade_2d_profile() {
    difference() {
        // Straight full-width Japanese Short Tanto (x in [0, 174], Y in [-7.5, +7.5])
        polygon([
            [  0.0, -B_W/2],
            [152.0, -B_W/2],
            [173.4,  4.4],
            [174.0,  5.9],
            [173.5,  6.9],
            [172.2,  B_W/2],
            [  0.0,  B_W/2]
        ]);

        // 1. Video-2 Rear Center U-Notch clearing rear M2 post (-93.5, 0) for maximum tang overlap!
        hull() {
            translate([-1.0, 0]) circle(r = 3.85);
            translate([ 0.8, 0]) circle(r = 3.85);
        }

        // 2. +Y Spine Asymmetric Pull-Out Detent Notch at x_local = 158.0 (compliant beam coupler!)
        d_n = DET_DEPTH;
        dx_tang = d_n / tan(30);
        dx_tip  = d_n / tan(50);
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
    // Centered at Z = 0 (Z in [-1.80, +1.80] -> in Handle A sits at Z in [+1.30, +4.90]!)
    difference() {
        translate([0, 0, -B_T/2])
            linear_extrude(height = B_T)
                blade_2d_profile();

        // 1. Tang Rectangular Anti-Rotation Lock Chamber (opens toward -Z; +Z floor = 0.80 mm solid!)
        translate([CHAMB_X0, -CHAMB_W/2, -B_T/2 - 0.5])
            cube([CHAMB_X1 - CHAMB_X0, CHAMB_W, (B_T - FLOOR_T) + 0.5]);

        // 2. Rear Lock-Neck Circular Through-Bore at x_local = LOCK_X_LOC (9.5)
        //    Ø3.85 mm clears Ø3.40 Lock Cap neck cleanly; front spring zone (x=16.5) stays 100% SOLID!
        translate([LOCK_X_LOC, 0, -B_T/2 - 0.5])
            cylinder(d = CAP_NECK_D + 0.45, h = B_T + 1.0);

        // 3. Safe Blunt Edge Chamfer on upward-facing -Z edge ONLY (Y < -6.0 -> outside Y in [-4.05, +4.05] ramp!)
        translate([32.0, -B_W/2 - 0.5, -B_T/2 - 0.55])
            rotate([-45, 0, 0])
                cube([122.0, 1.8, 1.8]);
        translate([151.0, -B_W/2 - 0.4, -B_T/2 - 0.55])
            rotate([0, 0, 30])
                rotate([-45, 0, 0])
                    cube([28.0, 1.8, 1.8]);
    }
}

// ----------------------------------------------------------------------------
// PART 2: Plate #1 — Racetrack Keyhole Lock Plate (handle_keyhole_plate.stl)
//   - Video-2 03:40: sits directly against Own Shell at Z in [+5.10, +6.30] (1.20 mm thick)
//   - Front Ø8.90 mm lock circle (at X_KEY_OPEN = -16.5) + rear 3.90 mm narrow slide slot!
// ----------------------------------------------------------------------------
module part_handle_keyhole_plate() {
    translate([0, 0, Z_CHAN_P])
        linear_extrude(height = T_KEYHOLE)
            difference() {
                stadium_2d(KEY_PLT_X0, KEY_PLT_X1, KEY_PLT_W);
                // Front large circular lock hole (Ø8.90 mm)
                translate([X_KEY_OPEN, 0])
                    circle(d = KEY_CIRC_D);
                // Rear narrow slide slot (width 3.90 mm from X_KEY_CL = -84.5 to X_KEY_OPEN = -16.5)
                hull() {
                    translate([X_KEY_CL,   0]) circle(d = KEY_SLOT_W);
                    translate([X_KEY_OPEN, 0]) circle(d = KEY_SLOT_W);
                }
            }
}

// ----------------------------------------------------------------------------
// PART 3: Plate #2 — Slotted Center Separator Plate (handle_center_spacer.stl)
//   - Video-2 04:30: clamped between Blade A & Blade B at Z in [-1.10, +1.10] (2.20 mm thick)
//   - Center rectangular guide slot (8.10 mm wide) guides unlock_ramp.stl
//   - Houses all 8x 3-stage anti-clog M2x2x3 brass heat-set inserts + 4 dowel locator holes!
// ----------------------------------------------------------------------------
module part_handle_center_spacer() {
    difference() {
        translate([0, 0, Z_CTR_N])
            linear_extrude(height = T_CENTER)
                spacer_outer_2d();

        // 1. Center Rectangular Guide Slot for Unlocking Ramp (X in [-88.2, -5.2], Y in [-4.05, +4.05])
        translate([CTR_SLOT_X0, -CTR_SLOT_W/2, Z_CTR_N - 0.5])
            cube([CTR_SLOT_X1 - CTR_SLOT_X0, CTR_SLOT_W, T_CENTER + 1.0]);

        // 2. 8x 3-Stage Anti-Clog M2x2x3 Brass Heat-Set Insert Bores (4 from +Z Own, 4 from -Z Comp!)
        for (p = M2_OWN_POS) {
            translate([p[0], p[1], Z_CTR_N - 0.5])
                cylinder(d = M2_INS_CHIM_D, h = T_CENTER + 1.0);
            translate([p[0], p[1], Z_CTR_P - 2.05])
                cylinder(d1 = M2_INS_BOT_D, d2 = M2_INS_TOP_D, h = 1.62);
            translate([p[0], p[1], Z_CTR_P - 0.45])
                cylinder(d = M2_INS_LEAD_D, h = 0.55);
        }
        for (p = M2_COMP_POS_4) {
            translate([p[0], p[1], Z_CTR_N - 0.5])
                cylinder(d = M2_INS_CHIM_D, h = T_CENTER + 1.0);
            translate([p[0], p[1], Z_CTR_N + 0.43])
                cylinder(d1 = M2_INS_TOP_D, d2 = M2_INS_BOT_D, h = 1.62);
            translate([p[0], p[1], Z_CTR_N - 0.10])
                cylinder(d = M2_INS_LEAD_D, h = 0.55);
        }

        // 3. 4x Alignment Dowel Locator Holes
        for (p = concat(DOWEL_OWN_POS, DOWEL_COMP_POS)) {
            translate([p[0], p[1], Z_CTR_N - 0.5])
                cylinder(d = DOWEL_SOCK_D, h = T_CENTER + 1.0);
        }
    }
}

// ----------------------------------------------------------------------------
// PART 4: Square Unlocking Ramp Block (unlock_ramp.stl) — "前簧后钉" Isolated Core!
//   - Printed flat on its +Z top face (RAMP_TOP_Z0 -> bed Z = 0):
//     Forward-facing 26-deg ramp tapers UPWARD -> 100% ZERO OVERHANGS!
//   - Rear (x_local = 9.5): 3-stage anti-clog M2x2x3 brass heat-set insert bore!
//   - Front (x_local = 16.5): isolated Ø4.70 mm blind pocket for Ø4.0 x 7 mm pen spring!
// ----------------------------------------------------------------------------
module part_unlock_ramp_local() {
    // Blade-local X (RAMP_X0..RAMP_X1), handle Z in LOCKED state (dz = 0)!
    difference() {
        // Trapezoid profile extruded in Y (width RAMP_W = 7.60 mm)
        // Rear face vertical at RAMP_X0 (6.6); peak flat at x in [8.0, 15.2], Z = -2.85;
        // Front smooth ~26° ramp rises from (15.2, -2.85) to (20.2, -0.40)!
        translate([0, RAMP_W/2, 0])
            rotate([90, 0, 0])
                linear_extrude(height = RAMP_W)
                    polygon([
                        [RAMP_X0,        RAMP_TOP_Z0],
                        [RAMP_X1,        RAMP_TOP_Z0],
                        [RAMP_X1,       -0.45],
                        [RAMP_X1 - 5.0,  RAMP_TIP_Z0],
                        [RAMP_X0 + 1.4,  RAMP_TIP_Z0],
                        [RAMP_X0,       -1.60]
                    ]);

        // 1. Front Isolated Ballpoint-Pen Coil Spring Pocket (x_local = 16.5, Ø4.70, floor Z = -1.10!)
        //    100% separated from rear M2 screw by 3.0 mm solid plastic wall!
        translate([SPR_X_LOC, 0, SPR_FLR_Z0])
            cylinder(d = SPR_POCK_D, h = (RAMP_TOP_Z0 - SPR_FLR_Z0) + 0.5);

        // 2. Rear 3-Stage Anti-Clog M2x2x3 Brass Heat-Set Insert Bore (x_local = 9.5, entering from +Z!)
        //    Top at RAMP_TOP_Z0 (+2.35), insert sits in [+0.30, +2.35], blind escape pocket down to -0.80
        //    (leaves 2.05 mm solid plastic to -2.85 ramp tip!)
        translate([LOCK_X_LOC, 0, -0.80])
            cylinder(d = M2_INS_CHIM_D, h = (RAMP_TOP_Z0 - (-0.80)) + 0.5);
        translate([LOCK_X_LOC, 0, RAMP_TOP_Z0 - 2.05])
            cylinder(d1 = M2_INS_BOT_D, d2 = M2_INS_TOP_D, h = 1.62);
        translate([LOCK_X_LOC, 0, RAMP_TOP_Z0 - 0.45])
            cylinder(d = M2_INS_LEAD_D, h = 0.55);
    }
}

// ----------------------------------------------------------------------------
// PART 5: Cylindrical Keyhole Lock Cap (lock_cap.stl)
//   - Ø8.40 x 1.10 mm flat-bottomed 90° cylinder locks cleanly in Ø8.90 keyhole!
//   - Ø3.40 mm rigid spacer neck butts solidly against unlock_ramp top (+2.35) so
//     tightening M2x5 NEVER binds Blade A's floating 0.80 mm floor!
//   - Accepts BOTH wafer/pan and 90° countersunk M2x5 flat-head screws (Ø5.0 mm)!
//   - Printed flat on its +Z top face (CAP_TOP_Z0 -> bed Z = 0): 100% ZERO OVERHANGS!
// ----------------------------------------------------------------------------
module part_lock_cap_local() {
    // Centered at (0, 0), handle Z in LOCKED state (dz = 0)!
    difference() {
        union() {
            // 1. Flat-bottomed Ø8.40 mm vertical lock cylinder (Z in [+5.15, +6.25])
            translate([0, 0, CAP_BOT_Z0])
                cylinder(d = CAP_OD, h = CAP_TOP_Z0 - CAP_BOT_Z0);
            // 2. Precision rigid Ø3.40 mm spacer neck down to unlock_ramp top (+2.35)
            translate([0, 0, RAMP_TOP_Z0])
                cylinder(d = CAP_NECK_D, h = (CAP_BOT_Z0 - RAMP_TOP_Z0) + 0.05);
        }
        // 3. M2 Free-Clearance Shaft Bore (Ø2.25 mm)
        translate([0, 0, RAMP_TOP_Z0 - 0.5])
            cylinder(d = 2.25, h = (CAP_TOP_Z0 - RAMP_TOP_Z0) + 1.0);
        // 4. Recessed Ø5.40 mm Counterbore + Smooth 45° Cone Seat for M2x5 Flat Head
        //    Recessed 0.40 mm -> M2x5 tip reaches +0.85 (+1.50 mm = ~4 full brass threads inside ramp!)
        translate([0, 0, CAP_TOP_Z0 - 0.55])
            cylinder(d = 5.40, h = 0.70);
        translate([0, 0, CAP_TOP_Z0 - 1.55])
            cylinder(d1 = 2.25, d2 = 4.25, h = 1.02);
    }
}

// ----------------------------------------------------------------------------
// PART 6: Own-Blade Handle Shell (+Z in [+1.10, +9.80], printed flat on Z = +9.80)
//   - Houses Blade A channel + recessed stadium seat for Plate #1 (Keyhole Plate)
//     + recessed wide 8.90 mm racetrack sub-channel for unlocked Ø8.40 Lock Cap!
//   - Rear center M2 boss at (-93.5, 0) hugged by Blade A's rear U-notch!
// ----------------------------------------------------------------------------
module part_handle_shell_own() {
    difference() {
        union() {
            handle_slab_rect_rounded(Z_CTR_P, Z_OUTER_P, r_top = CORNER_R);
            box_tray_rim(Z_CTR_P, -1);

            // 2x Front Alignment Lugs (flat on bed at Z in [+8.0, +9.8])
            for (sy = [-1, 1]) {
                translate([0, sy * ALIGN_Y, Z_OUTER_P - 1.8])
                    linear_extrude(height = 1.8)
                        polygon([[-0.5, -1.5], [2.5, -1.0], [2.5, 1.0], [-0.5, 1.5]]);
            }

            // 2x Pre-Snap Alignment Dowels (pointing -Z into Center Spacer!)
            for (p = DOWEL_OWN_POS) {
                alignment_dowel(p, Z_CTR_P, -1);
            }
        }

        // 1. Blade A Straight Channel (Z in [+1.10, +5.10], X in [-95.5, +2.0], Y in [-7.80, +7.80])
        //    Minus the Video-2 rear center M2 boss cylinder at (-93.5, 0, Ø7.0 mm)!
        difference() {
            translate([X_OWN_REAR, -(B_W/2 + 0.30), Z_CTR_P - 0.1])
                cube([2.0 - X_OWN_REAR, B_W + 0.60, T_CHAN + 0.1]);
            translate([-93.5, 0, Z_CTR_P - 0.2])
                cylinder(d = 7.0, h = T_CHAN + 0.4);
        }

        // 2. Recessed Racetrack Seat for Plate #1 (handle_keyhole_plate.stl, Z in [+5.10, +6.35])
        //    +0.20 mm/side easy drop-in fit!
        translate([0, 0, Z_CHAN_P - 0.1])
            linear_extrude(height = T_KEYHOLE + 0.15)
                stadium_2d(KEY_PLT_X0 - 0.20, KEY_PLT_X1 + 0.20, KEY_PLT_W + 0.40);

        // 3. Recessed Wide Racetrack Sub-Channel (Z in [+6.30, +8.15], width 8.90 mm!)
        //    Captures the unlocked Ø8.40 Lock Cap as it slides backward from -16.5 to -84.5!
        translate([0, 0, Z_KEY_TOP - 0.1])
            linear_extrude(height = T_SUB + 0.1)
                hull() {
                    translate([X_KEY_CL,   0]) circle(d = SUB_W);
                    translate([X_KEY_OPEN, 0]) circle(d = SUB_W);
                }

        // 4. 4x M2x5 Flat-Head Counterbores (entering from +Z outer +9.80!)
        for (p = M2_OWN_POS) {
            m2_screw_bore(p, Z_OUTER_P, Z_CTR_P, M2_CBORE_Z, -1);
        }
    }
}

// ----------------------------------------------------------------------------
// PART 7: Companion-Sheath Handle Shell (-Z in [-9.80, -1.10], printed flat on Z = -9.80)
//   - Houses Blade B straight sheath channel
//   - Replaces Video-2's ball plunger with proven integral compliant pull-out detent beam!
// ----------------------------------------------------------------------------
module part_handle_shell_comp() {
    beam_y0 = B_W/2 + 0.30; // +7.80 mm
    union() {
        difference() {
            union() {
                handle_slab_rect_rounded(Z_OUTER_N, Z_CTR_N, r_bot = CORNER_R);
                box_tray_rim(Z_CTR_N, +1);

                // 2x Pre-Snap Alignment Dowels (pointing +Z into Center Spacer!)
                for (p = DOWEL_COMP_POS) {
                    alignment_dowel(p, Z_CTR_N, +1);
                }
            }

            // 1. Blade B Straight Sheath Channel (X in [-80.5, +2.0], Y in [-7.80, +7.80], Z in [-5.10, -1.10])
            translate([X_COMP_END, -(B_W/2 + 0.30), Z_CHAN_N])
                cube([2.0 - X_COMP_END, B_W + 0.60, T_CHAN + 0.2]);

            // 2. 3-Sided Relief Slit around Integral Pull-Out Compliant Detent Beam (X in [-82, -61], Y in [+7.80, +9.40])
            //    Replaces Video-2 ball plunger; completely clear of all M2 screws & dowels!
            translate([-82.0, beam_y0 + 1.60, Z_OUTER_N - 0.5])
                cube([22.5, 1.40, (Z_CTR_N - Z_OUTER_N) + 1.0]);
            translate([-61.0, beam_y0 - 0.5, Z_OUTER_N - 0.5])
                cube([1.50, 3.50, (Z_CTR_N - Z_OUTER_N) + 1.0]);

            // 3. 2x Front Alignment Sockets (receiving Knife B's front lugs!)
            for (sy = [-1, 1]) {
                translate([0, sy * ALIGN_Y, Z_OUTER_N - 0.1])
                    linear_extrude(height = 2.1)
                        polygon([[0.5, -1.85], [-2.9, -1.35], [-2.9, 1.35], [0.5, 1.85]]);
            }

            // 4. 4x M2x5 Flat-Head Counterbores (entering from -Z outer -9.80!)
            for (p = M2_COMP_POS_4) {
                m2_screw_bore(p, Z_OUTER_N, Z_CTR_N, -M2_CBORE_Z, +1);
            }
        }

        // 5. Integral Pull-Out Detent Nub protruding into Blade B +Y Spine Notch at X = -64.0
        nub_d   = DET_DEPTH + 0.20;
        dx_deep = nub_d / tan(50);
        dx_out  = nub_d / tan(30);
        translate([X_DET_COMP, beam_y0, Z_CHAN_N + 0.30])
            linear_extrude(height = T_CHAN - 0.60)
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
    // Flipped so +Z 0.80 mm solid tang floor sits 100% FLAT on the print bed (ZERO supports!)
    translate([0, 0, B_T/2])
        rotate([180, 0, 0])
            part_blade_trainer();
}

module print_handle_keyhole_plate() {
    translate([L_H + 1.0, 0, -Z_CHAN_P])
        part_handle_keyhole_plate();
}

module print_handle_center_spacer() {
    translate([L_H + 1.0, 0, -Z_CTR_N])
        part_handle_center_spacer();
}

module print_unlock_ramp() {
    // Flipped so +Z flat top (RAMP_TOP_Z0) sits on print bed -> 26° ramp tapers UPWARD (ZERO overhangs!)
    translate([0, 6, RAMP_TOP_Z0])
        rotate([180, 0, 0])
            translate([-RAMP_X0, 0, 0])
                part_unlock_ramp_local();
}

module print_lock_cap() {
    // Flipped so +Z flat top (CAP_TOP_Z0) sits on print bed -> Ø3.40 neck grows UPWARD (ZERO overhangs!)
    translate([6, 6, CAP_TOP_Z0])
        rotate([180, 0, 0])
            part_lock_cap_local();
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

// Complete single-knife print plate (All 7 parts! Fits 180x180 mini bed! Print 2 plates!)
module print_plate_1x() {
    translate([1,   10, 0]) print_blade_trainer();
    translate([1,   42, 0]) print_handle_shell_own();
    translate([1,   82, 0]) print_handle_center_spacer();
    translate([1,  122, 0]) print_handle_shell_comp();
    translate([1,  156, 0]) print_handle_keyhole_plate();
    translate([120, 50, 0]) print_unlock_ramp();
    translate([120, 74, 0]) print_lock_cap();
}

// ----------------------------------------------------------------------------
// Straight Kinematic Assembly Preview
// ----------------------------------------------------------------------------
module knife_unit(ext = X_TRAVEL, dz = 0.0) {
    color("#334155") part_handle_shell_own();
    color("#e2e8f0") part_handle_keyhole_plate();
    color("#64748b") part_handle_center_spacer();
    color("#1e293b") part_handle_shell_comp();
    color("#cbd5e1") translate([X_REAR_CL + ext, 0, Z_BLADE_A]) part_blade_trainer();
    color("#f97316") translate([X_REAR_CL + ext, 0, dz]) part_unlock_ramp_local();
    color("#facc15") translate([X_REAR_CL + ext + LOCK_X_LOC, 0, dz]) part_lock_cap_local();
}

module assembly_pair(pull_x = 0) {
    ext = min(pull_x, X_TRAVEL);
    dz  = (pull_x > 134.0) ? 0.0 : 1.55;
    knife_unit(ext = ext, dz = dz);
    translate([pull_x, 0, 0])
        rotate([0, 180, 0])
            knife_unit(ext = ext, dz = dz);
}

if      (PART == "blade_trainer")        print_blade_trainer();
else if (PART == "handle_keyhole_plate") print_handle_keyhole_plate();
else if (PART == "handle_center_spacer") print_handle_center_spacer();
else if (PART == "unlock_ramp")          print_unlock_ramp();
else if (PART == "lock_cap")             print_lock_cap();
else if (PART == "handle_shell_own")     print_handle_shell_own();
else if (PART == "handle_shell_comp")    print_handle_shell_comp();
else if (PART == "print_plate_1x")       print_plate_1x();
else if (PART == "assembly_closed")      assembly_pair(0);
else if (PART == "assembly_open")        assembly_pair(150);
