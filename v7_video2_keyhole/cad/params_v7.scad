// ============================================================================
// Instant Double Tanto v7.0 — 100% Faithful Video-2 (GLPTGsuwjsw) Replication
// Straight Verification Edition (Dual Hollow Plates + Dumbbell Keyhole Lock
// + Isolated Front Pen Spring & Rear M2x5/Insert + Compliant Pull-Out Detent!)
// (Standalone new version in v7_video2_keyhole/ — NEVER overwrites v3.1/v4/v5/v6!)
//
// Faithful 5-Layer Video-2 Architecture:
//   Layer 1: handle_shell_own.stl      (+Z Shell with recessed racetrack sub-channel)
//   Layer 2: handle_keyhole_plate.stl  (Plate #1 against shell: Ø8.9 keyhole + 3.9 mm slot!)
//   Layer 3: blade_trainer.stl         (Straight full-width blade + rear U-notch + tang chamber)
//            + unlock_ramp.stl + lock_cap.stl + M2x5 + M2x2x3 + Ø4.0x7 mm pen spring!
//   Layer 4: handle_center_spacer.stl  (Plate #2 between blades: 8.1 mm rectangular guide slot)
//   Layer 5: handle_shell_comp.stl     (-Z Sheath Shell with integral compliant pull-out detent
//                                       replacing Video-2's ball plunger!)
// ============================================================================

$fn = 48;

// --- Printer Tolerances ---
TOL_SLIDE   = 0.25;
TOL_FIT     = 0.20;

// --- Straight Handle Dimensions (100% Symmetric Z = ±9.80 mm -> 19.60 mm Grip) ---
L_H         = 98.0;   // Handle length (closed baton = 196 mm)
H_W         = 31.6;   // Grip height (Y in [-15.8, +15.8])
T_CENTER    = 2.20;   // Plate #2 (between blades): Z in [-1.10, +1.10]
T_CHAN      = 4.00;   // Blade track depth (B_T = 3.60 mm -> 0.20 mm/side Z fit)
T_KEYHOLE   = 1.20;   // Plate #1 (against Own Shell): Z in [+5.10, +6.30] (6 solid layers!)
T_SUB       = 1.85;   // Recessed wide racetrack sub-channel in Own Shell: Z in [+6.30, +8.15]
Z_OUTER_P   =  9.80;  // +Z outer wall [+8.15, +9.80] = 1.65 mm solid
Z_OUTER_N   = -9.80;  // -Z symmetric outer wall (zero step when closed!)
CORNER_R    = 1.6;    // Crisp rectangular grip with 1.6 mm rounded outer corners

// Zero-Snap 45-deg Chamfered Box-Tray Alignment Rim (captures 2.20 mm center spacer!)
RIM_WALL    = 1.25;
RIM_TOL     = 0.25;
SEPT_INSET  = RIM_WALL + RIM_TOL; // 1.50 mm
RIM_H       = 0.70;   // Leaves 0.80 mm center Z gap between Own & Comp rims -> zero clash!

// Z-layer boundaries (100% symmetric around Z = 0!)
Z_CTR_P     =  T_CENTER / 2;            // +1.10
Z_CTR_N     = -T_CENTER / 2;            // -1.10
Z_CHAN_P    =  Z_CTR_P + T_CHAN;        // +5.10
Z_CHAN_N    =  Z_CTR_N - T_CHAN;        // -5.10
Z_KEY_TOP   =  Z_CHAN_P + T_KEYHOLE;    // +6.30
Z_SUB_TOP   =  Z_KEY_TOP + T_SUB;       // +8.15
Z_BLADE_A   =  Z_CTR_P + T_CHAN / 2;    // +3.10 (Blade A spans [+1.30, +4.90])
Z_BLADE_B   =  Z_CTR_N - T_CHAN / 2;    // -3.10 (Blade B spans [-4.90, -1.30])

// --- Straight Parallel Full-Width Short Tanto Blade (Video-2 Style, NO T-Lug!) ---
L_B         = 174.0;  // Total length (fits 180x180 mini print bed!)
B_W         = 15.0;   // Constant full width all the way to rear tail (Y in [-7.5, +7.5]!)
B_T         = 3.60;   // Blade thickness
FLOOR_T     = 0.80;   // Integral +Z chamber floor on Blade A (Z in [+4.10, +4.90], 4 solid layers!)
FLOOR_Z     =  Z_BLADE_A + B_T/2 - FLOOR_T; // +4.10

// --- Kinematic Stroke & Stops (Keyhole Plate Circle IS the Forward Stop!) ---
X_OWN_REAR  = -95.5;  // Rear wall of Blade A channel
X_REAR_CL   = -94.0;  // Blade A rear tail X when closed
X_TRAVEL    = 68.0;   // Sliding extension stroke!
X_REAR_OP   = X_REAR_CL + X_TRAVEL;     // -26.0 mm (26 mm full-width support!)
X_TIP_CL    = X_REAR_CL + L_B;          // +80.0 mm
X_TIP_OP    = X_REAR_OP + L_B;          // +148.0 mm (148 mm exposed!)
X_COMP_END  = -(X_TIP_CL + 0.5);        // -80.5 mm (Blade B end stop wall)

// --- Video-2 Dumbbell Lock Core ("前簧后钉" Isolated Layout for M2x5 + Ø4.0 Pen Spring!) ---
// Chamber inside Blade A rear tang (x_local in [6.2, 20.6], Y in [-4.05, +4.05])
CHAMB_X0    = 6.2;    // Leaves 1.7 mm solid bridge behind rear U-notch (0..4.5)!
CHAMB_X1    = 20.6;   // 14.4 mm long chamber
CHAMB_W     = 8.10;   // 0.25 mm/side slip fit for 7.60 mm wide unlock_ramp.stl

// Unlocking Ramp (unlock_ramp.stl, 13.6 x 7.6 mm, x_local in [6.6, 20.2])
RAMP_X0     = 6.6;
RAMP_X1     = 20.2;   // 13.6 mm long
RAMP_W      = 7.60;   // Rides cleanly inside 8.10 mm chamber AND 8.10 mm center-spacer slot!
LOCK_X_LOC  = 9.5;    // Rear M2x5 screw + M2x2x3 brass insert center (x_local = 9.5)
SPR_X_LOC   = 16.5;   // Front Ø4.70 coil-spring blind pocket center (7.0 mm ahead -> 3.0 mm solid wall!)
RAMP_TOP_Z0 = 2.35;   // Top of ramp in LOCKED state (at dz=+1.55 -> +3.90, +0.20 mm clear of +4.10 floor!)
RAMP_TIP_Z0 = -2.85;  // Ramp peak protruding into Blade B channel in LOCKED state!
SPR_FLR_Z0  = -1.10;  // Front spring pocket floor (1.75 mm solid plastic to -2.85 ramp peak!)
                      // Locked spring room = 4.10 - (-1.10) = 5.20 mm; Max compressed (+1.55) = 3.65 mm!
SPR_POCK_D  = 4.70;   // Fits standard Ø4.0-4.3 mm ballpoint-pen spring!

// Cylindrical Keyhole Lock Cap (lock_cap.stl, bolted via M2x5 into unlock_ramp's M2x2x3 insert!)
CAP_OD      = 8.40;   // Flat-bottomed 90-deg vertical cylinder locks solidly into Ø8.90 keyhole!
CAP_NECK_D  = 3.40;   // Glides smoothly inside 3.90 mm narrow keyhole slot!
CAP_BOT_Z0  = 5.15;   // Sits inside Keyhole Plate [+5.10, +6.30] when LOCKED (dz=0)
CAP_TOP_Z0  = 6.25;   // 1.10 mm tall vertical cylinder!
// At nominal Blade B (-1.30): dz = +1.55 -> Cap spans [+6.70, +7.80] (+0.40 mm ABOVE Keyhole Plate, +0.35 mm below Sub-Channel +8.15!)

// Keyhole Plate Geometry (Plate #1, seated in Own Shell at Z in [+5.10, +6.30])
X_KEY_OPEN  = X_REAR_OP + LOCK_X_LOC; // -16.5 mm (front Ø8.90 lock circle center!)
X_KEY_CL    = X_REAR_CL + LOCK_X_LOC; // -84.5 mm (rear end of narrow slide slot!)
KEY_CIRC_D  = 8.90;   // +0.25 mm/side drop-in clearance for Ø8.40 Lock Cap
KEY_SLOT_W  = 3.90;   // +0.25 mm/side glide clearance for Ø3.40 Lock Cap neck
KEY_PLT_X0  = -89.2;  // Clears rear center M2 boss (-93.5, r=3.5 -> -90.0)!
KEY_PLT_X1  = -9.8;   // Racetrack outer length = 79.4 mm
KEY_PLT_W   = 13.0;   // Racetrack outer width (Y in [-6.5, +6.5])
SUB_W       = 8.90;   // Wide recessed sub-channel in Own Shell (clears Ø8.40 Lock Cap by 0.25 mm/side!)

// Center Spacer Rectangular Guide Slot (Plate #2, Z in [-1.10, +1.10])
CTR_SLOT_X0 = X_REAR_CL + RAMP_X0 - 0.8;  // -88.2 mm
CTR_SLOT_X1 = X_REAR_OP + RAMP_X1 + 0.6;  // -5.2 mm
CTR_SLOT_W  = 8.10;   // Guides 7.60 mm wide unlock_ramp.stl cleanly!

// --- Integral Compliant Pull-Out Detent Beam (Replaces Video-2 Ball Plunger!) ---
DET_BLADE_X = 158.0;  // 16 mm behind tip -> lands at X = -64.0 when closed
X_DET_COMP  = -(X_TIP_CL - (L_B - DET_BLADE_X)); // -64.0 mm
DET_DEPTH   = 1.25;

// --- 8x M2x5 Flat-Head Screws + 8x M2x2x3 Anti-Clog Brass Inserts in Center Spacer ---
// Own Shell (+Z): Video-2 signature 2 front guard ears + 1 rear center (-93.5, 0) + 1 mid-bottom!
M2_OWN_POS = [
    [ -4.6,  13.8],
    [ -4.6, -13.8],
    [-52.0, -12.2],
    [-93.5,   0.0]    // Hugged by Blade A rear U-notch (exact Video-2 09:51!)
];
// Comp Shell (-Z): 2 front collar shoulders + 2 rear side corners + 1 mid-top (clear of detent beam [-82,-61]!)
M2_COMP_POS = [
    [-11.8,  12.4],
    [-11.8, -12.4],
    [-40.0,  12.2],
    [-90.5,  11.6],
    [-90.5, -11.6]
];
// Wait: 4 on Own + 5 on Comp = 9 M2 -> make Comp 4 (drop -90.5,+11.6 or pair -90.5,±11.6 & drop -40.0,+12.2 -> 4+4=8 M2!)
M2_COMP_POS_4 = [
    [-11.8,  12.4],
    [-11.8, -12.4],
    [-90.5,  11.6],
    [-90.5, -11.6]
];
M2_INS_TOP_D  = 2.95;
M2_INS_BOT_D  = 2.85;
M2_INS_LEAD_D = 3.25;
M2_INS_CHIM_D = 2.50;
M2_CLEAR_D    = 2.45;
M2_HEAD_D     = 5.50;
M2_CBORE_Z    = 3.90; // Bearing shelf 2.80 mm (3.90 - 1.10) -> M2x5 screw reaches -1.10 cleanly!

// --- 4x Sturdy Chamfered Pre-Snap Alignment Dowels (先暗扣预合再拧 M2!) ---
DOWEL_OWN_POS  = [ [-34.0,  12.2], [-66.0, -12.2] ];
DOWEL_COMP_POS = [ [-34.0, -12.2], [-50.0,  12.2] ];
DOWEL_DIA      = 3.10;
DOWEL_SOCK_D   = 3.35;
DOWEL_H        = 1.65;

// --- Front Mating Alignment Lugs / Sockets ---
ALIGN_Y        = 10.2;
