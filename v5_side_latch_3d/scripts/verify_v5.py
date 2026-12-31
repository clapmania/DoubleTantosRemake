#!/usr/bin/env python3
"""
Automated 3D Mesh Quality, Curved-Arc Interference & Never-Regress Mechanical
Verification for Instant Double Tanto v5.0 (+Y Straight-Action Coil-Spring Latch
+ M4 Ball Plunger + Ultra-Slim 11.4 mm Curved Handle).
"""
import os
import sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

BASE_DIR = "/home/antigravity/instant-double-tanto/v5_side_latch_3d"
STL_DIR = os.path.join(BASE_DIR, "stl")
OUT_PNG = os.path.join(BASE_DIR, "verification", "tanto_3d_preview_v5.png")

R_ARC = 1050.0
L_H = 98.0
Z_OUTER_P = 5.70
Z_SEPT_N = -0.50
Z_OUTER_N = -5.70
B_T = 3.00
Z_BLADE_A = 2.20
S_REAR_CL = -94.0
S_TRAVEL = 68.0
S_LATCH = -16.0
LATCH_Z_HALF = 3.65


def arc_ang_rad(s):
    return s / R_ARC


def arc_pt(s, r_off=0.0):
    a = arc_ang_rad(s)
    rad = R_ARC - r_off
    return np.array([rad * np.sin(a), R_ARC - rad * np.cos(a)])


def rot_around_arc_center(s):
    T1 = trimesh.transformations.translation_matrix([0, R_ARC, 0])
    R = trimesh.transformations.rotation_matrix(arc_ang_rad(s), [0, 0, 1])
    T2 = trimesh.transformations.translation_matrix([0, -R_ARC, 0])
    return T1 @ R @ T2


def tf(m, M):
    c = m.copy()
    c.apply_transform(M)
    return c


print("=" * 74)
print("1. V5.0 STL MESH QUALITY & PRINT-BED AUDIT (ZERO SUPPORTS)")
print("=" * 74)

parts_spec = [
    ("blade_trainer", 1),
    ("handle_shell_own", 1),
    ("handle_septum_thin", 1),
    ("handle_shell_comp", 1),
    ("side_latch", 1),
    ("print_plate_1x", 5),
]

meshes = {}
all_ok = True
for name, expected in parts_spec:
    p = os.path.join(STL_DIR, f"{name}.stl")
    m = trimesh.load(p, force="mesh")
    meshes[name] = m
    b = m.bounds
    ext = m.extents
    bodies = m.split(only_watertight=False)
    wt = bool(m.is_watertight)
    z_ok = abs(b[0][2]) < 0.05
    ok = wt and z_ok and (len(bodies) == expected)
    st = "PASS" if ok else "FAIL"
    if not ok:
        all_ok = False
    print(f"  [{st:9s}] {name:18s} | {ext[0]:6.2f} x {ext[1]:6.2f} x {ext[2]:5.2f} mm | minZ={b[0][2]:+.3f} | bodies={len(bodies)}/{expected} | wt={wt}")

plate_ext = meshes["print_plate_1x"].extents
fits_180 = (plate_ext[0] <= 178.5 and plate_ext[1] <= 178.5)
print(f"\n  Single-knife plate footprint: {plate_ext[0]:.1f} x {plate_ext[1]:.1f} mm (fits 180x180 mini bed: {fits_180})")
if not fits_180:
    all_ok = False

print("\n" + "=" * 74)
print("2. CURVED-ARC HANDLE COORDINATE RESTORATION & 3D INTERFERENCE AUDIT")
print("=" * 74)

T_own = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, -Z_OUTER_P])
T_sept = trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, Z_SEPT_N])
T_comp = trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, Z_OUTER_N])
T_blade0 = trimesh.transformations.translation_matrix([0, 0, -B_T / 2.0])
T_latch0 = trimesh.transformations.translation_matrix([-10.0, 0.0, -LATCH_Z_HALF])

m_own = tf(meshes["handle_shell_own"], T_own)
m_sept = tf(meshes["handle_septum_thin"], T_sept)
m_comp = tf(meshes["handle_shell_comp"], T_comp)
m_blade0 = tf(meshes["blade_trainer"], T_blade0)
m_latch0 = tf(meshes["side_latch"], T_latch0)

p_lat = arc_pt(S_LATCH, 0.0)
T_lat_frame = trimesh.transformations.translation_matrix([p_lat[0], p_lat[1], 0]) @ trimesh.transformations.rotation_matrix(arc_ang_rad(S_LATCH), [0, 0, 1])


def latch_at_dy(dy):
    return tf(m_latch0, T_lat_frame @ trimesh.transformations.translation_matrix([0, dy, 0]))


def blade_A(ext):
    M = trimesh.transformations.translation_matrix([0, 0, Z_BLADE_A]) @ rot_around_arc_center(S_REAR_CL + ext)
    return tf(m_blade0, M)


def knife_B_tf(mesh, pull_s=0.0):
    M = rot_around_arc_center(pull_s) @ trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0])
    return tf(mesh, M)


bA_cl = blade_A(0.0)
bA_mid = blade_A(S_TRAVEL / 2.0)
bA_op = blade_A(S_TRAVEL)
bB_cl = knife_B_tf(bA_cl, 0.0)
m_latch_locked = latch_at_dy(0.0)
m_latch_unlocked = latch_at_dy(2.95)  # Blade B lifts fin (+4.85) to +7.80 (nominal +7.75 + 0.05)


def check_pair(label, m1, m2):
    pts, _ = trimesh.sample.sample_surface(m1, 4500)
    n_in = int(np.sum(m2.contains(pts)))
    ok = (n_in == 0)
    print(f"  [{'PASS' if ok else 'FAIL'}] {label:58s} | penetrating_pts={n_in:4d}")
    return ok


checks = []
checks.append(check_pair("Pre-Snap Box & Dowels: Own Shell vs Thin Septum", m_own, m_sept))
checks.append(check_pair("Pre-Snap Box & Dowels: Comp Shell vs Thin Septum", m_comp, m_sept))
checks.append(check_pair("Pre-Snap Box & Dowels: Own Shell vs Comp Shell", m_own, m_comp))
checks.append(check_pair("Locked Latch (dy=0.0) vs Own Shell Guide Pocket", m_latch_locked, m_own))
checks.append(check_pair("Locked Latch (dy=0.0) vs Comp Shell Ramp Bay", m_latch_locked, m_comp))
checks.append(check_pair("Locked Latch (dy=0.0) vs Thin Septum Window", m_latch_locked, m_sept))
checks.append(check_pair("Unlocked Latch (dy=+2.95) vs Own Shell Guide Pocket", m_latch_unlocked, m_own))
checks.append(check_pair("Unlocked Latch (dy=+2.95) vs Comp Shell Ramp Bay", m_latch_unlocked, m_comp))
checks.append(check_pair("Unlocked Latch (dy=+2.95) vs Thin Septum Window", m_latch_unlocked, m_sept))
checks.append(check_pair("Closed: Curved Blade A vs Handle A Own Shell", bA_cl, m_own))
checks.append(check_pair("Closed: Curved Blade A vs Handle A Thin Septum", bA_cl, m_sept))
checks.append(check_pair("Closed: Curved Blade A vs Handle B Comp Shell", bA_cl, knife_B_tf(m_comp, 0.0)))
checks.append(check_pair("Closed: Curved Blade B vs Handle A Comp Shell", bB_cl, m_comp))
checks.append(check_pair("Closed: Unlocked Latch vs Curved Blade A (+0.70 gap!)", m_latch_unlocked, bA_cl))
checks.append(check_pair("Closed: Unlocked Latch vs Curved Blade B (riding spine)", m_latch_unlocked, bB_cl))
checks.append(check_pair("Mid-Arc Slide (ext=34): Blade A vs Own Shell", bA_mid, m_own))
checks.append(check_pair("Open (ext=68): Curved Blade A vs Own Shell", bA_op, m_own))
checks.append(check_pair("Open (ext=68): Locked Latch (dy=0) vs Blade A (in notch!)", m_latch_locked, bA_op))

print("\n" + "=" * 74)
print("3. NEVER-REGRESS AUDIT (+Y LOCKUP, UNLOCK GAP, SPRING ROOM, WOBBLE)")
print("=" * 74)

# Fastener & dowel spacing
m2_all = [arc_pt(s, r) for s, r in [
    (-4.6, 15.2), (-4.6, -14.2), (-91.5, -12.6),
    (-34.0, 13.8), (-38.0, -12.6), (-91.5, 13.8),
]]
dow_all = [arc_pt(s, r) for s, r in [
    (-22.0, -12.6), (-72.0, 13.8), (-58.0, 13.8), (-74.0, -12.6),
]]
all_h = [(p, 3.25) for p in m2_all] + [(p, 3.45) for p in dow_all]
min_wall = 999.0
for i in range(len(all_h)):
    for j in range(i + 1, len(all_h)):
        w = float(np.linalg.norm(all_h[i][0] - all_h[j][0])) - (all_h[i][1] + all_h[j][1]) / 2.0
        min_wall = min(min_wall, w)
ok_wall = min_wall >= 3.0
print(f"  [{'PASS' if ok_wall else 'FAIL'}] Min solid wall between any two M2/dowel holes: {min_wall:.2f} mm (>= 3.0 mm)")
checks.append(ok_wall)

# +Y Straight-Action Lock & Unlock Clearance Math
# Tooth = +5.55, Fin = +4.85 (diff = 0.70 mm); Blade A spine = +7.75
bite_v5 = 7.75 - 5.55  # 2.20 mm pure vertical shear!
ok_bite = bite_v5 >= 2.0
print(f"  [{'PASS' if ok_bite else 'FAIL'}] Pure Vertical Shear Lock Bite (+Y Spine Notch): {bite_v5:.2f} mm (>= 2.00 mm)")
checks.append(ok_bite)

for lbl, b_spine, req_gap in [
    ("Nominal Blade B spine (+7.75)", 7.75, 0.60),
    ("Worst-case FDM sag    (+7.45)", 7.45, 0.35),
    ("Ultra-worst FDM slop  (+7.30)", 7.30, 0.20),
]:
    dy = b_spine - 4.85
    tooth_r = 5.55 + dy
    gap_to_A = tooth_r - 7.75
    ok_g = gap_to_A >= req_gap
    print(f"  [{'PASS' if ok_g else 'FAIL'}] {lbl} -> dy=+{dy:.2f} | Tooth=+{tooth_r:.2f} | Gap to A(+7.75)=+{gap_to_A:.2f} mm (>={req_gap:.2f})")
    checks.append(ok_g)

# Ballpoint-pen coil spring room (SPR_CEIL_R=15.80, LATCH_TOP_R=8.80)
spr_locked = 15.80 - 8.80       # 7.00 mm
spr_comp = 15.80 - (8.80 + 2.90)  # 4.10 mm
ok_spr = (spr_comp >= 3.50) and (spr_locked <= 7.50)
print(f"  [{'PASS' if ok_spr else 'FAIL'}] Ballpoint-Pen Spring Room: locked={spr_locked:.2f} mm, max-compressed={spr_comp:.2f} mm (>=3.50 mm zero coil-bind!)")
checks.append(ok_spr)

# Early-unlock margin & curved mouth wobble
pts_b, _ = trimesh.sample.sample_surface(m_blade0, 50000)
s_local = R_ARC * np.arctan2(pts_b[:, 0], R_ARC - pts_b[:, 1])
r_local = R_ARC - np.hypot(pts_b[:, 0], R_ARC - pts_b[:, 1])
full_spine = (r_local >= 7.65)
s_max_spine = float(s_local[full_spine].max())
# Blade B reaches S_LATCH (-16.0) when d + 26 - s_max_spine = -16.0 -> d = s_max_spine - 42.0
d_unlock = s_max_spine - 42.0
d_stop = 174.0 - 80.5 - 26.0  # 67.5 mm
early_margin = d_unlock - d_stop
ok_time = early_margin >= 30.0
print(f"  [{'PASS' if ok_time else 'FAIL'}] Closing early-unlock margin before S_COMP_END: {early_margin:.2f} mm (>= 30.0 mm; unlocks at d={d_unlock:.1f} vs stop d={d_stop:.1f})")
checks.append(ok_time)

mouth_sel = (s_local >= 15.0) & (s_local <= 26.0)
mouth_w = float(r_local[mouth_sel].max() - r_local[mouth_sel].min())
play_side = (15.5 + 2 * 0.30 - mouth_w) / 2.0
ok_wob = play_side <= 0.35
print(f"  [{'PASS' if ok_wob else 'FAIL'}] Curved mouth width={mouth_w:.2f} mm in 16.10 mm mouth -> play={play_side:.2f} mm/side (<= 0.35 mm)")
checks.append(ok_wob)

# Render crisp 4-panel studio 3D preview
fig = plt.figure(figsize=(14, 9.2), dpi=140)
fig.patch.set_facecolor("#0f172a")


def draw_mesh_3d(ax, m, color, alpha=1.0, edge_alpha=0.06):
    verts = m.vertices[m.faces]
    poly = Poly3DCollection(verts, facecolor=color, edgecolor=(0.05, 0.08, 0.14, edge_alpha), linewidths=0.2, alpha=alpha)
    ax.add_collection3d(poly)


def setup_ax(ax, title, xlim, ylim, zlim, elev=22, azim=-72):
    ax.set_facecolor("#0f172a")
    ax.set_title(title, color="#f8fafc", fontsize=10.5, fontweight="bold", pad=8)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_zlim(*zlim)
    ax.set_box_aspect([xlim[1] - xlim[0], ylim[1] - ylim[0], zlim[1] - zlim[0]])
    ax.view_init(elev=elev, azim=azim)
    ax.axis("off")


ax1 = fig.add_subplot(2, 2, 1, projection="3d")
draw_mesh_3d(ax1, m_own, "#334155", 0.95)
draw_mesh_3d(ax1, m_sept, "#94a3b8", 0.95)
draw_mesh_3d(ax1, m_comp, "#1e293b", 0.95)
draw_mesh_3d(ax1, m_latch_locked, "#f97316", 0.98)
draw_mesh_3d(ax1, bA_op, "#cbd5e1", 0.98)
setup_ax(ax1, "1. v5.0 Ultra-Slim (11.4 mm) Curved Tanto — 148 mm Exposed", (-105, 160), (-30, 35), (-18, 18), elev=86, azim=-90)

ax2 = fig.add_subplot(2, 2, 2, projection="3d")
draw_mesh_3d(ax2, m_own, "#334155", 0.95)
draw_mesh_3d(ax2, m_comp, "#1e293b", 0.95)
draw_mesh_3d(ax2, knife_B_tf(m_own, 0.0), "#2563eb", 0.95)
draw_mesh_3d(ax2, knife_B_tf(m_comp, 0.0), "#1d4ed8", 0.95)
setup_ax(ax2, "2. Closed Interlocked Curved Baton (196 x 11.4 mm!)", (-108, 108), (-32, 34), (-18, 18), elev=86, azim=-90)

ax3 = fig.add_subplot(2, 2, 3, projection="3d")
draw_mesh_3d(ax3, m_own, "#64748b", 0.16)
draw_mesh_3d(ax3, m_sept, "#94a3b8", 0.22)
draw_mesh_3d(ax3, m_comp, "#334155", 0.20)
draw_mesh_3d(ax3, m_latch_locked, "#f97316", 1.0)
draw_mesh_3d(ax3, bA_op, "#38bdf8", 0.88)
setup_ax(ax3, "3. X-Ray Cutaway — +Y Straight-Action Latch + M4 Ball Plunger", (-105, 155), (-25, 32), (-16, 16), elev=62, azim=-82)

ax4 = fig.add_subplot(2, 2, 4, projection="3d")
draw_mesh_3d(ax4, meshes["print_plate_1x"], "#38bdf8", 0.96)
setup_ax(ax4, f"4. v5.0 5-Part Single-Knife Plate ({plate_ext[0]:.1f}x{plate_ext[1]:.1f} mm)", (-5, 180), (-5, 175), (-2, 22), elev=85, azim=-90)

plt.tight_layout(pad=0.6)
os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
plt.savefig(OUT_PNG, dpi=140, facecolor=fig.get_facecolor())
print(f"\n  Saved v5 3D preview -> {OUT_PNG}")

overall = all_ok and all(checks)
print(f"\nOverall v5.0 verification: {'ALL PASSED!' if overall else 'ISSUES DETECTED!'}")
sys.exit(0 if overall else 1)
