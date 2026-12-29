// ============================================================================
// Instant Double Tanto — Marten-Reference Sleek Curved Short Tanto Prototype
// Matched to user reference photo:
//   - Sleek curved-silhouette Japanese Short Tanto blade (stepped ricasso,
//     long straight spine-side guide fuller, sweeping curved edge & spine,
//     diagonal Tanto Kissaki — safe blunt trainer edge & rounded nose)
//   - Slim rounded-oval Tsuka handle (96 x 28 x 16.8 mm) with twin compact
//     front guard ears + rounded pommel (ideal with slicer Fuzzy Skin!)
//   - Adapted for M2x2x3 heat-set inserts, M2x5 flat-head screws, and
//     M1.4x6 self-tapping screws (zero supports, identical twin pair!)
// ============================================================================

$fn = 48;

// --- Printer Tolerances (tune for your FDM printer) ---
TOL_SLIDE   = 0.25; // Tight sliding clearance per side (minimal wobble, smooth FDM glide)
TOL_FIT     = 0.20; // Snug assembly clearance (pins, pockets)
TOL_LOCK    = 0.35; // Rocker lock tooth / window clearance

// --- Ultra-Slim Rounded-Oval Tanto Handle Dimensions (T_SEPT unchanged = 3.4 mm!) ---
L_H         = 96.0; // Handle length (closed baton = 192 mm)
H_W         = 28.8; // Slim grip height (y in [-14.4, +14.4]; flares to ±18.3 at guard ears)
T_SEPT      = 3.4;  // Central septum thickness UNCHANGED (z in [-1.7, +1.7])
T_CHAN      = 3.5;  // Slimmed internal channel depth (0.25 mm/side clearance for 3.0 mm blade)
T_WALL      = 1.6;  // Ultra-thin 1.60 mm outer shell wall (exact 8x0.2mm = 100% solid 4+4 layers!)
H_T         = T_SEPT + 2*T_CHAN + 2*T_WALL; // 13.6 mm ultra-slim thickness (-3.2 mm slimmer!)
CHAMFER_H   = 1.7;  // Sleek elliptical outer rounding tuned for 5.1 mm thin shell

// Z-layer boundaries
Z_SEPT_P    =  T_SEPT / 2;              // +1.7
Z_SEPT_N    = -T_SEPT / 2;              // -1.7
Z_CHAN_P    =  Z_SEPT_P + T_CHAN;       // +5.2
Z_CHAN_N    =  Z_SEPT_N - T_CHAN;       // -5.2
Z_OUTER_P   =  Z_CHAN_P + T_WALL;       // +6.8
Z_OUTER_N   =  Z_CHAN_N - T_WALL;       // -6.8

// --- Full-Width Long-Reach Zero-Wobble Short Tanto Blade (151 mm Exposed!) ---
L_B         = 177.0; // Total blade length (+29 mm longer! Exposes 151 mm = 1.57x handle length!)
B_W         = 15.6;  // Full-width straight blade envelope (y in [-7.75, +7.75] -> zero mouth wobble!)
B_T         = 3.0;   // Blade thickness (0.25 mm clearance per side in 3.5 mm channel)
TANG_L      = 12.0;  // Rear T-lug length (x_local in [0, 12])
TANG_W      = 19.2;  // Rear T-lug width (y in [-9.6, +9.6], 1.8 mm stop shoulders)

// --- Kinematic Stroke & Stops (No center rear screws -> channels extend deep to pommel!) ---
X_OWN_REAR  = -93.5; // Rear wall of own channel (only 2.5 mm solid rear cap!)
X_REAR_CL   = -92.5; // Blade A rear tang X when fully closed
S_TRAVEL    = 66.5;  // Extended sliding stroke (+12.5 mm longer travel!)
X_REAR_OP   = X_REAR_CL + S_TRAVEL; // -26.0 mm (26 mm full-width tang+mouth rail support when open!)
X_TIP_CL    = X_REAR_CL + L_B;      // +84.5 mm (tip depth inside opposing handle)
X_TIP_OP    = X_REAR_OP + L_B;      // +151.0 mm (151 mm exposed long-tanto blade on 96 mm handle!)
X_STOP_FWD  = X_REAR_OP + TANG_L + 0.2; // -13.8 mm (hard forward stop for T-lugs)
X_COMP_END  = -(X_TIP_CL + 0.5);        // -85.0 mm (companion sheath end-stop wall, 2.7 mm ahead of anchor!)

// --- Rocker Lock Geometry (Mutual Unlocking Seesaw) ---
X_PIVOT     = -30.0; // Shifted +2 mm forward to match X_REAR_OP = -26.0 mm
PIN_DIA     = 1.75;  // Standard 1.75 mm filament pin (or 2.0 mm steel pin)
PIN_BORE    = 2.15;  // Bore/U-trench width in septum & shell clamping bosses
ROCKER_BORE = 2.05;  // Snug bore in rocker hub (+0.30 mm on 1.75 mm filament -> +25% thicker hub wall!)
PIN_LEN     = 22.0;  // Pin length (y in [-11.0, +11.0], clamped at ±10.1..±11.2)

LOCK_H      = 5.2;   // Rocker body height along Y (y in [-2.6, +2.6])
LOCK_ANG    = 12.5;  // Rocker rotation angle from Unlocked (0 deg) to Locked (+12.5 deg)

// Blade tang lock window (in blade local coords from rear edge x_local = 0)
// At X_REAR_OP = -26.0, window spans handle X = [-21.8, -14.2]
WIN_X0      = 4.2;
WIN_X1      = 11.8;  // 7.6 mm long window
WIN_H       = 6.0;   // Window height along Y (y in [-3.0, +3.0])

// Lock tooth (front arm of rocker, engages +Z blade channel)
X_TOOTH_0   = -20.5;
X_TOOTH_1   = -15.6; // 4.9 mm long tooth (generous swing clearance in [-21.8, -14.2] window)

// Unlock cam (rear arm of rocker, protrudes into -Z companion channel)
// Deepened to Z=-2.50 at theta=0 -> unlocks >35 mm BEFORE hitting X_COMP_END!
X_CAM_0     = -40.5;
X_CAM_1     = -33.5;

// Rocker spring anchor inside septum (behind Companion End-Stop -85.0, leaving 2.7 mm solid rear cap!)
X_SPR_ANCH  = -90.5;
SPR_BEAM_T  = 1.50;  // Tuned for longer 48 mm beam (smooth ~1.8 N snap, ultra-low PLA stress!)

// --- Pull-Out Coupling Detent (Compliant Spring in Companion Channel, +Y Spine) ---
DET_BLADE_X = 161.0; // 16 mm behind tip -> handle x = -68.5 when closed
X_DET_COMP  = -(X_TIP_CL - (L_B - DET_BLADE_X)); // -68.5 mm
DET_DEPTH   = 1.30;  // Detent engagement depth into blade spine notch

// --- Closed-State Retention Detent (Light Bump on Own Channel Bottom T-Lug Track) ---
X_DET_CLOSE  = X_REAR_CL + 9.0; // -83.5 mm (engages dimple at x_local = 9.0, clear of rear side screws!)
CL_DET_DEPTH = 0.60;            // Gentle retention (~1.8 N)

// --- Fastener Hardware (Side-Rail Layout: ZERO center screws blocking long blade travel!) ---
// 1. Primary Front Mouth Clamps: 4x M2x5 flat-head screws (Ø5.0 mm head) + 4x M2x2x3 brass heat-set inserts
//    - Own Side (+Z): 2x Front Guard Ears (maximum prying rigidity at mouth!)
//    - Comp Side (-Z): 2x Front Collar Shoulders (staggered)
M2_OWN_POS = [
    [ -4.6,  13.8],  // Front-top guard ear (Ø5.5 mm pocket)
    [ -4.6, -13.8]   // Front-bottom guard ear
];
M2_COMP_POS = [
    [-11.8,  12.4],  // Front-mid collar shoulder (+Y)
    [-11.8, -12.4]   // Front-mid collar shoulder (-Y)
];
M2_INSERT_D  = 2.75; // Heat-set hole in septum for M2x2x3 (OD 3.0 mm) brass insert
M2_CLEAR_D   = 2.25; // Clearance bore in shell flange
M2_HEAD_D    = 5.50; // Enlarged recessed pocket for Ø5.0 mm wide M2 screw heads (+0.5 mm clearance!)
M2_FLANGE_T  = 2.40; // Shell flange (z = ±1.7 to ±4.1, recessed 2.7 mm below ±6.8 outer!) -> 2.60 mm bite into 3.4 mm septum!

// 2. Side-Rail & Rear-End Clamps: 8x M1.4x6 self-tapping screws per knife (4 per shell, staggered on both sides!)
//    Leaves the entire rear pommel centerline (Y=0) 100% open for the 177 mm long blade!
M14_OWN_POS = [
    [-24.0,  12.2],  // Mid-front top rail (flanking pivot & forward stop)
    [-24.0, -12.2],  // Mid-front bottom rail
    [-83.0,  12.4],  // Rear-mid top rail (solid Kashira flare, staggered 7 mm from Comp rear +Y)
    [-89.5, -12.5]   // Rear corner bottom rail (4.5 mm behind closed-detent slit!)
];
M14_COMP_POS = [
    [-54.0,  12.2],  // Mid-rear top rail (clear of pull-out flexure [-86.5, -65.0])
    [-54.0, -12.2],  // Mid-rear bottom rail
    [-90.0,  12.5],  // Rear corner top rail (clamps pull-out flexure root tightly to septum!)
    [-83.0, -12.4]   // Rear-mid bottom rail (staggered 6.5 mm from Own rear -Y)
];
M14_PILOT_D  = 1.20; // Self-tapping pilot bore in septum
M14_CLEAR_D  = 1.65; // Clearance bore in shell flange
M14_HEAD_D   = 3.40; // Enlarged recessed pocket for M1.4 pan/flat heads (+0.6 mm clearance!)
M14_FLANGE_T = 3.10; // Shell flange (z = ±1.7 to ±4.8, recessed 2.0 mm below ±6.8 outer!) -> 2.90 mm bite into 3.4 mm septum!

// --- Front Mating Alignment Lugs / Sockets ---
ALIGN_Y     = 9.6;
ALIGN_PIN_D = 2.4;
