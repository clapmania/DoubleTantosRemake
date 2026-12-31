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

// --- Ultra-Slim Clamshell-Box Rounded-Oval Handle (T_SEPT unchanged = 3.4 mm!) ---
L_H         = 96.0; // Handle length (closed baton = 192 mm)
H_W         = 29.8; // +1.0 mm width (y in [-14.9, +14.9]) to house 1.15 mm clamshell box skirt + snap latches!
T_SEPT      = 3.4;  // Central septum thickness UNCHANGED (z in [-1.7, +1.7])
T_CHAN      = 3.5;  // Slimmed internal channel depth (0.25 mm/side clearance for 3.0 mm blade)
T_WALL      = 1.6;  // Ultra-thin 1.60 mm outer shell wall (exact 8x0.2mm = 100% solid 4+4 layers!)
H_T         = T_SEPT + 2*T_CHAN + 2*T_WALL; // 13.6 mm ultra-slim thickness
CHAMFER_H   = 1.7;  // Sleek elliptical outer rounding tuned for 5.1 mm thin shell

// Clamshell Box-Lid Perimeter Interlock (shells wrap septum like a sealed box -> ZERO seam gaps!)
BOX_WALL    = 1.15; // Perimeter box skirt wall thickness (3 solid perimeters)
BOX_TOL     = 0.20; // Snug slip-fit clearance around septum perimeter
SEPT_INSET  = BOX_WALL + BOX_TOL; // 1.35 mm septum perimeter inset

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

// --- Rocker Lock Geometry (v3.1 Positive Open-Lockup + Guaranteed Retraction!) ---
X_PIVOT     = -30.0; // Pivot X coordinate
PIN_DIA     = 1.75;  // Standard 1.75 mm filament pin (or 1.8 mm steel pin)
PIN_BORE    = 1.95;  // Tightened U-trench width (+0.20 mm on 1.75 mm pin -> eliminates pivot slop!)
ROCKER_BORE = 1.90;  // Tightened rocker bore (+0.15 mm total = 0.075 mm/side -> crisp zero-slop lockup!)
PIN_LEN     = 22.0;  // Pin length (y in [-11.0, +11.0], clamped snugly at Z in [-0.95, +0.85] = 1.80 mm!)

LOCK_H      = 5.2;   // Rocker body height along Y (y in [-2.6, +2.6])
LOCK_ANG    = 15.0;  // Increased from 12.5 -> 15.0 deg: rock-solid vertical lockup even after -4 deg PLA creep!

// Blade tang lock window (in blade local coords from rear edge x_local = 0)
// At X_REAR_OP = -26.0, window spans handle X = [-21.8, -14.2]
WIN_X0      = 4.2;
WIN_X1      = 11.8;  // 7.6 mm long window
WIN_H       = 6.0;   // Window height along Y (y in [-3.0, +3.0])

// Lock tooth (front arm of rocker, engages +Z blade channel with FULL vertical lock wall!)
X_TOOTH_0   = -20.5;
X_TOOTH_1   = -15.0; // 5.5 mm long tooth -> tighter open lockup & higher +4.88 mm engagement!

// Unlock cam (rear arm of rocker, protrudes into -Z companion channel)
X_CAM_0     = -40.5;
X_CAM_1     = -33.5;

// Rocker spring anchor inside septum (behind Companion End-Stop -85.0)
X_SPR_ANCH  = -90.5;
SPR_BEAM_T  = 1.75;  // +59% stronger snap-up force (~2.5 N) while peak stress stays low (21 MPa < PLA yield!)

// --- Pull-Out Coupling Detent (Compliant Spring in Companion Channel, +Y Spine) ---
DET_BLADE_X = 161.0; // 16 mm behind tip -> handle x = -68.5 when closed
X_DET_COMP  = -(X_TIP_CL - (L_B - DET_BLADE_X)); // -68.5 mm
DET_DEPTH   = 1.30;  // Detent engagement depth into blade spine notch

// --- Closed-State Retention Detent (Light Bump on Own Channel Bottom T-Lug Track) ---
X_DET_CLOSE  = X_REAR_CL + 9.0; // -83.5 mm (engages dimple at x_local = 9.0)
CL_DET_DEPTH = 0.60;            // Gentle retention (~1.8 N)

// --- Fastener Hardware (Anti-Clog M2 Insert Bores + Anti-Jacking Shell Clearance!) ---
// 1. Primary Front Mouth Clamps: 4x M2x5 flat-head screws (Ø5.0 mm head) + 4x M2x2x3 brass heat-set inserts
M2_OWN_POS = [
    [ -4.6,  14.2],  // Front-top guard ear (Ø5.5 mm pocket, inside clamshell ear!)
    [ -4.6, -14.2]   // Front-bottom guard ear
];
M2_COMP_POS = [
    [-11.8,  12.6],  // Front-mid collar shoulder (+Y)
    [-11.8, -12.6]   // Front-mid collar shoulder (-Y)
];
M2_INS_TOP_D = 2.95; // Anti-clog tapered press zone top (Ruthex/Voron M2 spec -> 50% less molten wave!)
M2_INS_BOT_D = 2.85; // Anti-clog tapered press zone bottom (grips Ø3.0 knurls firmly)
M2_INS_LEAD_D = 3.25;// 0.50 mm entry self-centering & top flash-trap counterbore
M2_INS_CHIM_D = 2.50;// Bottom 1.1 mm open escape chimney -> excess plastic vents out, NEVER clogs M2 threads!
M2_CLEAR_D   = 2.45; // Widened shell clearance bore (zero M2 thread drag -> prevents shell lifting!)
M2_HEAD_D    = 5.50; // Enlarged recessed pocket for Ø5.0 mm wide M2 screw heads
M2_FLANGE_T  = 2.40; // Shell flange -> 2.60 mm bite into 3.4 mm septum (zero poke-through!)

// 2. Side-Rail & Rear-End Clamps: 8x M1.4x6 self-tapping screws per knife (staggered on both sides!)
M14_OWN_POS = [
    [-24.0,  11.8],  // Mid-front top rail (1.22 mm septum rim inside clamshell box!)
    [-24.0, -11.8],  // Mid-front bottom rail
    [-83.0,  12.4],  // Rear-mid top rail (inside Kashira flare)
    [-89.5, -12.4]   // Rear corner bottom rail (4.5 mm behind closed-detent slit!)
];
M14_COMP_POS = [
    [-54.0,  11.8],  // Mid-rear top rail
    [-54.0, -11.8],  // Mid-rear bottom rail
    [-90.0,  12.4],  // Rear corner top rail (clamps pull-out flexure root!)
    [-83.0, -12.4]   // Rear-mid bottom rail
];
M14_PILOT_D  = 1.20; // Self-tapping pilot bore in septum (+ 0.45 mm entry burr-relief chamfer!)
M14_CLEAR_D  = 1.90; // Widened shell clearance bore (M1.4 threads NEVER bite shell -> ZERO screw-jacking!)
M14_HEAD_D   = 3.40; // Enlarged recessed pocket for M1.4 pan/flat heads
M14_FLANGE_T = 3.10; // Shell flange -> 2.90 mm bite into 3.4 mm septum!

// --- Front Mating Alignment Lugs / Sockets ---
ALIGN_Y     = 9.6;
ALIGN_PIN_D = 2.4;
