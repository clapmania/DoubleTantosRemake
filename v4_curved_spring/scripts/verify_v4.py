#!/usr/bin/env python3
"""
Full 3D geometric, curved-arc kinematic, and Never-Regress verification suite
for Instant Double Tanto v4.0 (Marten Curved Katana-Arc & Coil-Spring Pin Edition).
"""
import os
import sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

BASE_DIR = "/home/antigravity/instant-double-tanto/v4_curved_spring"
STL_DIR = os.path.join(BASE_DIR, "stl")
OUT_DIR = os.path.join(BASE_DIR, "verification")
os.makedirs(OUT_DIR, exist_ok=True)

PARTS = [
    "blade_trainer",
    "handle_shell_own",
    "handle_septum",
    "handle_shell_comp",
    "rocker_lock",
    "spring_plunger",
    "print_plate_1x",
]

R_ARC = 1050.0
L_H = 98.0
Z_OUTER_P = 6.8
Z_SEPT_N = -1.7
Z_OUTER_N = -6.8
B_T = 3.0
LOCK_H = 5.2
S_PIVOT = -30.0
S_REAR_CL = -94.0
S_TRAVEL = 68.0
Z_BLADE_A = 1.7 + 3.5 / 2.0  # +3.45 mm
LOCK_ANG = 15.0

def arc_ang_rad(s):
    return s / R_ARC

def arc_pt(s, r_off=0.0):
    a = arc_ang_rad(s)
    rad = R_ARC - r_off
    return np.array([rad * np.sin(a), R_ARC - rad * np.cos(a)])

def tf(m, M):
    c = m.copy()
    c.apply_transform(M)
    return c

def rot_around_arc_center(s):
    T_to_c = trimesh.transformations.translation_matrix([0, -R_ARC, 0])
    T_back = trimesh.transformations.translation_matrix([0, +R_ARC, 0])
    return T_back @ trimesh.transformations.rotation_matrix(arc_ang_rad(s), [0, 0, 1]) @ T_to_c

print("=" * 74)
print("1. V4.0 STL MESH QUALITY & PRINT-BED AUDIT (ZERO SUPPORTS)")
print("=" * 74)

meshes = {}
all_ok = True
for name in PARTS:
    path = os.path.join(STL_DIR, f"{name}.stl")
    m = trimesh.load(path, force="mesh")
    meshes[name] = m
    b = m.bounds
    ext = m.extents
    bodies = m.split(only_watertight=False)
    expected = 6 if name == "print_plate_1x" else 1
    wt = m.is_watertight
    wd = m.is_winding_consistent
    z0_ok = abs(b[0][2]) < 0.05
    b_ok = len(bodies) == expected
    st = "PASS" if (wt and wd and z0_ok and b_ok) else "WARN/FAIL"
    if st != "PASS":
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

m_own = tf(meshes["handle_shell_own"], T_own)
m_sept = tf(meshes["handle_septum"], T_sept)
m_comp = tf(meshes["handle_shell_comp"], T_comp)
m_blade0 = tf(meshes["blade_trainer"], T_blade0)

# Restore rocker_lock.stl (printed at theta=0, translated by [14, 5, 0], extruded along Z=LOCK_H)
# Local (u, v, w) -> handle tangent at S_PIVOT: [u, -w, v]
T_rocker_to_local0 = np.array([
    [1, 0, 0, -14.0],
    [0, 0, 1, -LOCK_H / 2.0],
    [0, 1, 0, -5.0],
    [0, 0, 0, 1.0],
])
m_rocker_local0 = tf(meshes["rocker_lock"], T_rocker_to_local0)

p_piv = arc_pt(S_PIVOT, 0.0)
T_piv_frame = trimesh.transformations.translation_matrix([p_piv[0], p_piv[1], 0]) @ trimesh.transformations.rotation_matrix(arc_ang_rad(S_PIVOT), [0, 0, 1])

def rocker_at_theta(theta_deg):
    # OpenSCAD rotate(theta) in (u, v) = right-hand rotation by -theta around +Y in tangent frame!
    M = T_piv_frame @ trimesh.transformations.rotation_matrix(np.radians(-theta_deg), [0, 1, 0])
    return tf(m_rocker_local0, M)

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
m_rocker_locked = rocker_at_theta(LOCK_ANG)
m_rocker_unlocked = rocker_at_theta(-3.65)

# Spring plunger seated at (SPR_S, SPR_R_OFF, under cross-pin bottom at theta=+15 -> Z=-0.50)
p_spr = arc_pt(-26.5, -11.4)
T_plunger = trimesh.transformations.translation_matrix([p_spr[0], p_spr[1], -0.50]) @ trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([-5.0, -5.0, 0])
m_plunger = tf(meshes["spring_plunger"], T_plunger)

def check_pair(label, m1, m2):
    pts, _ = trimesh.sample.sample_surface(m1, 4500)
    n_in = int(np.sum(m2.contains(pts)))
    ok = (n_in == 0)
    print(f"  [{'PASS' if ok else 'FAIL'}] {label:56s} | penetrating_pts={n_in:4d}")
    return ok

checks = []
checks.append(check_pair("Box Tray: Handle Own Shell vs Septum (45° drop-in)", m_own, m_sept))
checks.append(check_pair("Box Tray: Handle Comp Shell vs Septum (45° drop-in)", m_comp, m_sept))
checks.append(check_pair("Box Tray: Handle Own Shell vs Comp Shell", m_own, m_comp))
checks.append(check_pair("Coil Spring Plunger vs Comp Shell Pocket", m_plunger, m_comp))
checks.append(check_pair("Coil Spring Plunger vs Blade B (zero contact!)", m_plunger, bB_cl))
checks.append(check_pair("Closed: Curved Blade A vs Handle A Own Shell", bA_cl, m_own))
checks.append(check_pair("Closed: Curved Blade A vs Handle A Septum", bA_cl, m_sept))
checks.append(check_pair("Closed: Curved Blade A vs Handle B Comp Shell (detent)", bA_cl, knife_B_tf(m_comp, 0.0)))
checks.append(check_pair("Closed: Curved Blade B vs Handle A Comp Shell", bB_cl, m_comp))
checks.append(check_pair("Closed: Curved Blade A vs Curved Blade B", bA_cl, bB_cl))
checks.append(check_pair("Closed: Unlocked Rocker vs Curved Blade A", m_rocker_unlocked, bA_cl))
checks.append(check_pair("Closed: Unlocked Rocker vs Curved Blade B", m_rocker_unlocked, bB_cl))
checks.append(check_pair("Mid-Arc Slide (ext=34): Blade A vs Own Shell", bA_mid, m_own))
checks.append(check_pair("Open (ext=68): Curved Blade A vs Own Shell", bA_op, m_own))
checks.append(check_pair("Open (ext=68): Locked Rocker (+15°) vs Blade A (window)", m_rocker_locked, bA_op))
checks.append(check_pair("Open (ext=68): Locked Rocker (+15°) vs Own Shell roof", m_rocker_locked, m_own))

print("\n" + "=" * 74)
print("3. NEVER-REGRESS AUDIT (LOCKUP, RETRACTION, TIMING, WOBBLE, SPACING)")
print("=" * 74)

# Fastener spacing
m2_own = [arc_pt(-4.6, 14.4), arc_pt(-4.6, -14.4)]
m2_comp = [arc_pt(-11.8, 12.8), arc_pt(-11.8, -12.8)]
m14_all = [arc_pt(s, r) for s, r in [
    (-24.0, 11.8), (-38.0, -11.8), (-85.0, 12.4), (-91.5, -12.4),
    (-48.0, 11.8), (-56.0, -11.8), (-91.5, 12.4), (-85.0, -12.4),
]]
all_holes = [(p, 2.95) for p in m2_own + m2_comp] + [(p, 1.20) for p in m14_all] + [(p_spr, 4.55)]
min_wall = 999.0
for i in range(len(all_holes)):
    for j in range(i + 1, len(all_holes)):
        wall = float(np.linalg.norm(all_holes[i][0] - all_holes[j][0])) - (all_holes[i][1] + all_holes[j][1]) / 2.0
        min_wall = min(min_wall, wall)
ok_wall = min_wall >= 2.0
print(f"  [{'PASS' if ok_wall else 'FAIL'}] Min septum solid wall between any two bores/spring pocket: {min_wall:.2f} mm (>= 2.0 mm)")
checks.append(ok_wall)

def rocker_extents(theta_deg):
    M = trimesh.transformations.rotation_matrix(np.radians(-theta_deg), [0, 1, 0])
    v = tf(m_rocker_local0, M).vertices
    front = v[v[:, 0] > 4.0]
    rear = v[v[:, 0] < -2.0]
    return float(front[:, 2].max()), float(front[:, 2].min()), float(rear[:, 2].min()), float(rear[:, 2].max())

t_max_lk, _, c_min_lk, _ = rocker_extents(15.0)
bite_full = t_max_lk - 1.95
cam_clr = c_min_lk - (-5.20)
roof_clr = 5.20 - t_max_lk
ok_lk = (bite_full >= 2.40) and (cam_clr >= 0.45) and (roof_clr >= 0.20)
print(f"  [{'PASS' if ok_lk else 'FAIL'}] Coil-Spring Full Lock (+15.0°): Tooth={t_max_lk:+.2f} (bite={bite_full:.2f} mm, roof clr={roof_clr:.2f}), Cam={c_min_lk:+.2f} (wall clr={cam_clr:.2f})")
checks.append(ok_lk)

for lbl, zb, req in [
    ("Worst-case rigid wall (Blade B Z_top=-2.20)", -2.20, 0.80),
    ("Ultra-worst FDM slop  (Blade B Z_top=-2.45)", -2.45, 0.55),
    ("Nominal centered      (Blade B Z_top=-1.95)", -1.95, 0.80),
]:
    best_th = LOCK_ANG
    for th in np.linspace(-6.0, LOCK_ANG, 421):
        if rocker_extents(th)[2] <= zb:
            best_th = th
            break
    tmax, fmin, cmin, rmax = rocker_extents(best_th)
    gap = 1.70 - tmax
    ok_g = (gap >= req) and (fmin >= -1.75) and (rmax <= 1.68)
    print(f"  [{'PASS' if ok_g else 'FAIL'}] {lbl} -> theta={best_th:+5.2f}° | Tooth={tmax:+.2f} | Gap to A(+1.70)={gap:+.2f} mm (>={req:.2f})")
    checks.append(ok_g)

# Closing early-unlock margin & mouth wobble (measured in arc coords!)
pts_b, _ = trimesh.sample.sample_surface(m_blade0, 50000)
# Convert blade pts to polar arc coords (s_local, r_off)
s_local = R_ARC * np.arctan2(pts_b[:, 0], R_ARC - pts_b[:, 1])
r_local = R_ARC - np.hypot(pts_b[:, 0], R_ARC - pts_b[:, 1])
flat_b = (pts_b[:, 2] < -1.45) & (r_local >= -2.6) & (r_local <= 1.0)
s_max_flat = float(s_local[flat_b].max())
d_unlock = s_max_flat - 66.5  # reaches -40.5 when d + 26 - s_max_flat = -40.5
d_stop = 174.0 - 80.5 - 26.0  # 67.5 mm
early_margin = d_unlock - d_stop
ok_time = early_margin >= 8.0
print(f"  [{'PASS' if ok_time else 'FAIL'}] Closing early-unlock margin before S_COMP_END: {early_margin:.2f} mm (>= 8.0 mm; unlocks at d={d_unlock:.1f} vs stop d={d_stop:.1f})")
checks.append(ok_time)

mouth_sel = (s_local >= 14.0) & (s_local <= 26.0)
mouth_w = float(r_local[mouth_sel].max() - r_local[mouth_sel].min())
play_side = (15.6 + 2 * 0.25 - mouth_w) / 2.0
ok_wob = play_side <= 0.35
print(f"  [{'PASS' if ok_wob else 'FAIL'}] Curved mouth width={mouth_w:.2f} mm in 16.10 mm curved mouth -> play={play_side:.2f} mm/side (<= 0.35 mm)")
checks.append(ok_wob)

# Render crisp 4-panel studio 3D STL preview + 4-panel cutaway!
fig = plt.figure(figsize=(14, 9.2), dpi=140)
fig.patch.set_facecolor("#0f172a")

def draw_mesh_3d(ax, m, color, alpha=1.0, edge_alpha=0.06):
    verts = m.vertices[m.faces]
    poly = Poly3DCollection(verts, facecolor=color, edgecolor=(0.05, 0.08, 0.14, edge_alpha), linewidths=0.2, alpha=alpha)
    ax.add_collection3d(poly)

def setup_ax(ax, title, xlim, ylim, zlim, elev=22, azim=-72):
    ax.set_facecolor("#0f172a")
    ax.set_title(title, color="#f8fafc", fontsize=10.5, fontweight="bold", pad=8)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_zlim(*zlim)
    ax.set_box_aspect([xlim[1]-xlim[0], ylim[1]-ylim[0], zlim[1]-zlim[0]])
    ax.view_init(elev=elev, azim=azim)
    ax.axis("off")

ax1 = fig.add_subplot(2, 2, 1, projection="3d")
draw_mesh_3d(ax1, m_own, "#334155", 0.95)
draw_mesh_3d(ax1, m_sept, "#64748b", 0.95)
draw_mesh_3d(ax1, m_comp, "#1e293b", 0.95)
draw_mesh_3d(ax1, bA_op, "#cbd5e1", 1.0)
setup_ax(ax1, "1. v4.0 Curved Katana-Arc Short Tanto (148 mm Exposed, R=1050 mm)", (-102, 154), (-22, 30), (-12, 12), 82, -90)

ax2 = fig.add_subplot(2, 2, 2, projection="3d")
draw_mesh_3d(ax2, m_own, "#334155", 0.95)
draw_mesh_3d(ax2, m_sept, "#64748b", 0.95)
draw_mesh_3d(ax2, m_comp, "#1e293b", 0.95)
draw_mesh_3d(ax2, knife_B_tf(m_own, 0), "#3b82f6", 0.92)
draw_mesh_3d(ax2, knife_B_tf(m_sept, 0), "#60a5fa", 0.92)
draw_mesh_3d(ax2, knife_B_tf(m_comp, 0), "#2563eb", 0.92)
setup_ax(ax2, "2. Closed Interlocked Curved Katana Baton (196 mm Seamless Arc!)", (-102, 102), (-22, 28), (-12, 12), 82, -90)

ax3 = fig.add_subplot(2, 2, 3, projection="3d")
draw_mesh_3d(ax3, m_sept, "#64748b", 0.85)
draw_mesh_3d(ax3, m_comp, "#1e293b", 0.95)
draw_mesh_3d(ax3, m_rocker_locked, "#f97316", 1.0)
draw_mesh_3d(ax3, m_plunger, "#eab308", 1.0)
draw_mesh_3d(ax3, bA_op, "#38bdf8", 0.85)
setup_ax(ax3, "3. Internal Cutaway — Rigid Coil-Spring Rocker + Side Pen-Spring Plunger", (-102, 154), (-22, 30), (-12, 12), 70, -82)

ax4 = fig.add_subplot(2, 2, 4, projection="3d")
draw_mesh_3d(ax4, meshes["print_plate_1x"], "#38bdf8", 0.95)
setup_ax(ax4, f"4. v4.0 Single-Knife Print Plate ({plate_ext[0]:.1f}x{plate_ext[1]:.1f} mm — Fits 180x180!)", (-5, 182), (-5, 175), (0, 20), 86, -90)

plt.tight_layout()
preview_path = os.path.join(OUT_DIR, "tanto_3d_preview_v4.png")
plt.savefig(preview_path, dpi=150, facecolor=fig.get_facecolor())
print(f"\n  Saved v4 3D preview -> {preview_path}")

print("\nOverall v4.0 verification:", "ALL PASSED!" if (all_ok and all(checks)) else "ISSUES DETECTED!")
sys.exit(0 if (all_ok and all(checks)) else 1)
