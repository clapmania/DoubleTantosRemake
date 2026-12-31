// ============================================================================
// Instant Double Tanto v6.0 — Video-2 Z-Direction Blade-Tang Push-Button Lock
// Verification Prototype (Scheme A · Straight Short Tanto · Zero Supports!)
// (Standalone new version in v6_tang_button_test/ — does NOT overwrite v3.1/v4/v5!)
//
// Core Goal: Verify Video 2 (Marten's prototype) Z-direction spring-loaded
// blade-tang push-button lock & opposing-blade push-flush release in FDM 3D print!
//
// Key Mechanical Architecture:
//   1. TRUE Z-Direction Blade-Tang Push-Button (tang_button.stl):
//      - Seated inside an enclosed 5-sided pocket in Blade A's rear tang (B_T = 5.0 mm)
//      - Driven in -Z by a standard Ø4.0 x 7.0 mm ballpoint-pen coil spring
//        (locked spring length = 5.50 mm, max-compressed = 3.30 mm -> ZERO coil-bind!)
//      - Double symmetric side lock ears (Y = ±8.5 mm, 11.0 mm long) drop 1.60 mm
//        straight into TWO rock-solid square pockets in handle_mid_frame (28.6 mm² pure shear!)
//      - Center push-pad (Y in [-5.6, +5.6]) sits 0.80 mm DEEPER in -Z (-2.40 mm) with
//        smooth 28° self-supporting ramps -> Blade B's flat face (-0.20 mm) lifts the
//        button +2.20 mm (+0.60 mm guaranteed air gap above the Z=0 side rails, +0.35 mm
//        even under worst-case FDM sag!) 58.5 mm BEFORE rear stop!
//   2. TRUE Video-2 Open Perimeter Lock Frame (handle_mid_frame.stl):
//      - 2.60 mm thick flat 0-support open O-frame (Z in [-2.60, 0.00])
//      - Solid side rails (|Y| >= 7.75 mm) support Blade A's wide tang (zero Z-drop!)
//        AND house both square lock pockets + 8x 3-stage anti-clog M2x2x3 brass inserts!
//   3. Zero Extra Hardware for Pull-Out Coupling:
//      - Reuses proven integral compliant detent flexure beam in handle_shell_comp
//        (NO ball plunger required for this verification build!).
//   4. Pre-Snap Alignment Dowels + 8x M2x5 Flat-Head Bolts (ZERO M1.4 screws!):
//      - 4x chunky Ø3.2 mm chamfered dowels + 45° box-tray rims pre-snap all 3 layers;
//        8x M2x5 screws clamp into brass heat-set inserts in handle_mid_frame!
// ============================================================================

$fn = 48;

// --- Printer Tolerances ---
TOL_SLIDE   = 0.25;   // Precision straight sliding clearance
TOL_FIT     = 0.20;

// --- Straight Handle Dimensions (Relaxed verification thickness: 14.40 mm) ---
L_H         = 98.0;   // Handle length (closed baton = 196 mm)
H_W         = 34.0;   // Grip height (Y in [-17.0, +17.0])
T_FRAME     = 2.60;   // Open perimeter lock frame thickness (Z in [-2.60, 0.00])
T_CHAN      = 5.40;   // Blade track depth for B_T = 5.00 mm (0.20 mm/side Z fit!)
T_WALL      = 1.80;   // Rigid outer shell wall (9 x 0.20 mm solid layers!)
H_T         = 2*T_CHAN + 2*T_WALL; // 14.40 mm total (symmetric around Z = 0!)
CORNER_R    = 1.6;    // Crisp rectangular grip with 1.6 mm rounded outer corners

// Zero-Snap 45-deg Chamfered Box-Tray Alignment Rim (captures 2.60 mm open mid-frame!)
RIM_WALL    = 1.30;
RIM_TOL     = 0.25;
SEPT_INSET  = RIM_WALL + RIM_TOL; // 1.55 mm
RIM_H       = 0.85;   // Leaves 0.90 mm center Z gap between Own & Comp rims -> zero clash!

// Z-layer boundaries (100% symmetric around Z = 0 for 180° Y-rotation invariance!)
Z_SPLIT     =  0.00;
Z_FRAME_N   = -T_FRAME;                 // -2.60
Z_CHAN_P    =  T_CHAN;                  // +5.40
Z_CHAN_N    = -T_CHAN;                  // -5.40
Z_OUTER_P   =  Z_CHAN_P + T_WALL;       // +7.20
Z_OUTER_N   =  Z_CHAN_N - T_WALL;       // -7.20
Z_BLADE_A   =  2.70;                    // Blade A spans [+0.20, +5.20]
Z_BLADE_B   = -2.70;                    // Blade B spans [-5.20, -0.20]

// --- Straight Full-Width Short Tanto Blade (B_T = 5.00 mm Verification Blade) ---
L_B         = 174.0;  // Total length (fits 180x180 mini print bed!)
B_W         = 15.0;   // Full-width blade body (Y in [-7.50, +7.50] -> clears |Y|>=7.75 frame rails!)
B_T         = 5.00;   // Verification tang thickness (houses Ø4.0x7 mm coil spring + Z-button!)
TANG_L      = 15.0;   // Rear tang length (x_local in [0, 15.0])
TANG_W      = 21.4;   // Rear tang width (Y in [-10.7, +10.7] -> 5-sided enclosed pocket around button!)
TANG_ROOF_T = 0.80;   // Solid integral +Z backing roof on Blade A (4 x 0.20 mm solid layers on print bed!)

// --- Straight Kinematic Stroke & Stops ---
X_OWN_REAR  = -95.0;  // Rear wall of own channel (3.0 mm solid rear pommel cap!)
X_REAR_CL   = -94.0;  // Blade A rear tang X when closed
X_TRAVEL    = 68.0;   // Sliding extension stroke!
X_REAR_OP   = X_REAR_CL + X_TRAVEL;      // -26.0 mm (26 mm full-width support!)
X_TIP_CL    = X_REAR_CL + L_B;           // +80.0 mm
X_TIP_OP    = X_REAR_OP + L_B;           // +148.0 mm (148 mm exposed!)
X_STOP_FWD  = X_REAR_OP + TANG_L + 0.2;  // -10.8 mm (double symmetric hard forward stop!)
X_COMP_END  = -(X_TIP_CL + 0.5);         // -80.5 mm (companion sheath end-stop wall)

// --- Video-2 Z-Direction Blade-Tang Push-Button Lock (Scheme A!) ---
BTN_X_LOCAL  = 7.75;   // Button center inside Blade A tang (x_local in [2.25, 13.25])
BTN_X_OPEN   = X_REAR_OP + BTN_X_LOCAL;  // -18.25 mm in handle coords when open!
BTN_LEN      = 11.0;   // Button X length (long guided shoe -> zero cocking/jamming!)
BTN_W        = 18.3;   // Button Y width (Y in [-9.15, +9.15] -> 0.25 mm/side fit inside 18.8 mm tang box!)
BTN_PAD_W    = 11.2;   // Center push-pad Y width (Y in [-5.60, +5.60] -> sits squarely over Blade B!)
BTN_EAR_Y0   = 7.85;   // Side lock ears span |Y| in [7.85, 9.15] (1.30 mm wide each x 2 sides!)

// Button Z-levels in LOCKED state (dz = 0.0, Blade B absent!):
BTN_Z_TOP    =  1.70;  // Top of button body (at dz=+2.20 rises to +3.90 -> +0.50 mm clear of +4.40 roof!)
BTN_Z_EAR    = -1.60;  // Side lock ear bottom -> 1.60 mm PURE VERTICAL SHEAR bite into Z in [-2.60, 0.00] frame!
BTN_Z_PAD    = -2.40;  // Center push-pad bottom (0.80 mm DEEPER -> Blade B at -0.20 lifts ears to +0.60 mm!)
BTN_PAD_FLAT =  2.60;  // Flat bottom contact shoe length (28° self-supporting ramps taper up to 11.0 mm!)

// Internal Ballpoint-Pen Coil Spring Pocket (Ø4.0 x 7.0 mm pen spring!)
SPR_BORE_D   =  4.65;  // Circular pocket centered at (BTN_X_LOCAL, 0) inside tang_button.stl
SPR_FLOOR_Z  = -1.10;  // 1.30 mm solid floor to -2.40 push-pad -> Locked room = 4.40 - (-1.10) = 5.50 mm!
                       // Max-compressed (dz=+2.20) = 4.40 - (+1.10) = 3.30 mm (ZERO coil-bind!)

// Frame Lock Pockets (through-cuts in handle_mid_frame Z in [-2.60, 0.00])
POCK_X0      = BTN_X_OPEN - BTN_LEN/2 - 0.35; // -24.10 mm
POCK_X1      = BTN_X_OPEN + BTN_LEN/2 + 0.35; // -12.40 mm (11.70 mm long -> 0.35 mm/side crisp snap!)
POCK_Y0      = 7.70;   // Open to inner channel edge!
POCK_Y1      = 9.60;   // +0.45 mm outer clearance past 9.15 mm ears!

// --- Integral Compliant Pull-Out Detent Beam (Initial-Version Style, ZERO Ball Plunger!) ---
DET_BLADE_X  = 158.0;  // 16 mm behind tip -> lands at X = -64.0 when closed
X_DET_COMP   = -(X_TIP_CL - (L_B - DET_BLADE_X)); // -64.0 mm
DET_DEPTH    = 1.25;

// --- 8x M2x5 Flat-Head Screws + 8x M2x2x3 Anti-Clog Brass Inserts (NO M1.4!) ---
// Staggered neatly in handle_mid_frame (2.60 mm thick) along |Y| = 14.0 (front ears ±15.0)
M2_OWN_POS = [
    [ -4.6,  15.0],
    [ -4.6, -15.0],
    [-46.0,  14.0],
    [-91.5, -14.0]
];
M2_COMP_POS = [
    [-26.0, -14.0],
    [-34.0,  14.0],
    [-91.5,  14.0],
    [-76.0, -14.0]
];
M2_INS_TOP_D  = 2.95;
M2_INS_BOT_D  = 2.85;
M2_INS_LEAD_D = 3.25;
M2_INS_CHIM_D = 2.50;
M2_CLEAR_D    = 2.45;
M2_HEAD_D     = 5.50;
M2_CBORE_OWN  = 2.60;  // From +7.20 down to +2.60 (bearing shelf 2.60 mm -> screw reaches -2.40 in mid-frame!)
M2_CBORE_COMP = -5.20; // From -7.20 up to -5.20 (bearing shelf 2.60 mm -> screw reaches -0.20 in mid-frame!)

// --- 4x Sturdy Chamfered Pre-Snap Alignment Dowels (先暗扣定位再拧 M2!) ---
DOWEL_OWN_POS  = [ [-58.0, -14.0], [-74.0,  14.0] ];
DOWEL_COMP_POS = [ [-15.0, -14.0], [-15.0,  14.0] ];
DOWEL_DIA      = 3.20;
DOWEL_SOCK_D   = 3.45;
DOWEL_H        = 1.80; // Protrudes 1.80 mm into 2.60 mm mid-frame locator bores!

// --- Front Mating Alignment Lugs / Sockets ---
ALIGN_Y        = 10.6;
