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
        // 1. Sleek slim slightly-tapered Katana Tsuka body + rounded rear pommel (H_W = 28.8 mm)
        polygon([
            [  0.0,  14.4],
            [ -8.0,  14.4],
            [-45.0,  14.2],
            [-80.0,  14.2],
            [-88.0,  13.5],
            [-92.5,  11.6],
            [-95.0,   8.4],
            [-96.0,   4.2],
            [-96.0,  -4.2],
            [-95.0,  -8.4],
            [-92.5, -11.6],
            [-88.0, -13.5],
            [-80.0, -14.2],
            [-45.0, -14.2],
            [ -8.0, -14.4],
            [  0.0, -14.4]
        ]);

        // 2. Twin Compact Front Guard Ears + Tapered Fuchi Collar housing Ø5.5 mm M2 pockets!
        //    - Own guard ear screw at (-4.6, ±13.8) with r=4.5 mm ear (>=1.75 mm outer rim!)
        //    - Comp collar shoulder screw at (-11.8, ±12.4) with r=4.3 mm flare (>=1.55 mm outer rim!)
        for (sy = [-1, 1]) {
            hull() {
                translate([ -4.6, sy * 13.8]) circle(r = 4.5);
                translate([ -1.8, sy * 14.4]) circle(r = 1.8);
                translate([ -1.5, sy * 10.5]) circle(r = 1.5);
                translate([-11.8, sy * 12.4]) circle(r = 4.3);
                translate([-16.5, sy * 12.2]) circle(r = 2.1);
            }
        }
    }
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
            // Elliptical quarter-circle inset profile (max inset = 1.95 mm -> keeps all screw rims clean!)
            frac = (i + 1) / steps;
            ins = 1.95 * (1 - sqrt(1 - frac * frac * 0.92));
            translate([0, 0, z1 - bevel_top + i * dz])
                linear_extrude(height = dz + 0.02)
                    handle_2d(ins);
        }
    } else if (bevel_bot > 0) {
        dz = bevel_bot / steps;
        for (i = [0 : steps - 1]) {
            frac = (steps - i) / steps;
            ins = 1.95 * (1 - sqrt(1 - frac * frac * 0.92));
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

            // 2. Curved-Silhouette Japanese Short Tanto Blade (exact reference photo shape!)
            //    Strictly inside y in [-7.8, +7.8] so it glides straight inside both handles!
            polygon([
                // Spine (+Y): starts straight inside handle/ricasso, sweeps gently UPWARD (Sori!)
                [ 10.0,  5.6],
                [ 34.0,  5.6],   // Straight ricasso spine
                [ 55.0,  6.1],
                [ 78.0,  6.7],
                [102.0,  7.3],
                [118.0,  7.65],  // Reaches upper channel envelope for Pull-Out Detent Notch!
                [146.2,  7.65],  // Straight upper spine across detent notch to tip
                // Safe rounded safety Tanto tip (R ~ 1.4 mm equivalent bevel)
                [147.6,  7.1],
                [148.0,  6.1],
                [147.4,  4.8],
                // Crisp diagonal Tanto Kissaki (切先, ~52 deg sweep from tip down to Yokote!)
                [130.0, -4.6],   // Yokote belly corner
                // Gently curving Japanese Katana cutting edge (convex sweep!)
                [108.0, -6.2],
                [ 84.0, -7.2],
                [ 62.0, -7.7],
                [ 48.0, -7.8],   // Full blade belly
                // Signature angled ricasso / choil plunge step from reference photo!
                [ 42.5, -5.2],   // Crisp ~48 deg step-in into narrow ricasso neck
                [ 10.0, -5.2]
            ]);
        }

        // 3. Tang Lock Window (engaged by Rocker Lock tooth when open)
        translate([WIN_X0, -WIN_H/2])
            square([WIN_X1 - WIN_X0, WIN_H]);

        // 4. Asymmetric Spine Pull-Out Detent Notch at x_local = DET_BLADE_X (132.0 mm)
        //    Tip-side (+x) = steep 50 deg pull-out catch; Tang-side (-x) = gentle 30 deg closing ramp
        notch_d   = DET_DEPTH;
        dx_tang   = notch_d / tan(30); // ~2.25 mm
        dx_tip    = notch_d / tan(50); // ~1.09 mm
        flat_half = 0.7;
        spine_y   = 7.65;
        polygon([
            [DET_BLADE_X - flat_half - dx_tang, spine_y + 0.6],
            [DET_BLADE_X - flat_half,           spine_y - notch_d],
            [DET_BLADE_X + flat_half,           spine_y - notch_d],
            [DET_BLADE_X + flat_half + dx_tip,  spine_y + 0.6]
        ]);

        // 5. Closed-State Retention Dimple on bottom T-lug (x_local = 6.0, y = -TANG_W/2)
        cl_x = 6.0;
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
        // Main extruded curved Short Tanto blade (3.1 mm thick)
        translate([0, 0, -B_T/2])
            linear_extrude(height = B_T)
                blade_2d_profile();

        // 1. Signature Long Straight Guide Fuller Groove (Bo-Hi) from reference photo!
        //    Runs straight along spine-side (y = +2.3) from x = 24 to x = 112 (0.45 mm deep each side)
        translate([24.0, 2.3, B_T/2 - 0.45])
            linear_extrude(height = 1.0)
                hull() {
                    translate([0, 0]) circle(r = 1.3);
                    translate([88.0, 0]) circle(r = 1.3);
                }
        translate([24.0, 2.3, -B_T/2 - 0.55])
            linear_extrude(height = 1.0)
                hull() {
                    translate([0, 0]) circle(r = 1.3);
                    translate([88.0, 0]) circle(r = 1.3);
                }

        // 2. Crisp Angled Edge Bevels (top +Z wide katana grind, bottom -Z 45 deg bed-safe chamfer)
        //    Leaves safe >= 1.6 mm blunt flat trainer edge!
        translate([46.0, -8.2, B_T/2 - 0.75])
            rotate([0, 0, 2.5])
                rotate([9.5, 0, 0])
                    cube([86.0, 5.2, 2.0]);
        translate([46.0, -8.2, -B_T/2 - 0.90])
            rotate([0, 0, 2.5])
                rotate([-45, 0, 0])
                    cube([86.0, 1.6, 1.6]);

        // 3. Matching Kissaki bevel along the diagonal Tanto tip (+Z face)
        translate([129.0, -5.0, B_T/2 - 0.75])
            rotate([0, 0, 31.0])
                rotate([9.5, 0, 0])
                    cube([24.0, 5.2, 2.0]);
    }
}

// ----------------------------------------------------------------------------
// PART 2: Rocker Lock with Integrated Compliant Leaf Spring
// ----------------------------------------------------------------------------
module rocker_rigid_2d() {
    dx_t0 = X_TOOTH_0 - X_PIVOT; // +9.5
    dx_t1 = X_TOOTH_1 - X_PIVOT; // +14.4
    dx_c0 = X_CAM_0   - X_PIVOT; // -10.5
    dx_c1 = X_CAM_1   - X_PIVOT; // -3.5

    difference() {
        union() {
            // Strengthened pivot hub (Ø3.34 mm clipped to ±1.62 mm Z -> fits 3.4 mm septum, 0.65 mm wall!)
            intersection() {
                circle(d = 3.34);
                square([4.0, 3.24], center = true);
            }

            // Front arm + Lock Tooth (+Z):
            //   - At theta=0 deg (unlocked), tooth top is only +0.95 mm (0.75 mm below septum +1.70!)
            //   - When Blade B pushes cam to -2.30 mm (worst-case outer wall!), rocker swings to -1.4 deg
            //     -> tooth drops to +0.69 mm (+1.01 mm wide-open air gap below Blade A!)
            //   - At theta=+12.5 deg (locked), tooth rises to +3.93 mm (2.23 mm deep lockup!)
            //   - 45-deg top-front lead-in bevel prevents burr snagging while keeping lower lock face crisp vertical!
            polygon([
                [0.0,         -1.30],
                [dx_t0 - 1.5, -0.88],
                [dx_t1,       -0.28],
                [dx_t1,        0.42],
                [dx_t1 - 0.55, 0.95],
                [dx_t0 + 0.4,  0.95],
                [dx_t0 - 0.2, -0.15],
                [0.0,          0.70]
            ]);

            // Rear arm + Deepened Unlock Cam (-Z into Companion Channel):
            //   - Peaked nose at u in [-9.5, -8.2], Z = -2.50 mm (at theta=0 deg)
            //   - Smooth 26-deg front entry ramp from u = -3.5 (X = -35.5) -> zero snag on Blade B entry!
            //   - At theta=+12.5 deg (locked), cam nose reaches -4.50 mm (0.90 mm clear of -5.40 mm shell wall!)
            polygon([
                [0.0,          0.72],
                [dx_c0,        0.48],
                [dx_c0,       -1.35],
                [dx_c0 + 1.0, -2.50],
                [dx_c0 + 2.3, -2.50],
                [dx_c1,       -0.98],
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
// PART 3: Central Septum Plate (Z in [-1.7, +1.7], flat print on bed)
// ----------------------------------------------------------------------------
module part_handle_septum() {
    difference() {
        handle_slab(Z_SEPT_N, Z_SEPT_P);

        // 1. Rocker Lock through-window (x from -79.4 to -16.0, y in [-2.95, +2.95])
        translate([-79.4, -(LOCK_H/2 + 0.35), Z_SEPT_N - 0.5])
            cube([63.4, LOCK_H + 0.70, T_SEPT + 1.0]);

        // 2. Filament Pivot Pin U-Trench at x = X_PIVOT (-32.0)
        translate([X_PIVOT - PIN_BORE/2, -PIN_LEN/2 - 0.3, -1.05])
            cube([PIN_BORE, PIN_LEN + 0.6, Z_SEPT_P + 1.05 + 0.5]);

        // 3. Staggered M2x2x3 Heat-Set Insert Bores (Ø2.75 mm + 0.35 mm entry chamfer)
        //    3a. 3x Own-side (+Z): 2x Front Guard Ears + 1x Rear Pommel Center (EXACT photo layout!)
        for (p = M2_OWN_POS) {
            translate([p[0], p[1], Z_SEPT_N - 0.5])
                cylinder(d = M2_INSERT_D, h = T_SEPT + 1.0);
            translate([p[0], p[1], Z_SEPT_P - 0.40])
                cylinder(d1 = M2_INSERT_D, d2 = M2_INSERT_D + 0.80, h = 0.45);
        }
        //    3b. 3x Comp-side (-Z): staggered front shoulders + rear-mid pommel center
        for (p = M2_COMP_POS) {
            translate([p[0], p[1], Z_SEPT_N - 0.5])
                cylinder(d = M2_INSERT_D, h = T_SEPT + 1.0);
            translate([p[0], p[1], Z_SEPT_N - 0.05])
                cylinder(d1 = M2_INSERT_D + 0.80, d2 = M2_INSERT_D, h = 0.45);
        }

        // 4. 4x M1.4x6 Self-Tapping Pilot Holes (Ø1.20 mm through-holes)
        for (p = concat(M14_OWN_POS, M14_COMP_POS)) {
            translate([p[0], p[1], Z_SEPT_N - 0.5])
                cylinder(d = M14_PILOT_D, h = T_SEPT + 1.0);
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

                // 2x Front Alignment Lugs (z in [+6.4, +8.4] -> flat on bed, clear of guard ear screws!)
                for (sy = [-1, 1]) {
                    translate([0, sy * ALIGN_Y, Z_OUTER_P - 2.0])
                        linear_extrude(height = 2.0)
                            polygon([
                                [-0.5, -1.6],
                                [ 2.6, -1.1],
                                [ 2.6,  1.1],
                                [-0.5,  1.6]
                            ]);
                }

                // 2x Pin-Clamping Bosses into septum U-trench ends (y in [10.1, 11.2] & [-11.2, -10.1])
                for (sy = [-1, 1]) {
                    translate([X_PIVOT - (PIN_BORE - 0.3)/2,
                               sy > 0 ? 10.1 : -11.2,
                               0.70])
                        cube([PIN_BORE - 0.3, 1.1, Z_SEPT_P - 0.70 + 0.2]);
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
            //    Beam y in [-11.3, -9.9], x in [-77.5, -59.0] (1.4 mm thick, 18.5 mm long)
            translate([-79.1, -12.6, Z_SEPT_P - 0.5])
                cube([20.1, 1.3, Z_OUTER_P - Z_SEPT_P + 1.0]);
            translate([-79.1, -12.6, Z_SEPT_P - 0.5])
                cube([1.6, 4.1, Z_OUTER_P - Z_SEPT_P + 1.0]);
            translate([-79.1, -9.9, Z_CHAN_P - 0.2])
                cube([20.1, 1.4, T_WALL + 0.7]);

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

        // 5. Closed-State Retention Detent Nub protruding +0.60 mm into T-lug track at x = -76.0
        translate([X_DET_CLOSE, -(TANG_W/2 + TOL_SLIDE), Z_SEPT_P + 0.3])
            linear_extrude(height = T_CHAN - 0.6)
                polygon([
                    [-1.5, -0.3],
                    [-0.35, CL_DET_DEPTH],
                    [ 0.35, CL_DET_DEPTH],
                    [ 1.5, -0.3]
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

                // Rocker Spring Anchor Boss rising from z = -1.7 up to z = +0.4 at x = -76.0
                translate([X_SPR_ANCH - 1.2, -(LOCK_H/2 - 0.4), Z_SEPT_N - 0.2])
                    cube([2.4, LOCK_H - 0.8, 2.3]);
            }

            // 1. Companion Sheath Channel Cavity (z from -5.4 to -1.7, x in [-66.5, +1.0], y in [-8.1, +8.1])
            translate([X_COMP_END, -(B_W/2 + TOL_SLIDE), Z_CHAN_N])
                cube([-X_COMP_END + 1.0, B_W + 2*TOL_SLIDE, T_CHAN + 0.1]);

            // 2. Full 3-Sided Through-Slit Relief around Pull-Out Coupling Detent Beam
            //    Anchored at x = -72.0, free end with nub at x = X_DET_COMP (-50.0)
            //    Beam y in [+8.1, +9.9], relief slot y in [+9.9, +12.05], solid outer rim [+12.05, +13.8]
            translate([-72.0, beam_y0 + beam_t, Z_OUTER_N - 0.5])
                cube([25.2, slot_h, Z_SEPT_N - Z_OUTER_N + 1.0]);
            translate([-48.4, beam_y0 - 1.6, Z_OUTER_N - 0.5])
                cube([1.6, beam_t + slot_h + 1.6, Z_SEPT_N - Z_OUTER_N + 1.0]);
            translate([-72.0, beam_y0 - 1.6, Z_OUTER_N - 0.5])
                cube([25.2, 1.6, T_WALL + 0.7]);
            translate([-72.0, beam_y0 - 1.6, Z_CHAN_N - 0.2])
                cube([6.0, 1.6, T_CHAN + 0.7]);

            // 3. 2x Front Alignment Sockets on outer shell band (z in [-8.5, -6.2])
            for (sy = [-1, 1]) {
                translate([0, sy * ALIGN_Y, Z_OUTER_N - 0.2])
                    linear_extrude(height = 2.5)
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
        //    Blade spine notch floor is at y = 7.65 - 1.30 = +6.35; beam_y0 = +8.10
        //    -> nub_d = DET_DEPTH + 0.30 = 1.60 puts nub tip at +6.50 (0.15 mm clean seating gap!)
        nub_d   = DET_DEPTH + 0.30;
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
    translate([48, 5, 0])
        linear_extrude(height = LOCK_H)
            rocker_full_2d_xz();
}

// Complete single-knife print plate (fits easily on 180x180 mini bed — print 2 plates!)
module print_plate_1x() {
    translate([5,   14, 0]) print_blade_trainer();
    translate([5,   48, 0]) print_handle_shell_own();
    translate([5,   90, 0]) print_handle_septum();
    translate([5,  132, 0]) print_handle_shell_comp();
    translate([108, 62, 0]) print_rocker_lock();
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
