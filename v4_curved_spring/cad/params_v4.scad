// ============================================================================
// Instant Double Tanto v4.0 — Marten-Inspired Curved Katana-Arc & Coil-Spring Pin Edition
// (Standalone new version in v4_curved_spring/ — does NOT overwrite v3.1!)
//
// Key Design Features:
//   1. True Circular-Arc Katana Curvature (R_ARC = 1050 mm, centered at [0, +R_ARC]):
//      - 100% invariant under 180-deg Y-rotation (Knife A & Knife B are IDENTICAL!)
//      - Blade glides along the exact arc with constant 0.25 mm/side clearance!
//   2. Marten Prototype Rectangular-Rounded Aesthetics (from reference image):
//      - Crisp rectangular handle section with smooth 1.6 mm rounded outer corners
//      - Twin compact front guard ears (4x front M2 + 8x side-rail M1.4)
//      - 13.6 mm ultra-slim thickness (1.6 mm walls, 3.5 mm channels, 3.4 mm septum)
//      - Zero-snap 45-deg chamfered box-tray alignment rim (drops in cleanly, never breaks!)
//   3. Metal Coil-Spring + Cross-Pin Rigid Lock (弹簧插销版 — ZERO PLA creep!):
//      - Short, indestructible 28 mm rigid rocker (no fragile printed leaf spring!)
//      - Standard Ø4.0 x 7-8 mm ballpoint-pen coil spring in -Y side rail pocket
//      - 14.5 mm Ø1.75 filament cross-pin + flat-printed plunger cap drives +15 deg lockup
//   4. Two-Zone Anti-Jam Blade Lock Window:
//      - Upper 75% crisp 5-deg near-vertical lock wall (rock-solid open lockup!)
//      - Bottom 0.65 mm 45-deg bed-side lead-in chamfer (eliminates elephant's foot & snags!)
// ============================================================================

$fn = 48;

// --- Circular-Arc Katana Curvature (Sori) ---
R_ARC       = 1050.0; // Curvature radius (mm); center at (0, +R_ARC) -> upward Katana sweep!
ARC_SEGS    = 24;     // Smooth polygon resolution along curved handle & blade

// --- Printer Tolerances ---
TOL_SLIDE   = 0.25;   // Tight sliding clearance per side (0.30 mm/side at blade mouth)
TOL_FIT     = 0.20;   // Snug assembly fit

// --- Rectangular-Rounded Handle Dimensions (T_SEPT = 3.4 mm unchanged!) ---
L_H         = 98.0;   // Arc length of handle (closed curved baton = 196 mm)
H_W         = 30.2;   // Grip height (r_off in [-15.1, +15.1], houses coil spring & box tray rim!)
T_SEPT      = 3.4;    // Central septum thickness UNCHANGED (z in [-1.7, +1.7])
T_CHAN      = 3.5;    // Internal curved blade channel depth
T_WALL      = 1.6;    // Ultra-thin 1.60 mm outer shell wall (exact 8x0.2mm = 100% solid!)
H_T         = T_SEPT + 2*T_CHAN + 2*T_WALL; // 13.6 mm ultra-slim thickness
CORNER_R    = 1.6;    // Crisp rectangular handle with 1.6 mm rounded outer corners

// Zero-Snap 45-deg Chamfered Box-Tray Alignment Lip (Option A: zero flex force, never cracks!)
RIM_WALL    = 1.30;   // Sturdy 1.30 mm perimeter guide lip (3+ perimeters)
RIM_TOL     = 0.25;   // Easy drop-in slip clearance around septum
SEPT_INSET  = RIM_WALL + RIM_TOL; // 1.55 mm septum side/rear inset
RIM_H       = 0.95;   // Low-profile 0.95 mm guide lip (leaves 1.50 mm center Z gap -> zero binding!)

// Z-layer boundaries
Z_SEPT_P    =  T_SEPT / 2;              // +1.7
Z_SEPT_N    = -T_SEPT / 2;              // -1.7
Z_CHAN_P    =  Z_SEPT_P + T_CHAN;       // +5.2
Z_CHAN_N    =  Z_SEPT_N - T_CHAN;       // -5.2
Z_OUTER_P   =  Z_CHAN_P + T_WALL;       // +6.8
Z_OUTER_N   =  Z_CHAN_N - T_WALL;       // -6.8

// --- Curved Full-Width Marten Short Tanto Blade (148 mm Exposed = 1.51x Handle!) ---
L_B         = 174.0;  // Total arc length (fits 180x180 mini print bed!)
B_W         = 15.6;   // Full-width curved blade body (r_off in [-7.75, +7.75] -> 0.30 mm/side fit!)
B_T         = 3.0;    // Blade thickness (0.25 mm/side Z clearance in 3.5 mm channel)
TANG_L      = 12.0;   // Rear T-lug arc length (s_local in [0, 12])
TANG_W      = 19.2;   // Rear T-lug width (r_off in [-9.6, +9.6])

// --- Arc-Length Kinematic Stroke & Stops ---
S_OWN_REAR  = -95.0;  // Rear wall of own curved channel (3.0 mm solid rear pommel cap!)
S_REAR_CL   = -94.0;  // Blade A rear tang arc position when closed
S_TRAVEL    = 68.0;   // Curved sliding extension stroke!
S_REAR_OP   = S_REAR_CL + S_TRAVEL;     // -26.0 mm (26 mm full-width curved rail support!)
S_TIP_CL    = S_REAR_CL + L_B;          // +80.0 mm (tip depth inside opposing handle)
S_TIP_OP    = S_REAR_OP + L_B;          // +148.0 mm (148 mm exposed curved Katana-Tanto!)
S_STOP_FWD  = S_REAR_OP + TANG_L + 0.2; // -13.8 mm (hard forward stop for T-lugs)
S_COMP_END  = -(S_TIP_CL + 0.5);        // -80.5 mm (companion sheath end-stop wall)

// --- Coil-Spring + Cross-Pin Rigid Rocker Lock (弹簧插销版!) ---
S_PIVOT     = -30.0;  // Pivot arc position
PIN_DIA     = 1.75;   // Standard 1.75 mm filament pin (or 1.8 mm steel pin)
PIN_BORE    = 1.95;   // Tightened U-trench width (+0.20 mm on 1.75 mm pin)
ROCKER_BORE = 1.90;   // Tightened rocker bore (+0.15 mm -> crisp zero-slop pivot!)
PIN_LEN     = 22.0;   // Main pivot pin length (r_off in [-11.0, +11.0])

LOCK_H      = 5.2;    // Rocker body width along r_off ([-2.6, +2.6])
LOCK_ANG    = 15.0;   // Full locked angle (+15.0 deg driven permanently by metal coil spring!)

// Blade tang lock window (s_local in [4.2, 11.8] -> handle s in [-21.8, -14.2] when open)
WIN_S0      = 4.2;
WIN_S1      = 11.8;   // 7.6 mm arc length
WIN_H       = 6.0;    // Window height (r_off in [-3.0, +3.0])

// Lock tooth & unlock cam (local to S_PIVOT = -30.0)
S_TOOTH_0   = -20.5;
S_TOOTH_1   = -15.0;  // 5.5 mm long tooth (full vertical wall!)
S_CAM_0     = -40.5;
S_CAM_1     = -33.5;

// Coil Spring + Cross-Pin Drive (Standard Ø4.0 x 7-8 mm Ballpoint-Pen Compression Spring!)
SPR_PIN_DU  = 3.5;    // Cross-pin offset ahead of pivot (s = -26.5 mm, behind Blade A rear tang when open!)
SPR_PIN_DV  = -0.55;  // Cross-pin Z offset at theta=0 -> pin stays inside [-1.64, +1.25] across -3.6..+15 deg!
SPR_S       = S_PIVOT + SPR_PIN_DU; // -26.5 mm
SPR_R_OFF   = -11.4;  // -Y side rail pocket (1.10 mm clear of Blade B channel -8.05, 1.45 mm clear of outer -15.1!)
SPR_POCK_D  = 4.55;   // Bore for standard Ø4.0-4.2 mm ballpoint pen spring
SPR_POCK_Z0 = -6.0;   // Pocket floor (0.8 mm solid outer floor in handle_shell_comp!)
SPR_PIN_LEN = 14.5;   // 14.5 mm piece of 1.75 mm filament (r_off from -12.3 to +2.2)

// --- Pull-Out Coupling Detent (Compliant Spring in Companion Channel, +Y Spine) ---
DET_BLADE_S = 158.0;  // 16 mm behind tip -> handle s = -64.0 when closed
S_DET_COMP  = -(S_TIP_CL - (L_B - DET_BLADE_S)); // -64.0 mm
DET_DEPTH   = 1.30;

// --- Closed-State Retention Detent (Light Bump on Own Channel Bottom T-Lug Track) ---
S_DET_CLOSE  = S_REAR_CL + 9.0; // -85.0 mm (dimple at s_local = 9.0)
CL_DET_DEPTH = 0.60;

// --- Fastener Hardware (Anti-Clog 3-Stage M2 + Anti-Jacking Side-Rail M1.4) ---
// Positions stored in Polar Arc Coords [s, r_off] so they follow the Katana curve exactly!
M2_OWN_ARC = [
    [ -4.6,  14.4],  // Front-top guard ear (+Z)
    [ -4.6, -14.4]   // Front-bottom guard ear (+Z)
];
M2_COMP_ARC = [
    [-11.8,  12.8],  // Front collar shoulder (-Z, +Y)
    [-11.8, -12.8]   // Front collar shoulder (-Z, -Y)
];
M2_INS_TOP_D  = 2.95; // Anti-clog tapered press zone top
M2_INS_BOT_D  = 2.85; // Anti-clog tapered press zone bottom
M2_INS_LEAD_D = 3.25; // 0.50 mm entry self-centering & top flash-trap counterbore
M2_INS_CHIM_D = 2.50; // Bottom 1.10 mm open escape chimney (excess plastic vents out!)
M2_CLEAR_D    = 2.45; // Widened free-clearance bore in shells (zero thread drag!)
M2_HEAD_D     = 5.50; // Fits Ø5.0 mm wide M2x5 flat-head screws
M2_FLANGE_T   = 2.40; // 2.60 mm bite into 3.4 mm septum (zero poke-through!)

// 8x M1.4x6 Side-Rail Self-Tapping Screws (clear of coil spring at [-25.5, -11.4] & all flexures!)
M14_OWN_ARC = [
    [-24.0,  11.8],  // Mid-front top rail
    [-38.0, -11.8],  // Mid-front bottom rail (12.5 mm behind coil spring pocket at -25.5!)
    [-85.0,  12.4],  // Rear-mid top rail (inside Kashira flare)
    [-91.5, -12.4]   // Rear corner bottom rail (4.5 mm behind closed-detent slit!)
];
M14_COMP_ARC = [
    [-48.0,  11.8],  // Mid-rear top rail (clear of pull-out flexure [-82, -61])
    [-56.0, -11.8],  // Mid-rear bottom rail
    [-91.5,  12.4],  // Rear corner top rail (clamps pull-out flexure root!)
    [-85.0, -12.4]   // Rear-mid bottom rail
];
M14_PILOT_D  = 1.20; // Self-tapping pilot bore in septum (+ 0.45 mm burr-relief chamfer!)
M14_CLEAR_D  = 1.90; // Widened free-clearance bore in shells -> ZERO screw-jacking!
M14_HEAD_D   = 3.40; // Fits M1.4 pan/flat heads
M14_FLANGE_T = 3.10; // 2.90 mm bite into 3.4 mm septum!

// --- Front Mating Alignment Lugs / Sockets ---
ALIGN_Y     = 9.6;

// --- Polar Arc Geometry Helpers ---
function arc_ang(s) = (s / R_ARC) * (180 / PI);
function arc_pt(s, r_off = 0) =
    let(a = arc_ang(s), rad = R_ARC - r_off)
    [ rad * sin(a), R_ARC - rad * cos(a) ];

// Move a local object to arc position (s, r_off) aligned tangent to the Katana arc!
module place_on_arc(s, r_off = 0, z = 0) {
    p = arc_pt(s, r_off);
    translate([p[0], p[1], z])
        rotate([0, 0, arc_ang(s)])
            children();
}
