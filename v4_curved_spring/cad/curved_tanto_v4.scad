// ============================================================================
// Instant Double Tanto v4.0 — Curved Katana-Arc & Coil-Spring Pin Edition
// Matches Marten's 3D-printed/early-metal prototype (curved silhouette,
// rectangular-with-rounded-corners grip, stepped fuller, twin front guard ears)
// with zero-creep ballpoint-pen coil spring + cross-pin lock!
// ============================================================================

include <params_v4.scad>;

PART = "assembly_open"; // blade_trainer | handle_shell_own | handle_septum | handle_shell_comp | rocker_lock | spring_plunger | print_plate_1x | assembly_closed | assembly_open

// ----------------------------------------------------------------------------
// Arc-Mapped 2D Polygon Builders (Exact Constant-Radius Katana Curvature!)
// ----------------------------------------------------------------------------
// Generates a smooth curved strip along arc s in [s0, s1], radial width [r_bot, r_top]
function arc_strip_pts(s0, s1, r_bot, r_top, n = ARC_SEGS) =
    concat(
        [ for (i = [0 : n]) arc_pt(s0 + (s1 - s0) * i / n, r_top) ],
        [ for (i = [n : -1 : 0]) arc_pt(s0 + (s1 - s0) * i / n, r_bot) ]
    );

// Generates a smooth curved strip with variable [s, r_bot, r_top] stations
function arc_profile_pts(stations) =
    let(m = len(stations))
    concat(
        [ for (i = [0 : m - 1]) arc_pt(stations[i][0], stations[i][2]) ],
        [ for (i = [m - 1 : -1 : 0]) arc_pt(stations[i][0], stations[i][1]) ]
    );

// ----------------------------------------------------------------------------
// Handle 2D Profile — Marten Rectangular-Rounded Curved Tsuka + Guard Ears
// ----------------------------------------------------------------------------
module handle_2d_base() {
    union() {
        // 1. Curved rectangular Tsuka body along R_ARC=1050 (r_off in [-15.1, +15.1], Kashira flare ±16.0)
        polygon(arc_profile_pts([
            [  0.0, -15.1,  15.1],
            [-10.0, -15.1,  15.1],
            [-20.0, -15.1,  15.1],
            [-32.0, -15.1,  15.1],
            [-45.0, -15.1,  15.1],
            [-58.0, -15.1,  15.1],
            [-70.0, -15.1,  15.1],
            [-80.0, -15.1,  15.1],
            [-84.0, -16.0,  16.0],
            [-93.5, -16.0,  16.0],
            [-96.2, -14.8,  14.8],
            [-97.6, -12.4,  12.4],
            [-98.0,  -9.0,   9.0]
        ]));

        // 2. Twin Compact Front Guard Ears + Tapered Fuchi Collar (exact Marten photo layout!)
        for (sy = [-1, 1]) {
            hull() {
                translate(arc_pt( -4.6, sy * 14.4)) circle(r = 4.6);
                translate(arc_pt( -1.8, sy * 15.1)) circle(r = 1.8);
                translate(arc_pt( -1.5, sy * 10.5)) circle(r = 1.5);
                translate(arc_pt(-11.8, sy * 12.8)) circle(r = 4.5);
                translate(arc_pt(-17.5, sy * 12.8)) circle(r = 2.3);
            }
        }
    }
}

// Extended front helper so perimeter inset / tray lip stays open at front mating face s = 0
module handle_2d_ext_front() {
    union() {
        handle_2d_base();
        translate([0, -15.1]) square([4.5, 30.2]);
    }
}

// Central septum 2D profile: inset by SEPT_INSET (1.55 mm) on sides/rear -> drops cleanly into box tray!
module septum_2d() {
    intersection() {
        offset(delta = -SEPT_INSET) handle_2d_ext_front();
        translate([-115, -35]) square([115.0, 80.0]); // Crisp flush front mating face at X = 0
    }
}

// Outer shell 2D with small inset for crisp rectangular-rounded corner bevels
module handle_2d(inset = 0) {
    if (inset <= 0.01) {
        handle_2d_base();
    } else {
        intersection() {
            offset(delta = -inset) handle_2d_ext_front();
            // Keep front mating face crisp at X = 0 (tiny 0.35 mm seam chamfer only)
            translate([-115, -35]) square([115.0 - min(inset, 0.35), 80.0]);
        }
    }
}

// Rectangular Cross-Section with Crisp Rounded Outer Corners (矩形自由角弧度处理型!)
// Flat main face + 3-step quarter-round corner fillet (CORNER_R = 1.6 mm)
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

// Zero-Snap 45-deg Chamfered Box-Tray Alignment Rim (Option A: drops in with ZERO flex force!)
module box_tray_rim(z_base, dir_z) {
    // dir_z = -1 for Own Shell (grows downward from +1.70 to +0.75)
    // dir_z = +1 for Comp Shell (grows upward from -1.70 to -0.75)
    // Inner wall has a 45-deg lead-in bevel at the tip so the septum drops in effortlessly!
    n_s = 3;
    for (i = [0 : n_s - 1]) {
        h_seg = RIM_H / n_s;
        z_seg = dir_z > 0 ? (z_base - 0.04 + i * h_seg) : (z_base + 0.04 - (i + 1) * h_seg);
        // Taper inner edge outward on the last 2 steps (45-deg self-centering lead-in!)
        taper = (i == 0) ? 0.0 : (i == 1 ? 0.25 : 0.55);
        translate([0, 0, z_seg])
            linear_extrude(height = h_seg + 0.04)
                difference() {
                    handle_2d_base();
                    offset(delta = -(RIM_WALL - taper)) handle_2d_ext_front();
                }
    }
}

// ----------------------------------------------------------------------------
// PART 1: Curved Marten Short Tanto Blunt Trainer Blade (L_B = 174 mm, R_ARC = 1050)
//   - Full-width curved parallel body (r_off in [-7.75, +7.75] -> 0.30 mm/side zero-wobble!)
//   - Marten's signature stepped face fuller + curved Bo-Hi groove + crisp Kissaki tip
//   - Two-Zone Anti-Jam Lock Window (5-deg near-vertical upper wall + 0.65 mm 45-deg bed chamfer!)
// ----------------------------------------------------------------------------
module blade_2d_profile() {
    difference() {
        union() {
            // 1. Rear Curved T-Lug Stop Shoulders (s in [0, TANG_L], r_off in [-TANG_W/2, +TANG_W/2])
            polygon(arc_profile_pts([
                [0.0,         -TANG_W/2 + 0.7,  TANG_W/2 - 0.7],
                [0.7,         -TANG_W/2,        TANG_W/2],
                [TANG_L - 0.6,-TANG_W/2,        TANG_W/2],
                [TANG_L,      -TANG_W/2 + 0.6,  TANG_W/2 - 0.6]
            ]));

            // 2. Full-Width Curved Japanese Short Tanto Blade (s from 10 to 174 along R_ARC = 1050!)
            polygon(concat(
                // Upper curved spine (+7.75) from s=10 to s=172.2
                [ for (i = [0 : 28]) arc_pt(10.0 + (162.2) * i / 28, 7.75) ],
                // Safe rounded safety Tanto tip (R ~ 1.4 mm equivalent bevel)
                [ arc_pt(173.6, 7.10), arc_pt(174.0, 6.10), arc_pt(173.4, 4.60) ],
                // Crisp diagonal Tanto Kissaki down to Yokote at s=152, r_off=-7.75
                [ arc_pt(152.0, -7.75) ],
                // Lower curved cutting edge (-7.75) from s=152 back to s=10
                [ for (i = [26 : -1 : 0]) arc_pt(10.0 + (142.0) * i / 26, -7.75) ]
            ));
        }

        // 3. Curved Tang Lock Window (main through-cut, s in [WIN_S0, WIN_S1], r_off in [-3.0, +3.0])
        polygon(arc_strip_pts(WIN_S0, WIN_S1, -WIN_H/2, WIN_H/2, 4));

        // 4. Asymmetric Curved Spine Pull-Out Detent Notch at s_local = DET_BLADE_S (158.0 mm)
        notch_d   = DET_DEPTH;
        ds_tang   = notch_d / tan(30); // ~2.25 mm
        ds_tip    = notch_d / tan(50); // ~1.09 mm
        flat_half = 0.7;
        spine_r   = 7.75;
        polygon([
            arc_pt(DET_BLADE_S - flat_half - ds_tang, spine_r + 0.6),
            arc_pt(DET_BLADE_S - flat_half,           spine_r - notch_d),
            arc_pt(DET_BLADE_S + flat_half,           spine_r - notch_d),
            arc_pt(DET_BLADE_S + flat_half + ds_tip,  spine_r + 0.6)
        ]);

        // 5. Closed-State Retention Dimple on bottom T-lug (s_local = 9.0, r_off = -TANG_W/2)
        cl_s = 9.0;
        cl_d = CL_DET_DEPTH;
        polygon([
            arc_pt(cl_s - cl_d - 0.5, -TANG_W/2 - 0.5),
            arc_pt(cl_s - 0.3,        -TANG_W/2 + cl_d),
            arc_pt(cl_s + 0.3,        -TANG_W/2 + cl_d),
            arc_pt(cl_s + cl_d + 0.5, -TANG_W/2 - 0.5)
        ]);
    }
}

module part_blade_trainer() {
    difference() {
        // Main extruded curved Short Tanto blade (3.0 mm thick)
        translate([0, 0, -B_T/2])
            linear_extrude(height = B_T)
                blade_2d_profile();

        // 1. TWO-ZONE ANTI-JAM LOCK WINDOW BOTTOM CHAMFER (User's exact idea!!):
        //    - Bottom 0.65 mm on the -Z bed-facing side gets a crisp 45-deg lead-in flare!
        //    - Eliminates print-bed elephant's foot & prevents any micro-graze deadlock
        //    - Upper 2.35 mm stays crisp vertical (100% positive open lockup!)
        for (i = [0 : 2]) {
            dz = 0.22;
            grow = 0.65 - i * 0.22;
            translate([0, 0, -B_T/2 - 0.05 + i * dz])
                linear_extrude(height = dz + 0.08)
                    polygon(arc_strip_pts(WIN_S0 - grow * 0.5, WIN_S1 + grow, -(WIN_H/2 + grow*0.3), WIN_H/2 + grow*0.3, 4));
        }

        // 2. Marten Reference Photo Signature Curved Face Fuller Groove (Bo-Hi)
        //    Sweeps along exact Katana arc (r_off = -2.2, s from 28 to 118, 0.42 mm deep each face)
        for (sz = [B_T/2 - 0.42, -B_T/2 - 0.58]) {
            translate([0, 0, sz])
                linear_extrude(height = 1.0)
                    polygon(arc_strip_pts(28.0, 118.0, -3.5, -0.9, 18));
        }

        // 3. Marten Stepped Spine-Side Visual Relief (subtle 0.35 mm step on +Z face outside mouth!)
        //    Gives the exact two-tone stepped Tanto look from Marten's photo while keeping FULL 15.5 mm width!
        translate([0, 0, B_T/2 - 0.35])
            linear_extrude(height = 1.0)
                polygon(concat(
                    [ arc_pt(38.0, 8.2) ],
                    [ for (i = [0 : 14]) arc_pt(44.0 + 78.0 * i / 14, 8.2) ],
                    [ arc_pt(128.0, 4.5) ],
                    [ for (i = [14 : -1 : 0]) arc_pt(44.0 + 78.0 * i / 14, 3.8) ],
                    [ arc_pt(38.0, 8.2) ]
                ));

        // 4. Curved Safe Blunt Edge Bevels (starts at s = 32 -> 6 mm OUTSIDE handle mouth!)
        //    Leaves >= 1.65 mm safe blunt flat edge!
        for (i = [0 : 14]) {
            s_a = 32.0 + (120.0) * i / 15;
            s_b = 32.0 + (120.0) * (i + 1) / 15;
            s_m = (s_a + s_b) / 2;
            seg_l = (s_b - s_a) + 0.8;
            place_on_arc(s_m, -8.1, B_T/2 - 0.65)
                rotate([8.5, 0, 0])
                    translate([-seg_l/2, 0, 0])
                        cube([seg_l, 4.5, 1.8]);
            place_on_arc(s_m, -8.1, -B_T/2 - 0.92)
                rotate([-45, 0, 0])
                    translate([-seg_l/2, 0, 0])
                        cube([seg_l, 1.45, 1.45]);
        }

        // 5. Kissaki Diagonal Tip Bevel (+Z face)
        place_on_arc(151.0, -8.0, B_T/2 - 0.65)
            rotate([0, 0, 30.0])
                rotate([8.5, 0, 0])
                    cube([28.0, 4.6, 1.8]);
    }
}

// ----------------------------------------------------------------------------
// PART 2: Rigid Coil-Spring + Cross-Pin Rocker Lock (NO fragile printed spring!)
//   - Compact 27 mm beefy rigid seesaw (100% unbreakable!)
//   - Pivots on Ø1.75 filament pin at S_PIVOT = -30.0 (bore Ø1.90 mm -> zero slop!)
//   - Driven upward (+15 deg) by Ø1.75 cross-pin at (u=+4.5, v=-0.52) pushed by
//     standard Ø4.0 x 7-8 mm ballpoint-pen coil spring!
// ----------------------------------------------------------------------------
module rocker_rigid_2d() {
    du_t0 = S_TOOTH_0 - S_PIVOT; // +9.5
    du_t1 = S_TOOTH_1 - S_PIVOT; // +15.0
    du_c0 = S_CAM_0   - S_PIVOT; // -10.5
    du_c1 = S_CAM_1   - S_PIVOT; // -3.5

    difference() {
        union() {
            // Beefy pivot hub (Ø3.34 mm clipped to ±1.62 mm Z -> 0.72 mm solid wall around Ø1.90 bore!)
            intersection() {
                circle(d = 3.34);
                square([4.2, 3.24], center = true);
            }

            // Front arm + Lock Tooth (+Z):
            //   - Crisp positive-lock vertical front face up to +0.92 mm (+0.13 mm corner break)
            //   - At +15.0 deg: Tooth Z_max = +4.86 mm (+2.91 mm solid bite into Blade A!)
            //   - Beefy top shoulder over drop-in semicircular cross-pin saddle at (u=+3.5, v=-0.55)
            //     (>= 1.00 mm solid PLA roof above pin, 1.60 mm solid bridge to pivot, zero fragile bottom wall!)
            //   - Stepped neck clears Blade A rear tang cleanly even at +15.0 deg!
            polygon([
                [0.0,         -1.25],
                [SPR_PIN_DU - 1.15, -1.25],
                [SPR_PIN_DU - 1.00, -0.55],
                [SPR_PIN_DU + 1.00, -0.55],
                [SPR_PIN_DU + 1.15, -1.15],
                [du_t0 - 1.2, -0.95],
                [du_t1,       -0.20],
                [du_t1,        0.92],
                [du_t1 - 0.13, 1.05],
                [du_t0 + 0.30, 1.05],
                [du_t0 - 0.10,-0.45],
                [SPR_PIN_DU + 1.00, 0.50],
                [SPR_PIN_DU,        1.35],
                [0.0,          1.20]
            ]);

            // Rear arm + Deepened Unlock Cam (-Z into Companion Channel):
            //   - Peaked nose at u in [-9.0, -7.8], Z = -2.45 mm at theta = 0 deg
            //   - Worst-case Blade B (Z=-2.20) pushes rocker to -1.8 deg -> Tooth drops to +0.74 mm (+0.96 mm gap!)
            polygon([
                [0.0,          0.72],
                [du_c0,        0.48],
                [du_c0,       -1.25],
                [du_c0 + 1.5, -2.45],
                [du_c0 + 2.7, -2.45],
                [du_c1,       -0.95],
                [0.0,         -1.25]
            ]);
        }
        // Main pivot pin bore (Ø1.90 mm)
        circle(d = ROCKER_BORE);
        // Drop-in semicircular cross-pin saddle at (u = +3.5, v = -0.55), Ø1.95 mm
        // Spring pushes Ø1.75 filament cross-pin straight UP into this saddle -> 10x easier assembly & unbreakable!
        translate([SPR_PIN_DU, SPR_PIN_DV])
            circle(d = 1.95);
        translate([SPR_PIN_DU - 0.975, SPR_PIN_DV - 2.0])
            square([1.95, 2.0]);
    }
}

module part_rocker_in_handle(theta = LOCK_ANG) {
    place_on_arc(S_PIVOT, 0, 0)
        rotate([90, 0, 0])
            linear_extrude(height = LOCK_H, center = true)
                rotate(theta)
                    rocker_rigid_2d();
}

// ----------------------------------------------------------------------------
// PART 2B: Spring Plunger Cap (弹簧插销帽 — sits on Ø4.0 mm pen spring!)
//   - Glides smoothly inside Ø4.55 mm pocket in handle_shell_comp
//   - 1.40 mm slim piston head -> >= 3.31 mm compressed spring room (ZERO coil-bind!)
//   - Bottom Ø2.5 mm stem centers the coil spring; top saddle lifts the Ø1.75 cross-pin!
// ----------------------------------------------------------------------------
module part_spring_plunger() {
    difference() {
        union() {
            // Main piston head (Ø4.15 x 1.40 mm)
            cylinder(d = 4.15, h = 1.40, $fn = 36);
            // Bottom centering stem inside Ø4.0 pen spring (Ø2.50 x 2.0 mm, printed upward on bed!)
            translate([0, 0, 1.40 - 0.05])
                cylinder(d1 = 2.55, d2 = 2.15, h = 2.05, $fn = 32);
        }
        // Gentle 0.35 mm pin cradle groove across top (bed face Z = 0)
        translate([-2.5, 0, -0.55])
            rotate([0, 90, 0])
                cylinder(d = 1.95, h = 5.0, $fn = 24);
    }
}

// ----------------------------------------------------------------------------
// PART 3: Central Septum Plate (Z in [-1.7, +1.7], nested inside 45-deg Box Tray!)
// ----------------------------------------------------------------------------
module part_handle_septum() {
    difference() {
        translate([0, 0, Z_SEPT_N])
            linear_extrude(height = T_SEPT)
                septum_2d();

        // 1. Compact Rocker Lock Window (s in [-43.0, -13.6], r_off in [-2.95, +2.95])
        //    MUCH shorter window than v3.1 because no 48 mm printed spring! Septum stays ultra-stiff!
        translate([0, 0, Z_SEPT_N - 0.5])
            linear_extrude(height = T_SEPT + 1.0)
                polygon(arc_strip_pts(-43.0, -13.6, -(LOCK_H/2 + 0.35), LOCK_H/2 + 0.35, 8));

        // 2. Tightened Main Filament Pivot Pin U-Trench at S_PIVOT (-30.0)
        place_on_arc(S_PIVOT, 0, 0)
            translate([-PIN_BORE/2, -PIN_LEN/2 - 0.25, -0.95])
                cube([PIN_BORE, PIN_LEN + 0.5, Z_SEPT_P + 0.95 + 0.5]);

        // 3. Radial Slot for Spring Cross-Pin at SPR_S (-25.5, r_off in [-12.6, -2.5], full Z through-slot)
        //    Allows the Ø1.75 cross-pin to swing freely from -3.5° to +15.0° without touching septum!
        place_on_arc(SPR_S, 0, 0)
            translate([-1.45, -12.6, Z_SEPT_N - 0.5])
                cube([2.90, 10.3, T_SEPT + 1.0]);

        // 4. Coil-Spring Plunger Top Bore at (SPR_S, SPR_R_OFF) = (-25.5, -11.4)
        place_on_arc(SPR_S, SPR_R_OFF, Z_SEPT_N - 0.5)
            cylinder(d = SPR_POCK_D, h = T_SEPT + 1.0);

        // 5. Anti-Clog 3-Stage M2x2x3 Heat-Set Insert Bores (4x Front: 2 Own + 2 Comp)
        for (p = M2_OWN_ARC) {
            xy = arc_pt(p[0], p[1]);
            translate([xy[0], xy[1], Z_SEPT_N - 0.5])
                cylinder(d = M2_INS_CHIM_D, h = T_SEPT + 1.0);
            translate([xy[0], xy[1], Z_SEPT_P - 2.30])
                cylinder(d1 = M2_INS_BOT_D, d2 = M2_INS_TOP_D, h = 1.82);
            translate([xy[0], xy[1], Z_SEPT_P - 0.50])
                cylinder(d = M2_INS_LEAD_D, h = 0.60);
        }
        for (p = M2_COMP_ARC) {
            xy = arc_pt(p[0], p[1]);
            translate([xy[0], xy[1], Z_SEPT_N - 0.5])
                cylinder(d = M2_INS_CHIM_D, h = T_SEPT + 1.0);
            translate([xy[0], xy[1], Z_SEPT_N + 0.48])
                cylinder(d1 = M2_INS_TOP_D, d2 = M2_INS_BOT_D, h = 1.82);
            translate([xy[0], xy[1], Z_SEPT_N - 0.10])
                cylinder(d = M2_INS_LEAD_D, h = 0.60);
        }

        // 6. 8x M1.4x6 Side-Rail Self-Tapping Pilot Holes + 0.45 mm Anti-Jacking Burr Chamfers!
        for (p = M14_OWN_ARC) {
            xy = arc_pt(p[0], p[1]);
            translate([xy[0], xy[1], Z_SEPT_N - 0.5])
                cylinder(d = M14_PILOT_D, h = T_SEPT + 1.0);
            translate([xy[0], xy[1], Z_SEPT_P - 0.45])
                cylinder(d1 = M14_PILOT_D, d2 = M14_PILOT_D + 0.90, h = 0.50);
        }
        for (p = M14_COMP_ARC) {
            xy = arc_pt(p[0], p[1]);
            translate([xy[0], xy[1], Z_SEPT_N - 0.5])
                cylinder(d = M14_PILOT_D, h = T_SEPT + 1.0);
            translate([xy[0], xy[1], Z_SEPT_N - 0.05])
                cylinder(d1 = M14_PILOT_D + 0.90, d2 = M14_PILOT_D, h = 0.50);
        }
    }
}

// ----------------------------------------------------------------------------
// PART 4: Own-Blade Handle Shell (Z in [+1.7, +6.8], printed flat on Z = +6.8)
// ----------------------------------------------------------------------------
module part_handle_shell_own() {
    m2_cone_h  = (M2_HEAD_D  - M2_CLEAR_D)  / 2;
    m14_cone_h = (M14_HEAD_D - M14_CLEAR_D) / 2;

    union() {
        difference() {
            union() {
                // Rectangular-rounded Marten curved shell
                handle_slab_rect_rounded(Z_SEPT_P, Z_OUTER_P, r_top = CORNER_R);

                // Zero-snap 45-deg chamfered box-tray alignment rim (0.95 mm tall, ZERO supports!)
                box_tray_rim(Z_SEPT_P, -1);

                // 2x Front Alignment Lugs (flat on bed at Z in [+5.1, +6.8])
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

                // 2x Tightened Pivot Pin-Clamping Bosses down to Z = +0.85 (captures Ø1.75 pin in 1.80 mm!)
                for (sy = [-1, 1]) {
                    place_on_arc(S_PIVOT, 0, 0)
                        translate([-(PIN_BORE - 0.25)/2,
                                   sy > 0 ? 9.8 : -11.2,
                                   0.85])
                            cube([PIN_BORE - 0.25, 1.4, Z_SEPT_P - 0.85 + 0.2]);
                }
            }

            // 1. Curved Own Blade Channel Cavity (Z in [+1.7, +5.2], exact circular arc!)
            //    1a. Rear T-Lug Curved Track (s in [-95.0, -13.8], r_off in [-9.85, +9.85])
            translate([0, 0, Z_SEPT_P - 0.1])
                linear_extrude(height = T_CHAN + 0.1)
                    polygon(arc_strip_pts(S_OWN_REAR, S_STOP_FWD, -(TANG_W/2 + TOL_SLIDE), TANG_W/2 + TOL_SLIDE, 20));
            //    1b. Front Blade Mouth Curved Neck (s in [-14.8, +2.0], r_off in [-8.05, +8.05])
            translate([0, 0, Z_SEPT_P - 0.1])
                linear_extrude(height = T_CHAN + 0.1)
                    polygon(arc_strip_pts(S_STOP_FWD - 1.0, 2.0, -(B_W/2 + TOL_SLIDE), B_W/2 + TOL_SLIDE, 6));

            // 2. Curved 3-Sided Relief Slit around Closed-State Retention Compliant Beam
            //    Beam s in [-86.0, -68.0], r_off in [-11.3, -9.85] (clear of rear screw at -91.5!)
            translate([0, 0, Z_SEPT_P - 0.5])
                linear_extrude(height = Z_OUTER_P - Z_SEPT_P + 1.0)
                    polygon(arc_strip_pts(-87.3, -68.0, -12.6, -11.3, 8));
            translate([0, 0, Z_SEPT_P - 0.5])
                linear_extrude(height = Z_OUTER_P - Z_SEPT_P + 1.0)
                    polygon(arc_strip_pts(-87.3, -86.0, -12.6, -8.5, 2));
            translate([0, 0, Z_CHAN_P - 0.2])
                linear_extrude(height = T_WALL + 0.7)
                    polygon(arc_strip_pts(-87.3, -68.0, -9.9, -8.5, 8));

            // 3. 2x Front Guard Ear M2x5 Free-Clearance Pockets (Ø2.45 bore + Ø5.50 head)
            for (p = M2_OWN_ARC) {
                xy = arc_pt(p[0], p[1]);
                translate([xy[0], xy[1], Z_SEPT_P - 0.5])
                    cylinder(d = M2_CLEAR_D, h = M2_FLANGE_T + 1.0);
                translate([xy[0], xy[1], Z_SEPT_P + M2_FLANGE_T - m2_cone_h])
                    cylinder(d1 = M2_CLEAR_D, d2 = M2_HEAD_D, h = m2_cone_h + 0.02);
                translate([xy[0], xy[1], Z_SEPT_P + M2_FLANGE_T])
                    cylinder(d = M2_HEAD_D, h = Z_OUTER_P - (Z_SEPT_P + M2_FLANGE_T) + 0.5);
            }

            // 4. 4x Side-Rail M1.4x6 Free-Clearance Pockets (Ø1.90 bore -> ZERO screw-jacking!)
            for (p = M14_OWN_ARC) {
                xy = arc_pt(p[0], p[1]);
                translate([xy[0], xy[1], Z_SEPT_P - 0.5])
                    cylinder(d = M14_CLEAR_D, h = M14_FLANGE_T + 1.0);
                translate([xy[0], xy[1], Z_SEPT_P + M14_FLANGE_T - m14_cone_h])
                    cylinder(d1 = M14_CLEAR_D, d2 = M14_HEAD_D, h = m14_cone_h + 0.02);
                translate([xy[0], xy[1], Z_SEPT_P + M14_FLANGE_T])
                    cylinder(d = M14_HEAD_D, h = Z_OUTER_P - (Z_SEPT_P + M14_FLANGE_T) + 0.5);
            }
        }

        // 5. Closed-State Retention Detent Nub at S_DET_CLOSE (-85.0)
        place_on_arc(S_DET_CLOSE, -(TANG_W/2 + TOL_SLIDE), Z_SEPT_P + 0.3)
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
// PART 5: Companion-Sheath Handle Shell (Z in [-6.8, -1.7], printed flat on Z = -6.8)
//   - Houses the vertical Ø4.55 mm ballpoint-pen coil spring pocket at (SPR_S, SPR_R_OFF)!
//   - NO fragile vertical rear anchor post!
// ----------------------------------------------------------------------------
module part_handle_shell_comp() {
    beam_r0    = B_W/2 + TOL_SLIDE; // +8.05
    beam_t     = 1.80;
    slot_h     = 2.15;
    m2_cone_h  = (M2_HEAD_D  - M2_CLEAR_D)  / 2;
    m14_cone_h = (M14_HEAD_D - M14_CLEAR_D) / 2;

    union() {
        difference() {
            union() {
                // Rectangular-rounded Marten curved shell
                handle_slab_rect_rounded(Z_OUTER_N, Z_SEPT_N, r_bot = CORNER_R);

                // Zero-snap 45-deg chamfered box-tray alignment rim (0.95 mm tall, ZERO supports!)
                box_tray_rim(Z_SEPT_N, +1);
            }

            // 1. Curved Companion Sheath Channel Cavity (Z in [-5.2, -1.7], s in [-80.5, +2.0])
            translate([0, 0, Z_CHAN_N])
                linear_extrude(height = T_CHAN + 0.1)
                    polygon(arc_strip_pts(S_COMP_END, 2.0, -(B_W/2 + TOL_SLIDE), B_W/2 + TOL_SLIDE, 20));

            // 2. Vertical Ballpoint-Pen Coil Spring Pocket at (SPR_S=-25.5, SPR_R_OFF=-11.4)
            //    Floor at Z = -6.0 (0.8 mm solid bottom skin!), bore Ø4.55 mm up through Z = -1.7!
            place_on_arc(SPR_S, SPR_R_OFF, SPR_POCK_Z0)
                cylinder(d = SPR_POCK_D, h = Z_SEPT_N - SPR_POCK_Z0 + 0.5);

            // 3. Curved 3-Sided Relief Slit around Pull-Out Coupling Detent Beam
            //    Anchored at s = -82.0, free end with nub at S_DET_COMP (-64.0)
            translate([0, 0, Z_OUTER_N - 0.5])
                linear_extrude(height = Z_SEPT_N - Z_OUTER_N + 1.0)
                    polygon(arc_strip_pts(-82.0, -60.8, beam_r0 + beam_t, beam_r0 + beam_t + slot_h, 8));
            translate([0, 0, Z_OUTER_N - 0.5])
                linear_extrude(height = Z_SEPT_N - Z_OUTER_N + 1.0)
                    polygon(arc_strip_pts(-62.4, -60.8, beam_r0 - 1.6, beam_r0 + beam_t + slot_h, 2));
            translate([0, 0, Z_OUTER_N - 0.5])
                linear_extrude(height = T_WALL + 0.7)
                    polygon(arc_strip_pts(-82.0, -60.8, beam_r0 - 1.6, beam_r0, 8));
            translate([0, 0, Z_CHAN_N - 0.2])
                linear_extrude(height = T_CHAN + 0.7)
                    polygon(arc_strip_pts(-82.0, -78.5, beam_r0 - 1.6, beam_r0, 3));

            // 4. 2x Front Alignment Sockets on outer shell band (Z in [-6.9, -4.8])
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

            // 5. 2x Front Collar M2x5 Free-Clearance Pockets (Ø2.45 bore + Ø5.50 head)
            for (p = M2_COMP_ARC) {
                xy = arc_pt(p[0], p[1]);
                translate([xy[0], xy[1], Z_SEPT_N - M2_FLANGE_T - 0.5])
                    cylinder(d = M2_CLEAR_D, h = M2_FLANGE_T + 1.0);
                translate([xy[0], xy[1], Z_SEPT_N - M2_FLANGE_T - 0.02])
                    cylinder(d1 = M2_HEAD_D, d2 = M2_CLEAR_D, h = m2_cone_h + 0.02);
                translate([xy[0], xy[1], Z_OUTER_N - 0.5])
                    cylinder(d = M2_HEAD_D, h = (Z_SEPT_N - M2_FLANGE_T) - Z_OUTER_N + 0.5);
            }

            // 6. 4x Side-Rail M1.4x6 Free-Clearance Pockets (Ø1.90 bore -> ZERO screw-jacking!)
            for (p = M14_COMP_ARC) {
                xy = arc_pt(p[0], p[1]);
                translate([xy[0], xy[1], Z_SEPT_N - M14_FLANGE_T - 0.5])
                    cylinder(d = M14_CLEAR_D, h = M14_FLANGE_T + 1.0);
                translate([xy[0], xy[1], Z_SEPT_N - M14_FLANGE_T - 0.02])
                    cylinder(d1 = M14_HEAD_D, d2 = M14_CLEAR_D, h = m14_cone_h + 0.02);
                translate([xy[0], xy[1], Z_OUTER_N - 0.5])
                    cylinder(d = M14_HEAD_D, h = (Z_SEPT_N - M14_FLANGE_T) - Z_OUTER_N + 0.5);
            }
        }

        // 7. Pull-Out Detent Nub protruding into Companion Channel at S_DET_COMP (-64.0)
        nub_d   = DET_DEPTH + 0.20;
        dx_deep = nub_d / tan(50);
        dx_out  = nub_d / tan(30);
        place_on_arc(S_DET_COMP, beam_r0, Z_CHAN_N + 0.3)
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
    translate([L_H + 1.0, 0, Z_OUTER_P])
        rotate([180, 0, 0])
            part_handle_shell_own();
}

module print_handle_septum() {
    translate([L_H + 1.0, 0, -Z_SEPT_N])
        part_handle_septum();
}

module print_handle_shell_comp() {
    translate([L_H + 1.0, 0, -Z_OUTER_N])
        part_handle_shell_comp();
}

module print_rocker_lock() {
    translate([14, 5, 0])
        linear_extrude(height = LOCK_H)
            rocker_rigid_2d();
}

module print_spring_plunger() {
    translate([5, 5, 0])
        part_spring_plunger();
}

// Complete single-knife print plate (6 parts, fits 180x180 mini bed! Print 2 plates!)
module print_plate_1x() {
    translate([1,   12, 0]) print_blade_trainer();
    translate([1,   54, 0]) print_handle_shell_own();
    translate([1,  100, 0]) print_handle_septum();
    translate([1,  146, 0]) print_handle_shell_comp();
    translate([122, 62, 0]) print_rocker_lock();
    translate([122, 86, 0]) print_spring_plunger();
}

// ----------------------------------------------------------------------------
// Curved-Arc Kinematic Assembly Preview
// ----------------------------------------------------------------------------
// Rotates blade cleanly along the circular Katana arc around (0, +R_ARC)!
module place_blade_on_arc(s_rear) {
    translate([0, R_ARC, Z_SEPT_P + T_CHAN/2])
        rotate([0, 0, arc_ang(s_rear)])
            translate([0, -R_ARC, 0])
                part_blade_trainer();
}

module knife_unit(ext = 0, rocker_theta = LOCK_ANG) {
    color("#334155") part_handle_shell_own();
    color("#64748b") part_handle_septum();
    color("#1e293b") part_handle_shell_comp();
    color("#f59e0b") part_rocker_in_handle(rocker_theta);
    color("#cbd5e1") place_blade_on_arc(S_REAR_CL + ext);
}

module assembly_pair(pull_s = 0) {
    ext = min(pull_s, S_TRAVEL);
    theta = (pull_s > S_TRAVEL + 35.0) ? LOCK_ANG : -1.8;
    knife_unit(ext = ext, rocker_theta = theta);
    // Knife B glides along the exact same Katana arc around (0, +R_ARC) and rotates 180 deg around Y!
    translate([0, R_ARC, 0])
        rotate([0, 0, arc_ang(pull_s)])
            translate([0, -R_ARC, 0])
                rotate([0, 180, 0])
                    knife_unit(ext = ext, rocker_theta = theta);
}

if      (PART == "blade_trainer")     print_blade_trainer();
else if (PART == "handle_shell_own")  print_handle_shell_own();
else if (PART == "handle_septum")     print_handle_septum();
else if (PART == "handle_shell_comp") print_handle_shell_comp();
else if (PART == "rocker_lock")       print_rocker_lock();
else if (PART == "spring_plunger")    print_spring_plunger();
else if (PART == "print_plate_1x")    print_plate_1x();
else if (PART == "assembly_closed")   assembly_pair(0);
else if (PART == "assembly_open")     assembly_pair(150);
