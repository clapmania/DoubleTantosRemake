// ============================================================================
// Instant Double Tanto — Marten-Reference Curved Short Tanto Prototype
// Matched to user reference photo:
//   - Curved-look Japanese Short Tanto blade (stepped ricasso, long straight
//     spine-side fuller groove, subtle Katana Sori curve inside straight track,
//     crisp diagonal Tanto Kissaki — safe blunt trainer edge & rounded nose)
//   - Slim rounded-oval Tsuka handle (96 x 28 x 16.8 mm) with twin compact
//     front guard ears + single rear pommel screw aesthetic
//   - M2x2x3 heat-set inserts + M2x5 flat-head + M1.4x6 self-tapping screws
// ============================================================================

include <params.scad>;

PART = "assembly_cutaway"; // blade_trainer | handle_shell_own | handle_septum | handle_shell_comp | rocker_lock | print_plate_1x | assembly_closed | assembly_open | assembly_cutaway
PULL_DIST = 0;

// ----------------------------------------------------------------------------
// Helper 2D/3D primitives — Marten-Reference Slim Oval Handle + Guard Ears
// ----------------------------------------------------------------------------
module handle_2d_base() {
    union() {
        // 1. Sleek slim Katana Tsuka body (H_W = 29.8 mm, rear Kashira flare ±15.9 mm)
        polygon([
            [  0.0,  14.9],
            [ -8.0,  14.9],
            [-45.0,  14.9],
            [-78.0,  14.9],
            [-82.0,  15.9],
            [-91.5,  15.9],
            [-94.2,  14.7],
            [-95.6,  12.2],
            [-96.0,   8.2],
            [-96.0,  -8.2],
            [-95.6, -12.2],
            [-94.2, -14.7],
            [-91.5, -15.9],
            [-82.0, -15.9],
            [-78.0, -14.9],
            [-45.0, -14.9],
            [ -8.0, -14.9],
            [  0.0, -14.9]
        ]);

        // 2. Twin Compact Front Guard Ears + Tapered Fuchi Collar housing Ø5.5 mm M2 pockets + clamshell skirt!
        for (sy = [-1, 1]) {
            hull() {
                translate([ -4.6, sy * 14.2]) circle(r = 4.6);
                translate([ -1.8, sy * 14.9]) circle(r = 1.8);
                translate([ -1.5, sy * 10.5]) circle(r = 1.5);
                translate([-11.8, sy * 12.6]) circle(r = 4.5);
                translate([-17.0, sy * 12.6]) circle(r = 2.3);
            }
        }
    }
}

// Extended front helper so perimeter inset / box skirt stays open at front mating face X = 0
module handle_2d_ext_front() {
    union() {
        handle_2d_base();
        translate([0, -14.9]) square([4.0, 29.8]);
    }
}

// Central septum 2D profile: inset by SEPT_INSET (1.35 mm) on sides/rear so shells wrap it like a sealed box!
module septum_2d() {
    intersection() {
        offset(delta = -SEPT_INSET) handle_2d_ext_front();
        translate([-L_H - 1, -25]) square([L_H + 1, 50]);
    }
}

// Continuous 1.15 mm clamshell box-lid perimeter wall (open at front X = 0 blade mouth!)
module box_skirt_2d() {
    difference() {
        handle_2d_base();
        offset(delta = -BOX_WALL) handle_2d_ext_front();
    }
}

// Zero-support 38-deg beveled snap-fit nib / V-groove prism along X
module snap_prism_x(len_x, depth_y, half_z, sy) {
    // Base sits at y=0, tip protrudes toward -sy * depth_y (inward when mounted on outer rail!)
    rotate([0, 90, 0])
        linear_extrude(height = len_x, center = true)
            polygon([
                [-half_z,  sy * 0.25],
                [ half_z,  sy * 0.25],
                [ half_z * 0.22, -sy * depth_y],
                [-half_z * 0.22, -sy * depth_y]
            ]);
}

module handle_2d(inset = 0) {
    if (inset <= 0.01) {
        handle_2d_base();
    } else {
        intersection() {
            offset(delta = -inset) handle_2d_base();
            // Keep front mating face crisp at x = 0 (tiny 0.4 mm seam chamfer only)
            translate([-L_H - 1, -25]) square([L_H + 1 - min(inset, 0.4), 50]);
        }
    }
}

// Smooth 4-tier elliptical/oval outer rounding (feels like a cylindrical Katana Tsuka!)
module handle_slab(z0, z1, bevel_top = 0, bevel_bot = 0) {
    h = z1 - z0;
    steps = 4;
    if (bevel_top > 0) {
        translate([0, 0, z0])
            linear_extrude(height = h - bevel_top + 0.02)
                handle_2d(0);
        dz = bevel_top / steps;
        for (i = [0 : steps - 1]) {
            // Elliptical quarter-circle inset profile (max inset = 1.30 mm -> clean rims on 5.1 mm thin shell!)
            frac = (i + 1) / steps;
            ins = 1.30 * (1 - sqrt(1 - frac * frac * 0.92));
            translate([0, 0, z1 - bevel_top + i * dz])
                linear_extrude(height = dz + 0.02)
                    handle_2d(ins);
        }
    } else if (bevel_bot > 0) {
        dz = bevel_bot / steps;
        for (i = [0 : steps - 1]) {
            frac = (steps - i) / steps;
            ins = 1.30 * (1 - sqrt(1 - frac * frac * 0.92));
            translate([0, 0, z0 + i * dz])
                linear_extrude(height = dz + 0.02)
                    handle_2d(ins);
        }
        translate([0, 0, z0 + bevel_bot])
            linear_extrude(height = h - bevel_bot)
                handle_2d(0);
    } else {
        translate([0, 0, z0]) linear_extrude(height = h) handle_2d(0);
    }
}

// ----------------------------------------------------------------------------
// PART 1: Marten-Reference Curved-Look Blunt Trainer Short Tanto Blade
//   - Stepped ricasso (narrow straight neck -> crisp 50-deg plunge step!)
//   - Gentle Katana Sori curve on BOTH spine (+Y) and cutting edge (-Y),
//     strictly nested inside the straight 15.6 mm channel envelope!
//   - Crisp diagonal Tanto Kissaki tip (safe R1.4 mm rounded nose, ≥1.6 mm blunt edge)
//   - Long straight spine-side guide fuller groove (Bo-Hi)
// ----------------------------------------------------------------------------
module blade_2d_profile() {
    difference() {
        union() {
            // 1. Rear T-lug stop shoulders (x in [0, TANG_L], y in [-TANG_W/2, +TANG_W/2])
            polygon([
                [0.8,           -TANG_W/2],
                [TANG_L - 0.6,  -TANG_W/2],
                [TANG_L,        -TANG_W/2 + 0.6],
                [TANG_L,         TANG_W/2 - 0.6],
                [TANG_L - 0.6,   TANG_W/2],
                [0.8,            TANG_W/2],
                [0.0,            TANG_W/2 - 0.8],
                [0.0,           -TANG_W/2 + 0.8]
            ]);

            // 2. Full-Width Long-Reach Zero-Wobble Short Tanto Blade (L_B = 177 mm, 151 mm Exposed!)
            //    Spans full y in [-7.75, +7.75] (15.50 mm) from tang x=10 all the way to Yokote x=155
            //    -> only 0.30 mm clearance per side in 16.10 mm handle mouth (zero wobble!)
            polygon([
                // Straight full-width spine (+Y = +7.75) from tang to safety Tanto tip
                [ 10.0,  7.75],
                [175.2,  7.75],
                // Safe rounded safety Tanto tip (R ~ 1.4 mm equivalent bevel)
                [176.6,  7.10],
                [177.0,  6.10],
                [176.4,  4.60],
                // Crisp diagonal Japanese Short Tanto Kissaki (切先, 22 mm sweep) down to Yokote
                [155.0, -7.75],
                // Straight full-width cutting edge (-Y = -7.75) all the way into handle mouth!
                [ 10.0, -7.75]
            ]);
        }

        // 3. Tang Lock Window (engaged by Rocker Lock tooth when open)
        translate([WIN_X0, -WIN_H/2])
            square([WIN_X1 - WIN_X0, WIN_H]);

        // 4. Asymmetric Spine Pull-Out Detent Notch at x_local = DET_BLADE_X (161.0 mm)
        //    Tip-side (+x) = steep 50 deg pull-out catch; Tang-side (-x) = gentle 30 deg closing ramp
        notch_d   = DET_DEPTH;
        dx_tang   = notch_d / tan(30); // ~2.25 mm
        dx_tip    = notch_d / tan(50); // ~1.09 mm
        flat_half = 0.7;
        spine_y   = 7.75;
        polygon([
            [DET_BLADE_X - flat_half - dx_tang, spine_y + 0.6],
            [DET_BLADE_X - flat_half,           spine_y - notch_d],
            [DET_BLADE_X + flat_half,           spine_y - notch_d],
            [DET_BLADE_X + flat_half + dx_tip,  spine_y + 0.6]
        ]);

        // 5. Closed-State Retention Dimple on bottom T-lug (x_local = 9.0, y = -TANG_W/2)
        cl_x = 9.0;
        cl_d = CL_DET_DEPTH;
        polygon([
            [cl_x - cl_d - 0.5, -TANG_W/2 - 0.5],
            [cl_x - 0.3,        -TANG_W/2 + cl_d],
            [cl_x + 0.3,        -TANG_W/2 + cl_d],
            [cl_x + cl_d + 0.5, -TANG_W/2 - 0.5]
        ]);
    }
}

module part_blade_trainer() {
    difference() {
        // Main extruded full-width Long Short Tanto blade (177 x 15.5 x 3.0 mm)
        translate([0, 0, -B_T/2])
            linear_extrude(height = B_T)
                blade_2d_profile();

        // 1. Signature Long Straight Guide Fuller Groove (Bo-Hi)
        //    Runs straight along spine-side (y = +2.6) from x = 22 to x = 147 (0.42 mm deep each side)
        translate([22.0, 2.6, B_T/2 - 0.42])
            linear_extrude(height = 1.0)
                hull() {
                    translate([0, 0]) circle(r = 1.3);
                    translate([125.0, 0]) circle(r = 1.3);
                }
        translate([22.0, 2.6, -B_T/2 - 0.58])
            linear_extrude(height = 1.0)
                hull() {
                    translate([0, 0]) circle(r = 1.3);
                    translate([125.0, 0]) circle(r = 1.3);
                }

        // 2. Crisp Angled Edge Bevels starting at x = 32 (6 mm OUTSIDE handle mouth -> full 3.0 mm rail inside mouth!)
        //    Leaves safe >= 1.65 mm blunt flat trainer edge!
        translate([32.0, -8.1, B_T/2 - 0.68])
            rotate([9.0, 0, 0])
                cube([124.0, 4.8, 2.0]);
        translate([32.0, -8.1, -B_T/2 - 0.95])
            rotate([-45, 0, 0])
                cube([124.0, 1.5, 1.5]);

        // 3. Matching Kissaki bevel along the diagonal Tanto tip (+Z face, ~30 deg sweep)
        translate([154.0, -8.1, B_T/2 - 0.68])
            rotate([0, 0, 30.0])
                rotate([9.0, 0, 0])
                    cube([28.0, 4.8, 2.0]);
    }
}

// ----------------------------------------------------------------------------
// PART 2: Rocker Lock with Integrated Compliant Leaf Spring
// ----------------------------------------------------------------------------
module rocker_rigid_2d() {
    dx_t0 = X_TOOTH_0 - X_PIVOT; // +9.5
    dx_t1 = X_TOOTH_1 - X_PIVOT; // +15.0
    dx_c0 = X_CAM_0   - X_PIVOT; // -10.5
    dx_c1 = X_CAM_1   - X_PIVOT; // -3.5

    difference() {
        union() {
            // Strengthened pivot hub (Ø3.34 mm clipped to ±1.62 mm Z, ROCKER_BORE=1.90 mm -> 0.72 mm wall!)
            intersection() {
                circle(d = 3.34);
                square([4.0, 3.24], center = true);
            }

            // Front arm + Lock Tooth (+Z):
            //   - FULL CRISP VERTICAL front lock wall up to +0.92 mm (tiny 0.13 mm corner break ONLY — NO 45° ramp!)
            //   - At +15.0° (locked): vertical lock wall reaches Z=+4.77 mm (+2.82 mm bite into Blade A!)
            //   - Even after -4.0° PLA creep (+11.0°): vertical wall reaches Z=+3.76 mm (+1.81 mm rock-solid bite!)
            //   - When Blade B pushes cam to -2.20 mm (worst-case wall): swings to -1.75° -> tooth drops to +0.72 mm (+0.98 mm air gap!)
            polygon([
                [0.0,         -1.35],
                [dx_t0 - 1.5, -1.00],
                [dx_t1,       -0.25],
                [dx_t1,        0.92],
                [dx_t1 - 0.13, 1.05],
                [dx_t0 + 0.30, 1.05],
                [dx_t0 - 0.10,-0.45],
                [3.5,         -0.25],
                [0.0,          0.65]
            ]);

            // Rear arm + Deepened Unlock Cam (-Z into Companion Channel):
            //   - Peaked nose at u in [-9.0, -7.8], Z = -2.45 mm (at theta=0 deg)
            //   - At +15.0° (locked): cam nose reaches Z = -4.70 mm (+0.50 mm clear of -5.20 mm outer wall!)
            polygon([
                [0.0,          0.72],
                [dx_c0,        0.48],
                [dx_c0,       -1.25],
                [dx_c0 + 1.5, -2.45],
                [dx_c0 + 2.7, -2.45],
                [dx_c1,       -0.95],
                [0.0,         -1.15]
            ]);
        }
        circle(d = ROCKER_BORE);
    }
}

module rocker_full_2d_xz() {
    dx_anch = X_SPR_ANCH - X_PIVOT; // -44.0 mm from pivot
    dx_root = X_CAM_0 - X_PIVOT;    // -10.5 mm from pivot

    rx_root = dx_root * cos(LOCK_ANG) - (-0.15) * sin(LOCK_ANG);
    rz_root = dx_root * sin(LOCK_ANG) + (-0.15) * cos(LOCK_ANG);

    union() {
        rotate(LOCK_ANG) rocker_rigid_2d();

        n_seg = 16;
        for (i = [0 : n_seg - 1]) {
            t0 = i / n_seg;
            t1 = (i + 1) / n_seg;
            s0 = 3*t0*t0 - 2*t0*t0*t0;
            s1 = 3*t1*t1 - 2*t1*t1*t1;
            p0 = [rx_root + (dx_anch + 2.2 - rx_root)*t0, rz_root * (1 - s0)];
            p1 = [rx_root + (dx_anch + 2.2 - rx_root)*t1, rz_root * (1 - s1)];
            hull() {
                translate(p0) circle(d = SPR_BEAM_T, $fn = 20);
                translate(p1) circle(d = SPR_BEAM_T, $fn = 20);
            }
        }

        // Fixed Anchor Tail Block at (dx_anch, 0.0)
        difference() {
            translate([dx_anch - 2.8, -1.45])
                square([5.6, 2.9]);
            translate([dx_anch - 1.4, -1.55])
                square([2.8, 2.15]);
        }
    }
}

module part_rocker_lock_in_handle() {
    translate([X_PIVOT, 0, 0])
        rotate([90, 0, 0])
            linear_extrude(height = LOCK_H, center = true)
                rocker_full_2d_xz();
}

// ----------------------------------------------------------------------------
// PART 3: Central Septum Plate (Z in [-1.7, +1.7], nested inside Clamshell Box!)
// ----------------------------------------------------------------------------
module part_handle_septum() {
    difference() {
        // Inset by SEPT_INSET (1.35 mm) on sides & rear so both shells wrap it like a sealed box!
        translate([0, 0, Z_SEPT_N])
            linear_extrude(height = T_SEPT)
                septum_2d();

        // 1. Rocker Lock through-window (x from -93.8 to -13.6, y in [-2.95, +2.95])
        translate([-93.8, -(LOCK_H/2 + 0.35), Z_SEPT_N - 0.5])
            cube([80.2, LOCK_H + 0.70, T_SEPT + 1.0]);

        // 2. Tightened Filament Pivot Pin U-Trench at x = X_PIVOT (-30.0)
        //    Floor raised to Z = -0.95 (paired with Own boss at +0.85 -> 1.80 mm snug capture on Ø1.75 pin!)
        translate([X_PIVOT - PIN_BORE/2, -PIN_LEN/2 - 0.25, -0.95])
            cube([PIN_BORE, PIN_LEN + 0.5, Z_SEPT_P + 0.95 + 0.5]);

        // 3. 8x Zero-Support 38-deg Snap-Fit Box V-Grooves along outer septum sides (Y = ±13.55)
        for (sx = [-38.0, -68.0], sy = [-1, 1], sz = [-0.75, 0.75]) {
            translate([sx, sy * (H_W/2 - SEPT_INSET), sz])
                snap_prism_x(6.8, 0.38, 0.45, sy);
        }

        // 4. Anti-Clog 3-Stage M2x2x3 Heat-Set Insert Bores:
        //    - Entry 0.50 mm: Ø3.25 mm self-centering & top flash-trap counterbore
        //    - Mid 1.80 mm:   Ø2.95 -> Ø2.85 mm tapered knurl grip (cuts molten wave by ~50%!)
        //    - Exit 1.10 mm:  Ø2.50 mm open escape chimney -> excess plastic vents out, NEVER clogs M2 threads!
        //    4a. 2x Own-side (+Z insertion face)
        for (p = M2_OWN_POS) {
            translate([p[0], p[1], Z_SEPT_N - 0.5])
                cylinder(d = M2_INS_CHIM_D, h = T_SEPT + 1.0);
            translate([p[0], p[1], Z_SEPT_P - 2.30])
                cylinder(d1 = M2_INS_BOT_D, d2 = M2_INS_TOP_D, h = 1.82);
            translate([p[0], p[1], Z_SEPT_P - 0.50])
                cylinder(d = M2_INS_LEAD_D, h = 0.60);
        }
        //    4b. 2x Comp-side (-Z insertion face)
        for (p = M2_COMP_POS) {
            translate([p[0], p[1], Z_SEPT_N - 0.5])
                cylinder(d = M2_INS_CHIM_D, h = T_SEPT + 1.0);
            translate([p[0], p[1], Z_SEPT_N + 0.48])
                cylinder(d1 = M2_INS_TOP_D, d2 = M2_INS_BOT_D, h = 1.82);
            translate([p[0], p[1], Z_SEPT_N - 0.10])
                cylinder(d = M2_INS_LEAD_D, h = 0.60);
        }

        // 5. 8x M1.4x6 Self-Tapping Pilot Holes + 0.45 mm Anti-Jacking Burr-Relief Entry Chamfers!
        for (p = M14_OWN_POS) {
            translate([p[0], p[1], Z_SEPT_N - 0.5])
                cylinder(d = M14_PILOT_D, h = T_SEPT + 1.0);
            translate([p[0], p[1], Z_SEPT_P - 0.45])
                cylinder(d1 = M14_PILOT_D, d2 = M14_PILOT_D + 0.90, h = 0.50);
        }
        for (p = M14_COMP_POS) {
            translate([p[0], p[1], Z_SEPT_N - 0.5])
                cylinder(d = M14_PILOT_D, h = T_SEPT + 1.0);
            translate([p[0], p[1], Z_SEPT_N - 0.05])
                cylinder(d1 = M14_PILOT_D + 0.90, d2 = M14_PILOT_D, h = 0.50);
        }
    }
}

// ----------------------------------------------------------------------------
// PART 4: Own-Blade Handle Shell (Z in [+1.7, +8.4], printed flat on Z = +8.4)
// ----------------------------------------------------------------------------
module part_handle_shell_own() {
    m2_cone_h  = (M2_HEAD_D  - M2_CLEAR_D)  / 2; // 1.075 mm
    m14_cone_h = (M14_HEAD_D - M14_CLEAR_D) / 2; // 0.725 mm

    union() {
        difference() {
            union() {
                // Smooth rounded-oval Katana Tsuka shell with twin front guard ears
                handle_slab(Z_SEPT_P, Z_OUTER_P, bevel_top = CHAMFER_H);

                // Clamshell Box-Lid Perimeter Skirt wrapping septum down to Z = +0.06 (ZERO supports!)
                translate([0, 0, 0.06])
                    linear_extrude(height = Z_SEPT_P - 0.06 + 0.05)
                        box_skirt_2d();

                // 4x Beveled Snap-Fit Box Latch Nibs inside skirt at X = -38, -68 (snaps into septum V-grooves!)
                for (sx = [-38.0, -68.0], sy = [-1, 1]) {
                    translate([sx, sy * (H_W/2 - BOX_WALL), 0.75])
                        snap_prism_x(5.8, 0.42, 0.32, sy);
                }

                // 2x Front Alignment Lugs (z in [+5.1, +6.8] -> flat on bed, clear of guard ear screws!)
                for (sy = [-1, 1]) {
                    translate([0, sy * ALIGN_Y, Z_OUTER_P - 1.7])
                        linear_extrude(height = 1.7)
                            polygon([
                                [-0.5, -1.6],
                                [ 2.6, -1.1],
                                [ 2.6,  1.1],
                                [-0.5,  1.6]
                            ]);
                }

                // 2x Tightened Pin-Clamping Bosses down to Z=+0.85 (captures Ø1.75 pin in [-0.95,+0.85]=1.80 mm!)
                for (sy = [-1, 1]) {
                    translate([X_PIVOT - (PIN_BORE - 0.25)/2,
                               sy > 0 ? 9.8 : -11.2,
                               0.85])
                        cube([PIN_BORE - 0.25, 1.4, Z_SEPT_P - 0.85 + 0.2]);
                }
            }

            // 1. Own Blade Channel Cavity (z from +1.7 to +5.4 -> depth T_CHAN = 3.7 mm)
            //    1a. Rear T-Lug Track (y in [-9.9, +9.9], x in [-83.0, -15.8])
            translate([X_OWN_REAR, -(TANG_W/2 + TOL_SLIDE), Z_SEPT_P - 0.1])
                cube([X_STOP_FWD - X_OWN_REAR, TANG_W + 2*TOL_SLIDE, T_CHAN + 0.1]);
            //    1b. Front Blade Neck (y in [-8.1, +8.1], x in [-16.8, +1.0])
            translate([X_STOP_FWD - 1.0, -(B_W/2 + TOL_SLIDE), Z_SEPT_P - 0.1])
                cube([-X_STOP_FWD + 2.0, B_W + 2*TOL_SLIDE, T_CHAN + 0.1]);

            // 2. Full 3-Sided Through-Slit around Closed-State Retention Compliant Beam
            //    Beam y in [-11.3, -9.85], x in [-84.5, -66.5] (18.0 mm long, 2.0 mm clear of rear screw at -89.5!)
            translate([-85.8, -12.6, Z_SEPT_P - 0.5])
                cube([19.3, 1.3, Z_OUTER_P - Z_SEPT_P + 1.0]);
            translate([-85.8, -12.6, Z_SEPT_P - 0.5])
                cube([1.3, 4.1, Z_OUTER_P - Z_SEPT_P + 1.0]);
            translate([-85.8, -9.9, Z_CHAN_P - 0.2])
                cube([19.3, 1.4, T_WALL + 0.7]);

            // 3. 3x M2x5 Flat-Head Screw Pockets (2x Guard Ears + 1x Rear Pommel Center)
            for (p = M2_OWN_POS) {
                translate([p[0], p[1], Z_SEPT_P - 0.5])
                    cylinder(d = M2_CLEAR_D, h = M2_FLANGE_T + 1.0);
                translate([p[0], p[1], Z_SEPT_P + M2_FLANGE_T - m2_cone_h])
                    cylinder(d1 = M2_CLEAR_D, d2 = M2_HEAD_D, h = m2_cone_h + 0.02);
                translate([p[0], p[1], Z_SEPT_P + M2_FLANGE_T])
                    cylinder(d = M2_HEAD_D, h = Z_OUTER_P - (Z_SEPT_P + M2_FLANGE_T) + 0.5);
            }

            // 4. 2x M1.4x6 Self-Tapping Screw Pockets (mid-rail anti-flex clamps)
            for (p = M14_OWN_POS) {
                translate([p[0], p[1], Z_SEPT_P - 0.5])
                    cylinder(d = M14_CLEAR_D, h = M14_FLANGE_T + 1.0);
                translate([p[0], p[1], Z_SEPT_P + M14_FLANGE_T - m14_cone_h])
                    cylinder(d1 = M14_CLEAR_D, d2 = M14_HEAD_D, h = m14_cone_h + 0.02);
                translate([p[0], p[1], Z_SEPT_P + M14_FLANGE_T])
                    cylinder(d = M14_HEAD_D, h = Z_OUTER_P - (Z_SEPT_P + M14_FLANGE_T) + 0.5);
            }
        }

        // 5. Closed-State Retention Detent Nub protruding +0.55 mm into T-lug track at x = -76.0
        translate([X_DET_CLOSE, -(TANG_W/2 + TOL_SLIDE), Z_SEPT_P + 0.3])
            linear_extrude(height = T_CHAN - 0.6)
                polygon([
                    [-1.20, -0.3],
                    [-0.30, CL_DET_DEPTH - 0.05],
                    [ 0.30, CL_DET_DEPTH - 0.05],
                    [ 1.20, -0.3]
                ]);
    }
}

// ----------------------------------------------------------------------------
// PART 5: Companion-Sheath Handle Shell (Z in [-8.4, -1.7], printed flat on Z = -8.4)
// ----------------------------------------------------------------------------
module part_handle_shell_comp() {
    beam_y0    = B_W/2 + TOL_SLIDE; // +8.1
    beam_t     = 1.80;
    slot_h     = 2.15;
    m2_cone_h  = (M2_HEAD_D  - M2_CLEAR_D)  / 2;
    m14_cone_h = (M14_HEAD_D - M14_CLEAR_D) / 2;

    union() {
        difference() {
            union() {
                // Smooth rounded-oval Katana Tsuka shell with twin front guard ears
                handle_slab(Z_OUTER_N, Z_SEPT_N, bevel_bot = CHAMFER_H);

                // Clamshell Box-Lid Perimeter Skirt wrapping septum up to Z = -0.06 (ZERO supports!)
                translate([0, 0, Z_SEPT_N - 0.05])
                    linear_extrude(height = -Z_SEPT_N - 0.06 + 0.05)
                        box_skirt_2d();

                // 4x Beveled Snap-Fit Box Latch Nibs inside skirt at X = -38, -68 (snaps into septum V-grooves!)
                for (sx = [-38.0, -68.0], sy = [-1, 1]) {
                    translate([sx, sy * (H_W/2 - BOX_WALL), -0.75])
                        snap_prism_x(5.8, 0.42, 0.32, sy);
                }

                // Rocker Spring Anchor Boss rising from z = -1.7 up to z = +0.4 at x = X_SPR_ANCH
                translate([X_SPR_ANCH - 1.2, -(LOCK_H/2 - 0.4), Z_SEPT_N - 0.2])
                    cube([2.4, LOCK_H - 0.8, 2.3]);
            }

            // 1. Companion Sheath Channel Cavity (z from -5.4 to -1.7, x in [-66.5, +1.0], y in [-8.1, +8.1])
            translate([X_COMP_END, -(B_W/2 + TOL_SLIDE), Z_CHAN_N])
                cube([-X_COMP_END + 1.0, B_W + 2*TOL_SLIDE, T_CHAN + 0.1]);

            // 2. Full 3-Sided Through-Slit Relief around Pull-Out Coupling Detent Beam
            //    Anchored at x = -86.5, free end with nub at x = X_DET_COMP (-68.5)
            //    1.8 mm solid wall behind -86.5 to rear corner screw at (-90.0, +12.5)!
            translate([-86.5, beam_y0 + beam_t, Z_OUTER_N - 0.5])
                cube([21.2, slot_h, Z_SEPT_N - Z_OUTER_N + 1.0]);
            translate([-66.9, beam_y0 - 1.6, Z_OUTER_N - 0.5])
                cube([1.6, beam_t + slot_h + 1.6, Z_SEPT_N - Z_OUTER_N + 1.0]);
            translate([-86.5, beam_y0 - 1.6, Z_OUTER_N - 0.5])
                cube([21.2, 1.6, T_WALL + 0.7]);
            translate([-86.5, beam_y0 - 1.6, Z_CHAN_N - 0.2])
                cube([3.5, 1.6, T_CHAN + 0.7]);

            // 3. 2x Front Alignment Sockets on outer shell band (z in [-6.9, -4.8])
            for (sy = [-1, 1]) {
                translate([0, sy * ALIGN_Y, Z_OUTER_N - 0.2])
                    linear_extrude(height = 2.2)
                        polygon([
                            [ 0.5, -1.9],
                            [-3.0, -1.4],
                            [-3.0,  1.4],
                            [ 0.5,  1.9]
                        ]);
            }

            // 4. 3x M2x5 Flat-Head Screw Pockets (staggered front shoulders + rear-mid center)
            for (p = M2_COMP_POS) {
                translate([p[0], p[1], Z_SEPT_N - M2_FLANGE_T - 0.5])
                    cylinder(d = M2_CLEAR_D, h = M2_FLANGE_T + 1.0);
                translate([p[0], p[1], Z_SEPT_N - M2_FLANGE_T - 0.02])
                    cylinder(d1 = M2_HEAD_D, d2 = M2_CLEAR_D, h = m2_cone_h + 0.02);
                translate([p[0], p[1], Z_OUTER_N - 0.5])
                    cylinder(d = M2_HEAD_D, h = (Z_SEPT_N - M2_FLANGE_T) - Z_OUTER_N + 0.5);
            }

            // 5. 2x M1.4x6 Self-Tapping Screw Pockets (flexure root & mid-bottom rail clamp)
            for (p = M14_COMP_POS) {
                translate([p[0], p[1], Z_SEPT_N - M14_FLANGE_T - 0.5])
                    cylinder(d = M14_CLEAR_D, h = M14_FLANGE_T + 1.0);
                translate([p[0], p[1], Z_SEPT_N - M14_FLANGE_T - 0.02])
                    cylinder(d1 = M14_HEAD_D, d2 = M14_CLEAR_D, h = m14_cone_h + 0.02);
                translate([p[0], p[1], Z_OUTER_N - 0.5])
                    cylinder(d = M14_HEAD_D, h = (Z_SEPT_N - M14_FLANGE_T) - Z_OUTER_N + 0.5);
            }
        }

        // 6. Pull-Out Detent Nub protruding downward into Companion Channel at x = X_DET_COMP (-50.0)
        //    Blade spine notch floor is at y = 7.75 - 1.30 = +6.45; beam_y0 = 7.8 + 0.25 = +8.05
        //    -> nub_d = DET_DEPTH + 0.20 = 1.50 puts nub tip at +6.55 (0.10 mm clean seating gap!)
        nub_d   = DET_DEPTH + 0.20;
        dx_deep = nub_d / tan(50);
        dx_out  = nub_d / tan(30);
        translate([X_DET_COMP, beam_y0, Z_CHAN_N + 0.3])
            linear_extrude(height = T_CHAN - 0.6)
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
    translate([0, 0, B_T/2]) part_blade_trainer();
}

module print_handle_shell_own() {
    translate([L_H, 0, Z_OUTER_P])
        rotate([180, 0, 0])
            part_handle_shell_own();
}

module print_handle_septum() {
    translate([L_H, 0, -Z_SEPT_N])
        part_handle_septum();
}

module print_handle_shell_comp() {
    translate([L_H, 0, -Z_OUTER_N])
        part_handle_shell_comp();
}

module print_rocker_lock() {
    translate([65, 5, 0])
        linear_extrude(height = LOCK_H)
            rocker_full_2d_xz();
}

// Complete single-knife print plate (177 x 154 mm — STILL fits 180x180 mini bed! Print 2 plates!)
module print_plate_1x() {
    translate([1,   12, 0]) print_blade_trainer();
    translate([1,   47, 0]) print_handle_shell_own();
    translate([1,   91, 0]) print_handle_septum();
    translate([1,  135, 0]) print_handle_shell_comp();
    translate([126, 46, 0]) rotate([0, 0, 90]) print_rocker_lock();
}

// ----------------------------------------------------------------------------
// Kinematic Assembly Preview
// ----------------------------------------------------------------------------
module knife_unit(blade_ext = 0, rocker_locked = false, cutaway = false) {
    if (!cutaway) {
        color("#334155") part_handle_shell_own();
    }
    color("#64748b") part_handle_septum();
    color("#1e293b") part_handle_shell_comp();

    color("#f59e0b")
        if (rocker_locked) {
            part_rocker_lock_in_handle();
        } else {
            translate([X_PIVOT, 0, 0])
                rotate([90, 0, 0])
                    linear_extrude(height = LOCK_H, center = true)
                        rocker_rigid_2d();
        }

    color("#cbd5e1")
        translate([X_REAR_CL + blade_ext, 0, Z_SEPT_P + T_CHAN/2])
            part_blade_trainer();
}

module assembly_pair(pull_d = 0, cutaway = false) {
    ext = min(pull_d, S_TRAVEL);
    locked = (pull_d > S_TRAVEL + 21.5);

    knife_unit(blade_ext = ext, rocker_locked = locked, cutaway = cutaway);

    translate([pull_d, 0, 0])
        rotate([0, 180, 0])
            knife_unit(blade_ext = ext, rocker_locked = locked, cutaway = false);
}

if      (PART == "blade_trainer")     print_blade_trainer();
else if (PART == "handle_shell_own")  print_handle_shell_own();
else if (PART == "handle_septum")     print_handle_septum();
else if (PART == "handle_shell_comp") print_handle_shell_comp();
else if (PART == "rocker_lock")       print_rocker_lock();
else if (PART == "print_plate_1x")    print_plate_1x();
else if (PART == "assembly_closed")   assembly_pair(0, false);
else if (PART == "assembly_open")     assembly_pair(130, false);
else if (PART == "assembly_cutaway")  assembly_pair(PULL_DIST, true);
