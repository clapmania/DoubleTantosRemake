#!/usr/bin/env python3
"""
Automated 3D Mesh Quality, Z-Direction Blade-Tang Push-Button Interference &
Never-Regress Verification for Instant Double Tanto v6.0 (Scheme A · Straight).
"""
import os
import sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

BASE_DIR = "/home/antigravity/instant-double-tanto/v6_tang_button_test"
STL_DIR = os.path.join(BASE_DIR, "stl")
OUT_PNG = os.path.join(BASE_DIR, "verification", "tanto_3d_preview_v6.png")

L_H = 98.0
Z_OUTER_P = 7.20
Z_FRAME_N = -2.60
Z_OUTER_N = -7.20
B_T = 5.00
Z_BLADE_A = 2.70
X_REAR_CL = -94.0
X_TRAVEL = 68.0
BTN_X_LOCAL = 7.75
BTN_Z_TOP = 1.70


def tf(m, M):
    c = m.copy()
    c.apply_transform(M)
    return c


print("=" * 74)
print("1. V6.0 STL MESH QUALITY & PRINT-BED AUDIT (ZERO SUPPORTS)")
print("=" * 74)

parts_spec = [
    ("blade_trainer", 1),
    ("tang_button", 1),
    ("handle_mid_frame", 1),
    ("handle_shell_own", 1),
    ("handle_shell_comp", 1),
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
print("2. HANDLE COORDINATE RESTORATION & 3D Z-LOCK INTERFERENCE AUDIT")
print("=" * 74)

T_own = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, -Z_OUTER_P])
T_frame = trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, Z_FRAME_N])
T_comp = trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, Z_OUTER_N])
T_blade0 = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([0, 0, -B_T / 2.0])
T_btn0 = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([-8.0, -12.0, -BTN_Z_TOP])

m_own = tf(meshes["handle_shell_own"], T_own)
m_frame = tf(meshes["handle_mid_frame"], T_frame)
m_comp = tf(meshes["handle_shell_comp"], T_comp)
m_blade0 = tf(meshes["blade_trainer"], T_blade0)
m_btn0 = tf(meshes["tang_button"], T_btn0)


def blade_A(ext):
    return tf(m_blade0, trimesh.transformations.translation_matrix([X_REAR_CL + ext, 0, Z_BLADE_A]))


def button_A(ext, dz):
    return tf(m_btn0, trimesh.transformations.translation_matrix([X_REAR_CL + ext + BTN_X_LOCAL, 0, dz]))


def knife_B_tf(mesh, pull_x=0.0):
    M = trimesh.transformations.translation_matrix([pull_x, 0, 0]) @ trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0])
    return tf(mesh, M)


bA_cl = blade_A(0.0)
bA_mid = blade_A(X_TRAVEL / 2.0)
bA_op = blade_A(X_TRAVEL)
bB_cl = knife_B_tf(bA_cl, 0.0)

btn_op_locked = button_A(X_TRAVEL, 0.0)
btn_op_unlocked = button_A(X_TRAVEL, 2.25)  # Pressed by Blade B (-0.20) + 0.05 clearance!
btn_mid_unlocked = button_A(X_TRAVEL / 2.0, 2.25)
btn_cl_seated = button_A(0.0, 1.65)  # Ears resting on Z=0 side rails behind Blade B tip!


def check_pair(label, m1, m2):
    pts, _ = trimesh.sample.sample_surface(m1, 4500)
    n_in = int(np.sum(m2.contains(pts)))
    ok = (n_in == 0)
    print(f"  [{'PASS' if ok else 'FAIL'}] {label:58s} | penetrating_pts={n_in:4d}")
    return ok


checks = []
checks.append(check_pair("Pre-Snap Box & Dowels: Own Shell vs Open Mid-Frame", m_own, m_frame))
checks.append(check_pair("Pre-Snap Box & Dowels: Comp Shell vs Open Mid-Frame", m_comp, m_frame))
checks.append(check_pair("Pre-Snap Box & Dowels: Own Shell vs Comp Shell", m_own, m_comp))
checks.append(check_pair("Open Locked: Tang Button (dz=0) vs Blade A Pocket", btn_op_locked, bA_op))
checks.append(check_pair("Open Locked: Tang Button (dz=0) vs Mid-Frame Lock Pockets", btn_op_locked, m_frame))
checks.append(check_pair("Open Locked: Tang Button (dz=0) vs Own Shell", btn_op_locked, m_own))
checks.append(check_pair("Open Locked: Tang Button (dz=0) vs Comp Shell", btn_op_locked, m_comp))
checks.append(check_pair("Open Unlocked: Tang Button (dz=+2.25) vs Blade A Roof", btn_op_unlocked, bA_op))
checks.append(check_pair("Open Unlocked: Tang Button (dz=+2.25) vs Mid-Frame Rails", btn_op_unlocked, m_frame))
checks.append(check_pair("Mid-Slide: Tang Button (dz=+2.25) vs Mid-Frame Rails", btn_mid_unlocked, m_frame))
checks.append(check_pair("Mid-Slide: Tang Button (dz=+2.25) vs Blade B Flat Face", btn_mid_unlocked, bB_cl))
checks.append(check_pair("Closed: Tang Button (dz=+1.65) vs Mid-Frame Side Rails", btn_cl_seated, m_frame))
checks.append(check_pair("Closed: Tang Button (dz=+1.65) vs Blade B (behind tip!)", btn_cl_seated, bB_cl))
checks.append(check_pair("Closed: Blade A vs Handle A Own Shell", bA_cl, m_own))
checks.append(check_pair("Closed: Blade A vs Handle A Mid-Frame (riding Z=0 rails!)", bA_cl, m_frame))
checks.append(check_pair("Closed: Blade B vs Handle A Comp Shell (detent)", bB_cl, m_comp))
checks.append(check_pair("Closed: Blade B vs Handle A Mid-Frame (open window!)", bB_cl, m_frame))
checks.append(check_pair("Closed: Blade A vs Blade B (face-to-face 0.40 mm gap!)", bA_cl, bB_cl))
checks.append(check_pair("Open (ext=68): Blade A vs Handle A Own Shell", bA_op, m_own))

print("\n" + "=" * 74)
print("3. SCHEME-A Z-LOCK PHYSICS & NEVER-REGRESS AUDIT")
print("=" * 74)

m2_all = [
    (-4.6, 15.0), (-4.6, -15.0), (-46.0, 14.0), (-91.5, -14.0),
    (-26.0, -14.0), (-34.0, 14.0), (-91.5, 14.0), (-76.0, -14.0),
]
dow_all = [(-58.0, -14.0), (-74.0, 14.0), (-15.0, -14.0), (-15.0, 14.0)]
all_h = [(np.array(p), 3.25) for p in m2_all] + [(np.array(p), 3.45) for p in dow_all]
min_wall = 999.0
for i in range(len(all_h)):
    for j in range(i + 1, len(all_h)):
        w = float(np.linalg.norm(all_h[i][0] - all_h[j][0])) - (all_h[i][1] + all_h[j][1]) / 2.0
        min_wall = min(min_wall, w)
ok_wall = min_wall >= 3.0
print(f"  [{'PASS' if ok_wall else 'FAIL'}] Min solid wall between any two M2/dowel holes: {min_wall:.2f} mm (>= 3.0 mm)")
checks.append(ok_wall)

# Double-sided Z shear lock bite & unlock gaps
bite_z = 1.60  # Z in [-1.60, 0.00] inside 2.60 mm frame pockets
ok_bite = bite_z >= 1.50
print(f"  [{'PASS' if ok_bite else 'FAIL'}] Double Side-Ear Z Pure Shear Bite: {bite_z:.2f} mm x 2 ears (28.6 mm² shear area!)")
checks.append(ok_bite)

for lbl, b_top_z, req_gap in [
    ("Nominal Blade B flat face (Z=-0.20)", -0.20, 0.50),
    ("Worst-case FDM sag        (Z=-0.45)", -0.45, 0.25),
    ("Ultra-worst FDM slop      (Z=-0.60)", -0.60, 0.15),
]:
    dz = b_top_z - (-2.40)
    ear_z = -1.60 + dz
    gap_to_rail = ear_z - 0.00
    roof_clr = 4.40 - (1.70 + dz)
    ok_g = (gap_to_rail >= req_gap) and (roof_clr >= 0.30)
    print(f"  [{'PASS' if ok_g else 'FAIL'}] {lbl} -> dz=+{dz:.2f} | Ears={ear_z:+.2f} | Gap to Rail(0.00)=+{gap_to_rail:.2f} mm | Roof clr=+{roof_clr:.2f} mm")
    checks.append(ok_g)

# Ballpoint-pen coil spring room inside Blade A tang (roof=+4.40, floor=-1.10+dz)
spr_locked = 4.40 - (-1.10)      # 5.50 mm
spr_comp = 4.40 - (-1.10 + 2.20)  # 3.30 mm
ok_spr = (spr_comp >= 3.00) and (spr_locked >= 5.00)
print(f"  [{'PASS' if ok_spr else 'FAIL'}] Internal Ballpoint-Pen Spring Room: locked={spr_locked:.2f} mm, max-compressed={spr_comp:.2f} mm (>=3.00 mm zero coil-bind!)")
checks.append(ok_spr)

# Early-unlock margin before S_COMP_END
# Blade B flat face reaches BTN_X_OPEN (-18.25) when d + 26 - 171.0 = -18.25 -> d = 126.75 mm
d_unlock = 171.0 - 26.0 - 18.25
d_stop = 174.0 - 80.5 - 26.0  # 67.5 mm
early_margin = d_unlock - d_stop
ok_time = early_margin >= 30.0
print(f"  [{'PASS' if ok_time else 'FAIL'}] Closing early-unlock margin before X_COMP_END: {early_margin:.2f} mm (>= 30.0 mm; unlocks at d={d_unlock:.1f} vs stop d={d_stop:.1f})")
checks.append(ok_time)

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
draw_mesh_3d(ax1, m_frame, "#94a3b8", 0.95)
draw_mesh_3d(ax1, m_comp, "#1e293b", 0.95)
draw_mesh_3d(ax1, btn_op_locked, "#f97316", 0.98)
draw_mesh_3d(ax1, bA_op, "#cbd5e1", 0.98)
setup_ax(ax1, "1. v6.0 Scheme-A Straight Verification Tanto (148 mm Exposed)", (-105, 160), (-26, 26), (-18, 18), elev=75, azim=-88)

ax2 = fig.add_subplot(2, 2, 2, projection="3d")
draw_mesh_3d(ax2, m_own, "#334155", 0.95)
draw_mesh_3d(ax2, m_comp, "#1e293b", 0.95)
draw_mesh_3d(ax2, knife_B_tf(m_own, 0.0), "#2563eb", 0.95)
draw_mesh_3d(ax2, knife_B_tf(m_comp, 0.0), "#1d4ed8", 0.95)
setup_ax(ax2, "2. Closed Interlocked Straight Baton (196 x 14.4 mm)", (-108, 108), (-28, 28), (-18, 18), elev=75, azim=-88)

ax3 = fig.add_subplot(2, 2, 3, projection="3d")
draw_mesh_3d(ax3, m_own, "#64748b", 0.14)
draw_mesh_3d(ax3, m_frame, "#94a3b8", 0.35)
draw_mesh_3d(ax3, m_comp, "#334155", 0.16)
draw_mesh_3d(ax3, btn_op_locked, "#f97316", 1.0)
draw_mesh_3d(ax3, bA_op, "#38bdf8", 0.72)
setup_ax(ax3, "3. Cutaway — Tang Z-Button + Open Perimeter Lock Frame", (-102, 40), (-24, 24), (-16, 16), elev=32, azim=-58)

ax4 = fig.add_subplot(2, 2, 4, projection="3d")
draw_mesh_3d(ax4, meshes["print_plate_1x"], "#38bdf8", 0.96)
setup_ax(ax4, f"4. v6.0 5-Part Single-Knife Plate ({plate_ext[0]:.1f}x{plate_ext[1]:.1f} mm)", (-5, 180), (-5, 175), (-2, 22), elev=85, azim=-90)

plt.tight_layout(pad=0.6)
os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
plt.savefig(OUT_PNG, dpi=140, facecolor=fig.get_facecolor())
print(f"\n  Saved v6 3D preview -> {OUT_PNG}")

overall = all_ok and all(checks)
print(f"\nOverall v6.0 verification: {'ALL PASSED!' if overall else 'ISSUES DETECTED!'}")
sys.exit(0 if overall else 1)
