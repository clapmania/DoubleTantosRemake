// ============================================================================
// Instant Double Tanto v5.0 — Curved Katana-Arc + "+Y" Side-Rail Straight-Action
// Coil-Spring Latch + M4 Ball Plunger (波珠螺丝) + Ultra-Slim 11.4 mm Handle
// ============================================================================

include <params_v5.scad>;

PART = "assembly_open"; // blade_trainer | handle_shell_own | handle_septum_thin | handle_shell_comp | side_latch | print_plate_1x | assembly_closed | assembly_open

// ----------------------------------------------------------------------------
// Arc-Mapped 2D Polygon Builders
// ----------------------------------------------------------------------------
function arc_strip_pts(s0, s1, r_bot, r_top, n = ARC_SEGS) =
    concat(
        [ for (i = [0 : n]) arc_pt(s0 + (s1 - s0) * i / n, r_top) ],
        [ for (i = [n : -1 : 0]) arc_pt(s0 + (s1 - s0) * i / n, r_bot) ]
    );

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
        // 1. Curved rectangular Tsuka body (r_off in [-15.6, +17.4], slight Kashira flare at rear)
        polygon(arc_profile_pts([
            [  0.0, R_BOT,        R_TOP],
            [-10.0, R_BOT,        R_TOP],
            [-22.0, R_BOT,        R_TOP],
            [-36.0, R_BOT,        R_TOP],
            [-50.0, R_BOT,        R_TOP],
            [-64.0, R_BOT,        R_TOP],
            [-78.0, R_BOT,        R_TOP],
            [-84.0, R_BOT - 0.6,  R_TOP + 0.4],
            [-93.5, R_BOT - 0.6,  R_TOP + 0.4],
            [-96.2, R_BOT + 0.6,  R_TOP - 0.8],
            [-97.6, R_BOT + 2.8,  R_TOP - 3.0],
            [-98.0, R_BOT + 6.0,  R_TOP - 6.0]
        ]));

        // 2. Twin Compact Front Guard Ears (Marten prototype silhouette)
        hull() {
            translate(arc_pt( -4.6,  15.2)) circle(r = 4.6);
            translate(arc_pt( -1.8,  16.4)) circle(r = 1.8);
            translate(arc_pt( -1.5,  11.5)) circle(r = 1.5);
            translate(arc_pt(-11.5,  14.8)) circle(r = 2.6);
        }
        hull() {
            translate(arc_pt( -4.6, -14.2)) circle(r = 4.6);
            translate(arc_pt( -1.8, -14.8)) circle(r = 1.8);
            translate(arc_pt( -1.5, -10.5)) circle(r = 1.5);
            translate(arc_pt(-11.5, -13.0)) circle(r = 2.6);
        }
    }
}

module handle_2d_ext_front() {
    union() {
        handle_2d_base();
        translate([0, R_BOT]) square([4.5, R_TOP - R_BOT]);
    }
}

module septum_2d() {
    intersection() {
        offset(delta = -SEPT_INSET) handle_2d_ext_front();
        translate([-115, -35]) square([115.0, 80.0]);
    }
}

module handle_2d(inset = 0) {
    if (inset <= 0.01) {
        handle_2d_base();
    } else {
        intersection() {
            offset(delta = -inset) handle_2d_ext_front();
            translate([-115, -35]) square([115.0 - min(inset, 0.35), 80.0]);
        }
    }
}

// Crisp Rectangular Cross-Section with 1.6 mm Rounded Outer Corners (exact flush Z!)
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
            h_step = (i == steps - 1) ? dz + 0.02 : (dz + 0.02);
            translate([0, 0, z0 + i * dz])
                linear_extrude(height = h_step)
                    handle_2d(ins);
        }
        translate([0, 0, z0 + r_bot])
            linear_extrude(height = h - r_bot)
                handle_2d(0);
    } else {
        translate([0, 0, z0]) linear_extrude(height = h) handle_2d(0);
    }
}

// Low-Profile Zero-Snap 45-deg Chamfered Box-Tray Rim (captures 1.00 mm separator plate!)
module box_tray_rim(z_base, dir_z) {
    n_s = 2;
    for (i = [0 : n_s - 1]) {
        h_seg = RIM_H / n_s;
        z_seg = dir_z > 0 ? (z_base - 0.04 + i * h_seg) : (z_base + 0.04 - (i + 1) * h_seg);
        taper = (i == 0) ? 0.0 : 0.35;
        translate([0, 0, z_seg])
            linear_extrude(height = h_seg + 0.04)
                difference() {
                    handle_2d_base();
                    offset(delta = -(RIM_WALL - taper)) handle_2d_ext_front();
                }
    }
}

// Helper: 3-stage anti-clog M2x2x3 brass heat-set insert bore (NR-02!)
// dir_z = -1: insert enters from +Z face downward (into handle_shell_comp from Z_SEPT_N)
// dir_z = +1: insert enters from -Z face upward (into handle_shell_own from Z_SEPT_P)
module m2_insert_bore_3stage(xy, z_entry, dir_z) {
    if (dir_z < 0) {
        // Entry at z_entry (e.g., -0.50), going DOWN (-Z) into Comp Shell
        translate([xy[0], xy[1], z_entry - 0.45])
            cylinder(d = M2_INS_LEAD_D, h = 0.55);
        translate([xy[0], xy[1], z_entry - 2.10])
            cylinder(d1 = M2_INS_BOT_D, d2 = M2_INS_TOP_D, h = 1.67);
        translate([xy[0], xy[1], z_entry - 3.30])
            cylinder(d = M2_INS_CHIM_D, h = 1.25);
    } else {
        // Entry at z_entry (e.g., +0.50), going UP (+Z) into Own Shell
        translate([xy[0], xy[1], z_entry - 0.10])
            cylinder(d = M2_INS_LEAD_D, h = 0.55);
        translate([xy[0], xy[1], z_entry + 0.43])
            cylinder(d1 = M2_INS_TOP_D, d2 = M2_INS_BOT_D, h = 1.67);
        translate([xy[0], xy[1], z_entry + 2.05])
            cylinder(d = M2_INS_CHIM_D, h = 1.25);
    }
}

// Helper: Wide M2x5 flat-head screw free-clearance bore + Ø5.50 countersink (NR-01 & NR-03!)
module m2_screw_bore_through(xy, z_outer, z_inner, dir_from_outer) {
    cone_h = 1.20;
    if (dir_from_outer < 0) {
        // Enters from +Z outer (+5.70) down to +0.50
        translate([xy[0], xy[1], z_inner - 0.5])
            cylinder(d = M2_CLEAR_D, h = (z_outer - z_inner) + 1.0);
        // Cylindrical counterbore from +5.70 down to M2_CBORE_Z (+2.65)
        translate([xy[0], xy[1], M2_CBORE_Z])
            cylinder(d = M2_HEAD_D, h = (z_outer - M2_CBORE_Z) + 0.5);
        // 45-deg flat-head seat cone from +2.65 down to +1.45 (leaves 0.95 mm bearing shelf!)
        translate([xy[0], xy[1], M2_CBORE_Z - cone_h])
            cylinder(d1 = M2_CLEAR_D, d2 = M2_HEAD_D, h = cone_h + 0.02);
    } else {
        // Enters from -Z outer (-5.70) up to -0.50
        translate([xy[0], xy[1], z_outer - 0.5])
            cylinder(d = M2_CLEAR_D, h = (z_inner - z_outer) + 1.0);
        translate([xy[0], xy[1], z_outer - 0.5])
            cylinder(d = M2_HEAD_D, h = (-M2_CBORE_Z - z_outer) + 0.5);
        translate([xy[0], xy[1], -M2_CBORE_Z - 0.02])
            cylinder(d1 = M2_HEAD_D, d2 = M2_CLEAR_D, h = cone_h + 0.02);
    }
}

// Helper: Chunky chamfered press-fit alignment dowel (unbreakable aspect ratio 0.68!)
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

// ----------------------------------------------------------------------------
// PART 1: Curved Marten Short Tanto Blunt Trainer Blade (L_B = 174 mm, R_ARC = 1050)
//   - Full-width curved body (r_off in [-7.75, +7.75] -> 0.30 mm/side zero-wobble!)
//   - Dual rear stop lugs (-Y and +Y behind notch) -> zero twisting on hard draw!
//   - +Y Spine Pure Vertical Lock Notch (s_local in [6.5, 13.5], floor +5.25 -> 2.50 mm deep!)
//   - -Y Bottom-Edge Smooth Asymmetric M4 Ball-Plunger Detent Notch at s_local = 146.0 mm!
// ----------------------------------------------------------------------------
module blade_2d_profile() {
    difference() {
        union() {
            // 1. -Y Bottom Rear Stop Lug (s in [0, TANG_BOT_L], r_off down to -9.50)
            polygon(arc_profile_pts([
                [0.0,               TANG_BOT_R + 0.6,  0.0],
                [0.6,               TANG_BOT_R,        0.0],
                [TANG_BOT_L - 0.5,  TANG_BOT_R,        0.0],
                [TANG_BOT_L,        TANG_BOT_R + 0.5,  0.0]
            ]));

            // 2. +Y Top Rear Stop Lug (s in [0, TANG_TOP_L], r_off up to +9.20, BEHIND lock notch!)
            polygon(arc_profile_pts([
                [0.0,               0.0,  TANG_TOP_R - 0.6],
                [0.6,               0.0,  TANG_TOP_R],
                [TANG_TOP_L - 0.4,  0.0,  TANG_TOP_R],
                [TANG_TOP_L,        0.0,  TANG_TOP_R - 0.4]
            ]));

            // 3. Full-Width Curved Japanese Short Tanto Blade (s from 0 to 174 along R_ARC = 1050!)
            polygon(concat(
                // Upper curved spine (+7.75) all the way from s=0 to s=172.2!
                [ for (i = [0 : 28]) arc_pt(172.2 * i / 28, 7.75) ],
                // Safe rounded safety Tanto tip (R ~ 1.4 mm)
                [ arc_pt(173.6, 7.10), arc_pt(174.0, 6.10), arc_pt(173.4, 4.60) ],
                // Crisp diagonal Tanto Kissaki down to Yokote at s=152.0, r_off=-7.75
                [ arc_pt(152.0, -7.75) ],
                // Lower curved cutting edge (-7.75) from s=152 back to s=0
                [ for (i = [26 : -1 : 0]) arc_pt(152.0 * i / 26, -7.75) ]
            ));
        }

        // 4. +Y Spine Pure Vertical Lock Notch (s_local in [6.5, 13.5], r_off in [5.25, +8.5])
        //    Clean vertical walls + tiny 0.35 mm top corner break for effortless snap-in!
        polygon(concat(
            [ arc_pt(NOTCH_S0 - 0.35, 8.20),
              arc_pt(NOTCH_S0,        7.40),
              arc_pt(NOTCH_S0,        NOTCH_FLOOR_R),
              arc_pt(NOTCH_S1,        NOTCH_FLOOR_R),
              arc_pt(NOTCH_S1,        7.40),
              arc_pt(NOTCH_S1 + 0.35, 8.20) ]
        ));

        // 5. -Y Bottom-Edge Smooth Asymmetric M4 Ball-Plunger Detent Notch at s_local = 146.0 mm
        //    25-deg smooth pull-out ramp (tang side) + 45-deg push-in ramp (tip side)!
        d_b    = BALL_DEPTH;
        ds_out = d_b / tan(25); // ~2.14 mm smooth pull-out slope!
        ds_in  = d_b / tan(45); // ~1.00 mm crisp snap-in slope
        f_h    = 0.55;
        edge_r = -7.75;
        polygon([
            arc_pt(BALL_BLADE_S - f_h - ds_out, edge_r - 0.5),
            arc_pt(BALL_BLADE_S - f_h,          edge_r + d_b),
            arc_pt(BALL_BLADE_S + f_h,          edge_r + d_b),
            arc_pt(BALL_BLADE_S + f_h + ds_in,  edge_r - 0.5)
        ]);
    }
}

module part_blade_trainer() {
    difference() {
        translate([0, 0, -B_T/2])
            linear_extrude(height = B_T)
                blade_2d_profile();

        // 1. Marten Reference Signature Curved Face Fuller Groove (Bo-Hi)
        for (sz = [B_T/2 - 0.42, -B_T/2 - 0.58]) {
            translate([0, 0, sz])
                linear_extrude(height = 1.0)
                    polygon(arc_strip_pts(28.0, 120.0, -3.4, -0.8, 18));
        }

        // 2. Marten Stepped Spine-Side Visual Relief (+Z face, outside handle mouth!)
        translate([0, 0, B_T/2 - 0.35])
            linear_extrude(height = 1.0)
                polygon(concat(
                    [ arc_pt(38.0, 8.2) ],
                    [ for (i = [0 : 14]) arc_pt(44.0 + 78.0 * i / 14, 8.2) ],
                    [ arc_pt(128.0, 4.5) ],
                    [ for (i = [14 : -1 : 0]) arc_pt(44.0 + 78.0 * i / 14, 3.8) ],
                    [ arc_pt(38.0, 8.2) ]
                ));

        // 3. Curved Safe Blunt Edge Bevels (starts at s=32, pauses softly past s=140 so ball notch stays 100% full 3.0 mm wide!)
        for (i = [0 : 12]) {
            s_a = 32.0 + (108.0) * i / 13;
            s_b = 32.0 + (108.0) * (i + 1) / 13;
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

        // 4. Kissaki Diagonal Tip Bevel (+Z face)
        place_on_arc(151.0, -8.0, B_T/2 - 0.65)
            rotate([0, 0, 30.0])
                rotate([8.5, 0, 0])
                    cube([28.0, 4.6, 1.8]);
    }
}

// ----------------------------------------------------------------------------
// PART 2: One-Piece Rigid "+Y" Straight-Action Latch (side_latch.stl)
//   - ZERO pivot pin! ZERO overhangs! Prints 100% flat on its -Z face!
//   - Driven radially downward (-Y) by standard Ø4.0 x 8-9 mm ballpoint-pen spring
//   - +Z Lock Tooth: r_off = +5.55 (2.20 mm pure vertical shear bite into Blade A!)
//   - -Z Unlock Trigger Fin: r_off = +4.85 (0.70 mm DEEPER -> +0.70 mm air gap when Blade B enters!)
// ----------------------------------------------------------------------------
module latch_tooth_2d() {
    // s-relative to S_LATCH (-16.0), y = r_off
    union() {
        // Main vertical shear lock tooth (width 6.20 mm, r_off in [+5.55, +9.60])
        translate([-LATCH_W/2, LATCH_TOOTH_R])
            square([LATCH_W, LATCH_TOP_R - LATCH_TOOTH_R]);
        // Retention stop wings at top (r_off in [8.85, 9.60], width 8.40 mm -> rests on shell shelf!)
        translate([-LATCH_WING_W/2, LATCH_WING_R0])
            square([LATCH_WING_W, LATCH_WING_R1 - LATCH_WING_R0]);
        // Center bridge between wings down to spring seat (+8.80)
        translate([-LATCH_W/2, LATCH_TOP_R - 0.1])
            square([LATCH_W, 0.15]);
    }
}

module latch_fin_2d() {
    // -Z half: wider double-ramped trigger fin (26-deg smooth ramps on both ends!)
    // Spans u in [-8.5, +8.5], r_off from +4.85 up to +8.85 -> 100% encloses latch_tooth_2d()!
    union() {
        polygon([
            [-(LATCH_FIN_FLAT/2 + LATCH_RAMP_L), 8.05],
            [-(LATCH_FIN_FLAT/2),                LATCH_FIN_R],
            [ (LATCH_FIN_FLAT/2),                LATCH_FIN_R],
            [ (LATCH_FIN_FLAT/2 + LATCH_RAMP_L), 8.05],
            [ (LATCH_FIN_FLAT/2 + LATCH_RAMP_L), 8.80],
            [-(LATCH_FIN_FLAT/2 + LATCH_RAMP_L), 8.80]
        ]);
        latch_tooth_2d();
    }
}

module part_side_latch_local() {
    // Local coordinates: X = u (tangent along arc), Y = r_off, Z = handle Z
    // 100% monotonic footprint from Z = -3.65 to +3.65 -> ZERO OVERHANGS when printed on -Z face!
    union() {
        // -Z Unlock Trigger Fin (Z in [-3.65, -0.65], 3.00 mm thick)
        translate([0, 0, -LATCH_Z_HALF])
            linear_extrude(height = LATCH_Z_HALF - 0.65)
                latch_fin_2d();
        // Center Bridge + +Z Vertical Lock Tooth (Z in [-0.65, +3.65], 4.30 mm thick)
        // Monolithic solid connection — zero stress concentration!
        translate([0, 0, -0.68])
            linear_extrude(height = LATCH_Z_HALF + 0.68)
                latch_tooth_2d();
    }
}

module part_side_latch_in_handle(dy_lift = 0) {
    place_on_arc(S_LATCH, 0, 0)
        translate([0, dy_lift, 0])
            part_side_latch_local();
}

// ----------------------------------------------------------------------------
// PART 3: Ultra-Thin 1.00 mm Flat Anti-Scratch Center Separator (Z in [-0.50, +0.50])
//   - 5 x 0.20 mm solid layers, ZERO supports, drops into 45° box-tray rim!
// ----------------------------------------------------------------------------
module part_handle_septum_thin() {
    difference() {
        translate([0, 0, Z_SEPT_N])
            linear_extrude(height = T_SEPT)
                septum_2d();

        // 1. +Y Side-Latch Through-Window (s in [-20.7, -11.3], r_off in [+5.20, +16.0])
        //    Clears both latch bridge (+5.55..+9.60) and Ø4.0 coil spring (+8.8..+15.8)!
        place_on_arc(S_LATCH, 0, Z_SEPT_N - 0.5)
            linear_extrude(height = T_SEPT + 1.0)
                union() {
                    translate([-3.65, 5.20]) square([7.30, 8.0]);
                    translate([-4.65, 8.40]) square([9.30, 4.7]);
                    translate([-SPR_CHIM_W/2, 8.50]) square([SPR_CHIM_W, SPR_CEIL_R - 8.30]);
                }

        // 2. 6x Free-Clearance M2 Through-Holes (Ø2.45 mm)
        for (p = concat(M2_FROM_OWN_ARC, M2_FROM_COMP_ARC)) {
            xy = arc_pt(p[0], p[1]);
            translate([xy[0], xy[1], Z_SEPT_N - 0.5])
                cylinder(d = M2_CLEAR_D, h = T_SEPT + 1.0);
        }

        // 3. 4x Alignment Dowel Pass-Through Holes (Ø3.45 mm)
        for (p = concat(DOWEL_FROM_OWN_ARC, DOWEL_FROM_COMP_ARC)) {
            xy = arc_pt(p[0], p[1]);
            translate([xy[0], xy[1], Z_SEPT_N - 0.5])
                cylinder(d = DOWEL_SOCK_D, h = T_SEPT + 1.0);
        }
    }
}

// ----------------------------------------------------------------------------
// PART 4: Own-Blade Handle Shell (+Z in [+0.50, +5.70], printed flat on Z = +5.70)
// ----------------------------------------------------------------------------
module part_handle_shell_own() {
    difference() {
        union() {
            handle_slab_rect_rounded(Z_SEPT_P, Z_OUTER_P, r_top = CORNER_R);
            box_tray_rim(Z_SEPT_P, -1);

            // 2x Front Alignment Lugs (flat on bed at Z in [+4.1, +5.7])
            for (ay = [ALIGN_Y_TOP, ALIGN_Y_BOT]) {
                translate([0, ay, Z_OUTER_P - 1.6])
                    linear_extrude(height = 1.6)
                        polygon([
                            [-0.5, -1.5],
                            [ 2.5, -1.0],
                            [ 2.5,  1.0],
                            [-0.5,  1.5]
                        ]);
            }

            // 2x Sturdy Chamfered Pre-Snap Alignment Dowels (pointing -Z into Comp Shell!)
            for (p = DOWEL_FROM_OWN_ARC) {
                alignment_dowel(arc_pt(p[0], p[1]), Z_SEPT_P, -1);
            }
        }

        // 1. Curved Blade A Channel Cavity (Z in [+0.50, +3.90], exact circular arc!)
        //    1a. Main full-width mouth track (s in [-95.0, +2.0], r_off in [-8.05, +8.05])
        translate([0, 0, Z_SEPT_P - 0.1])
            linear_extrude(height = T_CHAN + 0.1)
                polygon(arc_strip_pts(S_OWN_REAR, 2.0, -(B_W/2 + TOL_SLIDE + 0.05), B_W/2 + TOL_SLIDE + 0.05, 22));
        //    1b. -Y Rear Stop Lug Curved Track (s in [-95.0, -13.8], r_off down to -9.75)
        translate([0, 0, Z_SEPT_P - 0.1])
            linear_extrude(height = T_CHAN + 0.1)
                polygon(arc_strip_pts(S_OWN_REAR, S_STOP_BOT, TANG_BOT_R - TOL_SLIDE, 0.0, 18));
        //    1c. +Y Rear Stop Lug Curved Track (s in [-95.0, -20.3], r_off up to +9.45 — behind latch!)
        translate([0, 0, Z_SEPT_P - 0.1])
            linear_extrude(height = T_CHAN + 0.1)
                polygon(arc_strip_pts(S_OWN_REAR, S_STOP_TOP, 0.0, TANG_TOP_R + TOL_SLIDE, 16));

        // 2. +Y Side-Latch Guide Pocket + Retention Wing Track + Coil-Spring Half-Chimney
        place_on_arc(S_LATCH, 0, Z_SEPT_P - 0.1)
            union() {
                // Main tooth guide slot (width 6.90 mm -> 0.35 mm/side crisp slide, r_off up to +12.80)
                translate([-3.45, 7.60, 0])
                    cube([6.90, 5.20, T_CHAN + 0.1]);
                // Upper retention-wing travel bay (r_off from +8.80 shelf up to +12.90 -> +0.40 mm headroom at dy=+2.90!)
                translate([-4.55, 8.80, 0])
                    cube([9.10, 4.10, T_CHAN + 0.1]);
                // Coil-spring half-chimney (4.70 mm wide x 2.35 mm deep -> combines with Comp Shell into 4.7x4.7 mm chimney!)
                translate([-SPR_CHIM_W/2, 8.50, 0])
                    cube([SPR_CHIM_W, SPR_CEIL_R - 8.50, 2.35 + 0.1]);
            }

        // 3. 3x M2x5 Through-Screw Counterbores (entering from +Z outer!)
        for (p = M2_FROM_OWN_ARC) {
            m2_screw_bore_through(arc_pt(p[0], p[1]), Z_OUTER_P, Z_SEPT_P, -1);
        }

        // 4. 3x M2x2x3 3-Stage Anti-Clog Heat-Set Insert Bores (receiving screws from -Z Comp Shell!)
        for (p = M2_FROM_COMP_ARC) {
            m2_insert_bore_3stage(arc_pt(p[0], p[1]), Z_SEPT_P, +1);
        }

        // 5. 2x Alignment Dowel Sockets (receiving dowels from -Z Comp Shell!)
        for (p = DOWEL_FROM_COMP_ARC) {
            xy = arc_pt(p[0], p[1]);
            translate([xy[0], xy[1], Z_SEPT_P - 0.1])
                cylinder(d = DOWEL_SOCK_D, h = 1.50);
        }
    }
}

// ----------------------------------------------------------------------------
// PART 5: Companion-Sheath Handle Shell (-Z in [-5.70, -0.50], printed flat on Z = -5.70)
//   - Houses Blade B curved sheath channel + -Z latch ramp bay + coil-spring half-chimney
//   - Features radial M4x5/6 mm Ball Plunger threaded pilot bore at s = -52.0 (-Y rail)!
// ----------------------------------------------------------------------------
module part_handle_shell_comp() {
    difference() {
        union() {
            handle_slab_rect_rounded(Z_OUTER_N, Z_SEPT_N, r_bot = CORNER_R);
            box_tray_rim(Z_SEPT_N, +1);

            // 2x Sturdy Chamfered Pre-Snap Alignment Dowels (pointing +Z into Own Shell!)
            for (p = DOWEL_FROM_COMP_ARC) {
                alignment_dowel(arc_pt(p[0], p[1]), Z_SEPT_N, +1);
            }
        }

        // 1. Curved Blade B Companion Sheath Channel (s in [-80.5, +2.0], r_off in [-8.05, +8.05])
        translate([0, 0, Z_CHAN_N])
            linear_extrude(height = T_CHAN + 0.1)
                polygon(arc_strip_pts(S_COMP_END, 2.0, -(B_W/2 + TOL_SLIDE + 0.05), B_W/2 + TOL_SLIDE + 0.05, 20));

        // 2. +Y Side-Latch -Z Ramp Bay + Retention Wing Bay + Coil-Spring Half-Chimney
        place_on_arc(S_LATCH, 0, Z_CHAN_N)
            union() {
                // Full-width -Z ramp clearance bay (s in [-25.0, -7.0], r_off from +7.60 up to +12.00 -> clears ramps at dy=+2.90!)
                translate([-(LATCH_FIN_FLAT/2 + LATCH_RAMP_L + 0.45), 7.60, 0])
                    cube([LATCH_FIN_FLAT + 2*LATCH_RAMP_L + 0.90, 4.40, T_CHAN + 0.1]);
                // Upper retention-wing travel bay (r_off from +8.80 shelf up to +12.90)
                translate([-4.55, 8.80, 0])
                    cube([9.10, 4.10, T_CHAN + 0.1]);
                // Coil-spring half-chimney (aligned flush to Z_SEPT_N = -0.50 down to -2.85 -> 2.35 mm deep!)
                translate([-SPR_CHIM_W/2, 8.50, T_CHAN - 2.35])
                    cube([SPR_CHIM_W, SPR_CEIL_R - 8.50, 2.35 + 0.1]);
            }

        // 3. Radial M4x5/6 mm Stainless Ball Plunger (波珠螺丝) Bore in -Y Bottom Rail at S_BALL (-52.0)!
        //    7.55 mm deep solid rail -> rock-solid self-tapping M4 threads, 100% flush exterior!
        place_on_arc(S_BALL, 0, Z_BLADE_B)
            union() {
                // Main M4 self-tapping pilot bore (Ø3.55 mm, teardrop-free clean horizontal cylinder)
                translate([0, R_BOT - 1.0, 0])
                    rotate([-90, 0, 0])
                        cylinder(d = BALL_BORE_D, h = (abs(R_BOT) - 7.5) + 1.5);
                // Exterior lead-in chamfer for easy thread start
                translate([0, R_BOT - 0.5, 0])
                    rotate([-90, 0, 0])
                        cylinder(d1 = 4.6, d2 = BALL_BORE_D, h = 1.2);
            }

        // 4. 2x Front Alignment Sockets (receiving Knife B's front lugs!)
        for (ay = [ALIGN_Y_TOP, ALIGN_Y_BOT]) {
            translate([0, ay, Z_OUTER_N - 0.1])
                linear_extrude(height = 1.95)
                    polygon([
                        [ 0.5, -1.85],
                        [-2.9, -1.35],
                        [-2.9,  1.35],
                        [ 0.5,  1.85]
                    ]);
        }

        // 5. 3x M2x5 Through-Screw Counterbores (entering from -Z outer!)
        for (p = M2_FROM_COMP_ARC) {
            m2_screw_bore_through(arc_pt(p[0], p[1]), Z_OUTER_N, Z_SEPT_N, +1);
        }

        // 6. 3x M2x2x3 3-Stage Anti-Clog Heat-Set Insert Bores (receiving screws from +Z Own Shell!)
        for (p = M2_FROM_OWN_ARC) {
            m2_insert_bore_3stage(arc_pt(p[0], p[1]), Z_SEPT_N, -1);
        }

        // 7. 2x Alignment Dowel Sockets (receiving dowels from +Z Own Shell!)
        for (p = DOWEL_FROM_OWN_ARC) {
            xy = arc_pt(p[0], p[1]);
            translate([xy[0], xy[1], Z_SEPT_N - 1.40])
                cylinder(d = DOWEL_SOCK_D, h = 1.50);
        }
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

module print_handle_septum_thin() {
    translate([L_H + 1.0, 0, -Z_SEPT_N])
        part_handle_septum_thin();
}

module print_handle_shell_comp() {
    translate([L_H + 1.0, 0, -Z_OUTER_N])
        part_handle_shell_comp();
}

module print_side_latch() {
    // Laid 100% flat on its -Z face (Z = -3.65 -> bed Z = 0), ZERO overhangs!
    translate([10, 0, LATCH_Z_HALF])
        part_side_latch_local();
}

// Complete single-knife print plate (ONLY 5 parts! Fits 180x180 mini bed! Print 2 plates!)
module print_plate_1x() {
    translate([1,   12, 0]) print_blade_trainer();
    translate([1,   54, 0]) print_handle_shell_own();
    translate([1,  100, 0]) print_handle_septum_thin();
    translate([1,  144, 0]) print_handle_shell_comp();
    translate([124, 62, 0]) print_side_latch();
}

// ----------------------------------------------------------------------------
// Curved-Arc Kinematic Assembly Preview
// ----------------------------------------------------------------------------
module place_blade_on_arc(s_rear) {
    translate([0, R_ARC, Z_BLADE_A])
        rotate([0, 0, arc_ang(s_rear)])
            translate([0, -R_ARC, 0])
                part_blade_trainer();
}

module knife_unit(ext = 0, latch_dy = 0) {
    color("#334155") part_handle_shell_own();
    color("#94a3b8") part_handle_septum_thin();
    color("#1e293b") part_handle_shell_comp();
    color("#f97316") part_side_latch_in_handle(latch_dy);
    color("#cbd5e1") place_blade_on_arc(S_REAR_CL + ext);
}

module assembly_pair(pull_s = 0) {
    ext = min(pull_s, S_TRAVEL);
    dy = (pull_s > 132.0) ? 0.0 : 2.90;
    knife_unit(ext = ext, latch_dy = dy);
    translate([0, R_ARC, 0])
        rotate([0, 0, arc_ang(pull_s)])
            translate([0, -R_ARC, 0])
                rotate([0, 180, 0])
                    knife_unit(ext = ext, latch_dy = dy);
}

if      (PART == "blade_trainer")      print_blade_trainer();
else if (PART == "handle_shell_own")   print_handle_shell_own();
else if (PART == "handle_septum_thin") print_handle_septum_thin();
else if (PART == "handle_shell_comp")  print_handle_shell_comp();
else if (PART == "side_latch")         print_side_latch();
else if (PART == "print_plate_1x")     print_plate_1x();
else if (PART == "assembly_closed")    assembly_pair(0);
else if (PART == "assembly_open")      assembly_pair(150);
