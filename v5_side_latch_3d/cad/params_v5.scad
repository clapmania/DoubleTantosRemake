// ============================================================================
// Instant Double Tanto v5.0 — Curved Katana-Arc + "+Y" Side-Rail Straight-Action
// Coil-Spring Latch + M4 Ball Plunger (波珠螺丝) + Ultra-Slim 11.4 mm Handle
// (Standalone new version in v5_side_latch_3d/ — does NOT overwrite v3.1 or v4.0!)
//
// Core Mechanical Upgrades:
//   1. NO Seesaw Rocker, NO Pivot Pin, NO M1.4 Self-Tapping Screws!
//      - Rigid one-piece "+Y" Straight-Action Latch (side_latch.stl) slides
//        purely radially (+Y/-Y) driven by a standard Ø4.0 x 8-9 mm ballpoint-pen
//        coil spring seated in the +Y top rail!
//      - 1:1 direct push unlock: Blade B's full-height +Y Katana spine lifts the
//        entire rigid latch +2.90 mm (+0.70 mm guaranteed air gap above Blade A!)
//        60.5 mm BEFORE rear stop — physically impossible to jam!
//      - Locked state: 2.20 mm pure vertical shear bite directly into Blade A's
//        +Y spine notch (zero angle slop, zero PLA creep!).
//   2. Ultra-Slim 11.4 mm Curved Handle (2.2 mm thinner than v4.0!):
//      - 1.00 mm flat anti-scratch separator sheet (handle_septum_thin.stl)
//      - 3.40 mm curved channels + 1.80 mm stiff outer walls (R1.6 rounded rect)
//      - 4x sturdy Ø3.2 mm chamfered press-fit alignment dowels + 45° box-tray rim
//        (hands-free pre-snap alignment with ZERO fragile Z-clips!)
//      - 6x M2x5 flat-head screws threading through all 3 layers directly into
//        6x M2x2x3 brass heat-set inserts (3-stage anti-clog bores in the thick
//        5.2 mm shell rails — zero insert clogging, zero screw-jacking!).
//   3. Standard M4x5/6 mm Stainless Ball Plunger (波珠螺丝):
//      - Threads radially into the 7.55 mm thick -Y bottom rail of handle_shell_comp
//        (100% flush, externally hex-adjustable draw tension, zero wear!).
//   4. True Circular-Arc Katana Curvature (R_ARC = 1050 mm, 180° Y-Invariant):
//      - Knife A & Knife B remain 100% IDENTICAL; closed baton = 196 mm smooth arc;
//        deployed blade = 148 mm exposed curved Marten Short Tanto!
// ============================================================================

$fn = 48;

// --- Circular-Arc Katana Curvature (Sori) ---
R_ARC       = 1050.0; // Constant radius centered at (0, +R_ARC) -> 100% 180° Y-invariant!
ARC_SEGS    = 24;

// --- Printer Tolerances ---
TOL_SLIDE   = 0.25;   // Precision curved channel fit (0.30 mm/side at mouth)
TOL_FIT     = 0.20;

// --- Ultra-Slim 11.4 mm Rectangular-Rounded Handle ---
L_H         = 98.0;   // Arc length of handle (closed curved baton = 196 mm)
R_BOT       = -15.6;  // -Y lower grip edge (houses M4 ball plunger & M2 screws)
R_TOP       =  17.4;  // +Y upper grip edge (houses +Y straight latch & pen spring!)
T_SEPT      = 1.00;   // Ultra-thin 1.00 mm flat anti-scratch center plate (5 x 0.20 mm layers)
T_CHAN      = 3.40;   // Curved blade track depth (3.00 mm blade -> 0.20 mm/side Z fit)
T_WALL      = 1.80;   // Rigid 1.80 mm outer shell wall (9 x 0.20 mm solid layers!)
H_T         = T_SEPT + 2*T_CHAN + 2*T_WALL; // 11.40 mm ultra-slim!
CORNER_R    = 1.6;    // Crisp Marten rectangular cross-section with 1.6 mm rounded outer corners

// Zero-Snap 45-deg Chamfered Box-Tray Rim (captures 1.00 mm center separator)
RIM_WALL    = 1.25;
RIM_TOL     = 0.25;
SEPT_INSET  = RIM_WALL + RIM_TOL; // 1.50 mm
RIM_H       = 0.42;   // Leaves 0.16 mm center Z gap between Own & Comp rims -> zero seam clash!

// Z-layer boundaries
Z_SEPT_P    =  T_SEPT / 2;              // +0.50
Z_SEPT_N    = -T_SEPT / 2;              // -0.50
Z_CHAN_P    =  Z_SEPT_P + T_CHAN;       // +3.90
Z_CHAN_N    =  Z_SEPT_N - T_CHAN;       // -3.90
Z_OUTER_P   =  Z_CHAN_P + T_WALL;       // +5.70
Z_OUTER_N   =  Z_CHAN_N - T_WALL;       // -5.70
Z_BLADE_A   =  Z_SEPT_P + T_CHAN / 2;   // +2.20
Z_BLADE_B   =  Z_SEPT_N - T_CHAN / 2;   // -2.20

// --- Curved Full-Width Marten Short Tanto Blade (148 mm Exposed = 1.51x Handle!) ---
L_B         = 174.0;  // Total arc length (fits 180x180 mini print bed!)
B_W         = 15.5;   // Full-width curved blade body (r_off in [-7.75, +7.75] -> 0.30 mm/side fit!)
B_T         = 3.00;   // Blade thickness
TANG_BOT_L  = 12.0;   // -Y rear stop lug arc length (s_local in [0, 12.0])
TANG_BOT_R  = -9.50;  // -Y rear stop lug radial extent (channel at -9.75)
TANG_TOP_L  = 5.5;    // +Y rear stop lug arc length (s_local in [0, 5.5], behind lock notch!)
TANG_TOP_R  =  9.20;  // +Y rear stop lug radial extent (channel at +9.45)

// --- Arc-Length Kinematic Stroke & Dual Hard Stops ---
S_OWN_REAR  = -95.0;  // Rear wall of own curved channel (3.0 mm solid rear cap!)
S_REAR_CL   = -94.0;  // Blade A rear tang arc position when closed
S_TRAVEL    = 68.0;   // Curved sliding extension stroke!
S_REAR_OP   = S_REAR_CL + S_TRAVEL;         // -26.0 mm (26 mm full-width rail support!)
S_TIP_CL    = S_REAR_CL + L_B;              // +80.0 mm
S_TIP_OP    = S_REAR_OP + L_B;              // +148.0 mm (148 mm exposed!)
S_STOP_BOT  = S_REAR_OP + TANG_BOT_L + 0.2; // -13.8 mm (-Y hard forward stop)
S_STOP_TOP  = S_REAR_OP + TANG_TOP_L + 0.2; // -20.3 mm (+Y hard forward stop)
S_COMP_END  = -(S_TIP_CL + 0.5);            // -80.5 mm (companion sheath end stop)

// --- "+Y" Side-Rail Straight-Action Coil-Spring Latch (NO Rocker, NO Pivot Pin!) ---
S_LATCH       = -16.0; // Latch center arc position
NOTCH_S0      = 6.5;   // Blade A +Y spine lock notch start (handle s = -19.5 when open)
NOTCH_S1      = 13.5;  // Blade A +Y spine lock notch end   (handle s = -12.5 when open -> 7.0 mm wide!)
NOTCH_FLOOR_R = 5.25;  // 2.50 mm deep pure vertical notch in +7.75 spine (13.0 mm solid blade below!)

LATCH_W       = 6.20;  // Latch tooth width in s (0.40 mm/side easy drop-in inside 7.0 mm notch!)
LATCH_Z_HALF  = 3.65;  // Latch Z span [-3.65, +3.65] (0.25 mm/side clearance in ±3.90 channels!)
LATCH_TOOTH_R = 5.55;  // +Z lock tooth bottom when locked (2.20 mm vertical bite, 0.30 mm clear of floor!)
LATCH_FIN_R   = 4.85;  // -Z unlock trigger fin bottom when locked (0.70 mm DEEPER -> +0.70 mm unlock air gap!)
LATCH_TOP_R   = 8.80;  // Flat coil-spring contact seat (when locked)
LATCH_WING_R0 = 8.85;  // Retention stop wings (rest on shell guide shelf at +8.80 -> never falls out!)
LATCH_WING_R1 = 9.60;
LATCH_WING_W  = 8.40;  // Wing span s in [-20.2, -11.8]
LATCH_FIN_FLAT= 4.00;  // -Z trigger flat shoe length (s in [-18.0, -14.0])
LATCH_RAMP_L  = 6.50;  // Smooth ~26 deg front & rear ramps (fin spans s in [-24.5, -7.5])

// Standard Ø4.0 x 8-9 mm Ballpoint-Pen Coil Spring in +Y Top Rail Chimney
SPR_CHIM_W    = 4.70;  // 4.70 x 4.70 mm square-rounded chimney formed by Own+Comp shells (zero overhang!)
SPR_CEIL_R    = 15.80; // Spring roof (1.60 mm solid outer top wall to +17.40!)
// Locked spring length = 15.80 - 8.80 = 7.00 mm; Max compressed (dy=+2.90) = 4.10 mm (ZERO coil-bind!)

// --- Standard M4 x 5/6 mm Stainless Ball Plunger (波珠螺丝) in -Y Bottom Rail ---
S_BALL        = -52.0; // Lands on Blade B s_local = 146.0 mm (6 mm behind Yokote, 100% full width!)
BALL_BLADE_S  = L_B - (S_TIP_CL + S_BALL); // 174 - (80 - 52) = 146.0 mm!
BALL_BORE_D   = 3.55;  // Self-tapping M4 pilot bore in 7.55 mm solid PLA rail (10+ threads, 100% flush!)
BALL_DEPTH    = 1.00;  // Smooth asymmetric V-detent depth on Blade B -Y edge

// --- 6x M2x5 Flat-Head Screws + 6x M2x2x3 Anti-Clog Brass Heat-Set Inserts (NO M1.4!) ---
// Screws pass from one shell through thin 1.0 mm separator straight into brass inserts in the opposite shell!
M2_FROM_OWN_ARC = [
    [ -4.6,  15.2],   // Front-top guard ear (+Z screw -> -Z insert)
    [ -4.6, -14.2],   // Front-bottom guard ear (+Z screw -> -Z insert)
    [-91.5, -12.6]    // Rear-bottom Kashira corner (+Z screw -> -Z insert)
];
M2_FROM_COMP_ARC = [
    [-34.0,  13.8],   // Mid-front top rail behind latch (-Z screw -> +Z insert)
    [-38.0, -12.6],   // Mid-front bottom rail ahead of ball plunger (-Z screw -> +Z insert)
    [-91.5,  13.8]    // Rear-top Kashira corner (-Z screw -> +Z insert)
];
M2_INS_TOP_D  = 2.95; // 3-stage anti-clog tapered press zone top
M2_INS_BOT_D  = 2.85; // Tapered press zone bottom
M2_INS_LEAD_D = 3.25; // 0.45 mm self-centering flash-trap counterbore
M2_INS_CHIM_D = 2.50; // 1.20 mm blind escape pocket below insert (leaves 1.95 mm untouched outer skin!)
M2_CLEAR_D    = 2.45; // Free clearance bore in screw shell & separator (ZERO screw-jacking!)
M2_HEAD_D     = 5.50; // Fits Ø5.0 mm wide M2x5 flat-head screws
M2_CBORE_Z    = 2.65; // Top of screw head sits at |Z| = 2.65 -> screw tip reaches |Z| = -2.35 (1.85 mm bite!)

// --- 4x Sturdy Chamfered Pre-Snap Alignment Dowels (先暗扣定位再拧 M2 加固!) ---
DOWEL_FROM_OWN_ARC = [
    [-22.0, -12.6],   // Front-mid bottom dowel
    [-72.0,  13.8]    // Rear-mid top dowel
];
DOWEL_FROM_COMP_ARC = [
    [-58.0,  13.8],   // Mid-rear top dowel
    [-74.0, -12.6]    // Rear-mid bottom dowel (22 mm behind M4 ball plunger!)
];
DOWEL_DIA     = 3.20; // Chunky Ø3.2 mm dowel (aspect ratio 0.68 -> unbreakable!)
DOWEL_SOCK_D  = 3.45; // Snug +0.125 mm/side press-alignment socket
DOWEL_H       = 2.10; // Protrudes 2.10 mm across 1.00 mm separator -> 1.10 mm seat in opposite shell!

// --- Front Mating Alignment Lugs / Sockets ---
ALIGN_Y_TOP   =  10.8;
ALIGN_Y_BOT   =  -9.6;

// --- Circular-Arc Math Helpers (100% 180° Y-Rotation Invariant!) ---
function arc_ang(s) = (s / R_ARC) * (180 / PI);
function arc_pt(s, r_off = 0) =
    let(a = arc_ang(s), rad = R_ARC - r_off)
    [ rad * sin(a), R_ARC - rad * cos(a) ];

module place_on_arc(s, r_off = 0, z = 0) {
    p = arc_pt(s, r_off);
    translate([p[0], p[1], z])
        rotate([0, 0, arc_ang(s)])
            children();
}
