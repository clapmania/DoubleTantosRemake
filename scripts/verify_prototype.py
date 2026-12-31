#!/usr/bin/env python3
"""
Verify watertightness, bounding boxes, single-component integrity, 3D clearances,
and M2/M1.4 fastener margins for the Marten-Reference Curved Short Tanto prototype.
"""
import os
import sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

STL_DIR = "/home/antigravity/instant-double-tanto/stl"
OUT_DIR = "/home/antigravity/instant-double-tanto/verification"
os.makedirs(OUT_DIR, exist_ok=True)

PARTS = [
    "blade_trainer",
    "handle_shell_own",
    "handle_septum",
    "handle_shell_comp",
    "rocker_lock",
    "print_plate_1x",
]

print("=" * 72)
print("1. STL MESH QUALITY & PRINT-BED AUDIT")
print("=" * 72)

meshes = {}
all_ok = True
for name in PARTS:
    path = os.path.join(STL_DIR, f"{name}.stl")
    if not os.path.exists(path):
        print(f"  [FAIL] Missing: {path}")
        all_ok = False
        continue
    m = trimesh.load(path, force="mesh")
    meshes[name] = m
    bounds = m.bounds
    ext = m.extents
    bodies = m.split(only_watertight=False)
    expected_bodies = 5 if name == "print_plate_1x" else 1
    wt = m.is_watertight
    wd = m.is_winding_consistent
    z0_ok = abs(bounds[0][2]) < 0.05
    body_ok = len(bodies) == expected_bodies
    status = "PASS" if (wt and wd and z0_ok and body_ok) else "WARN/FAIL"
    if status != "PASS":
        all_ok = False
    print(
        f"  [{status:9s}] {name:18s} | {ext[0]:6.2f} x {ext[1]:5.2f} x {ext[2]:5.2f} mm "
        f"| minZ={bounds[0][2]:+.3f} | bodies={len(bodies)}/{expected_bodies} "
        f"| watertight={wt} | vol={m.volume/1000:.2f} cm3"
    )

if "print_plate_1x" in meshes:
    vol_1x = meshes["print_plate_1x"].volume / 1000.0
    mass_2x_est = vol_1x * 2 * 1.24 * 0.55
    plate_ext = meshes["print_plate_1x"].extents
    print(f"\n  Estimated PLA/PETG mass (pair of 2 knives, 4 walls / 25% gyroid): ~{mass_2x_est:.0f} g")
    print(f"  Single-knife print plate footprint: {plate_ext[0]:.1f} x {plate_ext[1]:.1f} mm (fits 180x180 mini bed: {plate_ext[0] <= 178 and plate_ext[1] <= 178})")

print("\n" + "=" * 72)
print("2. EXACT COORDINATE & INTERFERENCE CROSS-SECTION VERIFICATION")
print("=" * 72)

L_H = 96.0
Z_OUTER_P = 6.8
Z_SEPT_N = -1.7
Z_OUTER_N = -6.8
B_T = 3.0
LOCK_H = 5.2
X_PIVOT = -30.0
X_REAR_CL = -92.5
S_TRAVEL = 66.5
Z_BLADE_A = 1.7 + 3.5 / 2.0  # +3.45 mm

def inv_tf(mesh, mat):
    m = mesh.copy()
    m.apply_transform(mat)
    return m

T_own = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([-L_H, 0, -Z_OUTER_P])
T_sept = trimesh.transformations.translation_matrix([-L_H, 0, Z_SEPT_N])
T_comp = trimesh.transformations.translation_matrix([-L_H, 0, Z_OUTER_N])
T_blade_local = trimesh.transformations.translation_matrix([0, 0, -B_T / 2.0])
T_rocker = np.array([
    [1, 0, 0, -65.0 + X_PIVOT],
    [0, 0, 1, -LOCK_H / 2.0],
    [0, 1, 0, -5.0],
    [0, 0, 0, 1.0],
])

m_own = inv_tf(meshes["handle_shell_own"], T_own)
m_sept = inv_tf(meshes["handle_septum"], T_sept)
m_comp = inv_tf(meshes["handle_shell_comp"], T_comp)
m_blade0 = inv_tf(meshes["blade_trainer"], T_blade_local)
m_rocker_locked = inv_tf(meshes["rocker_lock"], T_rocker)

T_piv_to_0 = trimesh.transformations.translation_matrix([-X_PIVOT, 0, 0])
T_piv_back = trimesh.transformations.translation_matrix([X_PIVOT, 0, 0])
T_unlock = T_piv_back @ trimesh.transformations.rotation_matrix(np.radians(15.0 - (-3.65)), [0, 1, 0]) @ T_piv_to_0
m_rocker_rigid_only = m_rocker_locked.slice_plane(plane_origin=[-40.6, 0, 0], plane_normal=[1, 0, 0], cap=True)
m_rocker_unlocked = inv_tf(m_rocker_rigid_only, T_unlock)

print("  Restored Handle Coordinate Bounds Check:")
for lbl, m in [
    ("handle_shell_own ", m_own),
    ("handle_septum    ", m_sept),
    ("handle_shell_comp", m_comp),
    ("rocker (locked)  ", m_rocker_locked),
    ("rocker (unlocked)", m_rocker_unlocked),
]:
    b = m.bounds
    print(f"    {lbl}: X=[{b[0][0]:6.2f}, {b[1][0]:6.2f}]  Y=[{b[0][1]:6.2f}, {b[1][1]:6.2f}]  Z=[{b[0][2]:6.2f}, {b[1][2]:6.2f}]")

def plot_section(ax, mesh, plane_origin, plane_normal, axis_map, color, alpha=0.45, lw=1.2, label=None):
    sec = mesh.section(plane_origin=plane_origin, plane_normal=plane_normal)
    if sec is None:
        return
    first = True
    for entity in sec.discrete:
        xs = entity[:, axis_map[0]]
        ys = entity[:, axis_map[1]]
        ax.fill(xs, ys, color=color, alpha=alpha, edgecolor=color, linewidth=lw, label=label if first else None)
        first = False

def blade_A(ext):
    return inv_tf(m_blade0, trimesh.transformations.translation_matrix([X_REAR_CL + ext, 0, Z_BLADE_A]))

def rotate_Y_180_translate(mesh, dx):
    T = trimesh.transformations.translation_matrix([dx, 0, 0]) @ trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0])
    return inv_tf(mesh, T)

fig, axes = plt.subplots(5, 1, figsize=(13, 17.5), dpi=140)
fig.patch.set_facecolor("#0f172a")

for ax in axes:
    ax.set_facecolor("#1e293b")
    ax.tick_params(colors="#cbd5e1", labelsize=9)
    for sp in ax.spines.values():
        sp.set_color("#475569")
    ax.grid(True, color="#334155", linewidth=0.5, linestyle="--", alpha=0.6)
    ax.set_aspect("equal")

# Panel 1: X-Z plane (Y = 0), CLOSED (d = 0)
ax = axes[0]
ax.set_title("1. X-Z Cutaway (Y = 0) — CLOSED (d = 0 mm): Curved Short Tantos Hidden, Rockers Held UNLOCKED", color="#f8fafc", fontsize=11, fontweight="bold")
bA_cl = blade_A(0.0)
bB_cl = rotate_Y_180_translate(bA_cl, 0.0)
plot_section(ax, m_own,  [0,0,0], [0,1,0], (0,2), "#64748b", 0.55, 1.0, "Handle A")
plot_section(ax, m_sept, [0,0,0], [0,1,0], (0,2), "#94a3b8", 0.65, 1.0)
plot_section(ax, m_comp, [0,0,0], [0,1,0], (0,2), "#475569", 0.55, 1.0)
plot_section(ax, rotate_Y_180_translate(m_own, 0),  [0,0,0], [0,1,0], (0,2), "#3b82f6", 0.25, 0.8, "Handle B")
plot_section(ax, rotate_Y_180_translate(m_sept, 0), [0,0,0], [0,1,0], (0,2), "#60a5fa", 0.30, 0.8)
plot_section(ax, rotate_Y_180_translate(m_comp, 0), [0,0,0], [0,1,0], (0,2), "#2563eb", 0.25, 0.8)
plot_section(ax, bA_cl, [0,0,0], [0,1,0], (0,2), "#38bdf8", 0.75, 1.2, "Blade A (+Z)")
plot_section(ax, bB_cl, [0,0,0], [0,1,0], (0,2), "#a78bfa", 0.75, 1.2, "Blade B (-Z)")
plot_section(ax, m_rocker_unlocked, [0,0,0], [0,1,0], (0,2), "#f59e0b", 0.90, 1.3, "Rocker Lock (Unlocked)")
plot_section(ax, rotate_Y_180_translate(m_rocker_unlocked, 0), [0,0,0], [0,1,0], (0,2), "#fbbf24", 0.90, 1.3)
ax.set_xlim(-100, 100)
ax.set_ylim(-11, 11)
ax.set_xlabel("X (mm)", color="#cbd5e1")
ax.set_ylabel("Z (mm)", color="#cbd5e1")
ax.legend(loc="upper right", fontsize=8, facecolor="#0f172a", labelcolor="#e2e8f0", ncol=5)

# Panel 2: X-Z plane (Y = 0), OPEN & LOCKED (ext = 66.5 mm -> 151 mm exposed!)
ax = axes[1]
ax.set_title("2. X-Z Cutaway (Y = 0) — OPEN & LOCKED (ext = 66.5 mm): 151 mm Exposed Long-Reach Tanto (1.57× Handle!)", color="#f8fafc", fontsize=11, fontweight="bold")
bA_op = blade_A(S_TRAVEL)
plot_section(ax, m_own,  [0,0,0], [0,1,0], (0,2), "#64748b", 0.55, 1.0, "Handle A Shells")
plot_section(ax, m_sept, [0,0,0], [0,1,0], (0,2), "#94a3b8", 0.65, 1.0, "Septum")
plot_section(ax, m_comp, [0,0,0], [0,1,0], (0,2), "#475569", 0.55, 1.0)
plot_section(ax, bA_op,  [0,0,0], [0,1,0], (0,2), "#38bdf8", 0.75, 1.2, "Blade A (151 mm Exposed)")
plot_section(ax, m_rocker_locked, [0,0,0], [0,1,0], (0,2), "#22c55e", 0.90, 1.4, "Rocker Lock (LOCKED +12.5°)")
ax.set_xlim(-100, 158)
ax.set_ylim(-11, 11)
ax.set_xlabel("X (mm)", color="#cbd5e1")
ax.set_ylabel("Z (mm)", color="#cbd5e1")
ax.legend(loc="upper right", fontsize=8, facecolor="#0f172a", labelcolor="#e2e8f0", ncol=4)

# Panel 3: X-Y plane (Z = -3.45, Companion Channel), CLOSED
ax = axes[2]
ax.set_title("3. X-Y Cutaway (Z = -3.45 mm, Companion Channel) — 177 mm Long Tanto Seated Deep to -84.5 mm", color="#f8fafc", fontsize=11, fontweight="bold")
plot_section(ax, m_comp, [0,0,-3.45], [0,0,1], (0,1), "#475569", 0.65, 1.0, "Companion Shell & Flexure Spring")
plot_section(ax, bB_cl,  [0,0,-3.45], [0,0,1], (0,1), "#a78bfa", 0.75, 1.2, "177 mm Blade B (Inside Sheath)")
ax.set_xlim(-100, 25)
ax.set_ylim(-20, 20)
ax.set_xlabel("X (mm)", color="#cbd5e1")
ax.set_ylabel("Y (mm)", color="#cbd5e1")
ax.legend(loc="upper right", fontsize=8, facecolor="#0f172a", labelcolor="#e2e8f0", ncol=2)

# Panel 4: X-Y plane (Z = +3.45, Own Blade Channel), OPEN
ax = axes[3]
ax.set_title("4. X-Y Cutaway (Z = +3.45 mm, Own Channel) — 151 mm Exposed Full-Width Tanto (0.30 mm/side Zero-Wobble!)", color="#f8fafc", fontsize=11, fontweight="bold")
plot_section(ax, m_own,  [0,0,+3.45], [0,0,1], (0,1), "#64748b", 0.65, 1.0, "Own Shell (Guard Ears + Closed Flexure)")
plot_section(ax, bA_op,  [0,0,+3.45], [0,0,1], (0,1), "#38bdf8", 0.75, 1.2, "151 mm Exposed Blade A")
ax.set_xlim(-100, 158)
ax.set_ylim(-20, 20)
ax.set_xlabel("X (mm)", color="#cbd5e1")
ax.set_ylabel("Y (mm)", color="#cbd5e1")
ax.legend(loc="upper right", fontsize=8, facecolor="#0f172a", labelcolor="#e2e8f0", ncol=2)

# Panel 5: X-Y plane (Z = 0.0, Central Septum) — Clamshell Box + Anti-Clog M2 + Side-Rail M1.4
ax = axes[4]
ax.set_title("5. X-Y Cutaway (Z = 0.0 mm, Clamshell Septum) — 8× Snap V-Grooves + 4× Anti-Clog M2 + 8× Side M1.4", color="#f8fafc", fontsize=11, fontweight="bold")
plot_section(ax, m_sept, [0,0,0.0], [0,0,1], (0,1), "#94a3b8", 0.65, 1.0, "Central Septum (Nested in Box)")
m2_own = [(-4.6, 14.2), (-4.6, -14.2)]
m2_comp = [(-11.8, 12.6), (-11.8, -12.6)]
m14_all = [(-24.0, 11.8), (-24.0, -11.8), (-83.0, 12.4), (-89.5, -12.4),
           (-54.0, 11.8), (-54.0, -11.8), (-90.0, 12.4), (-83.0, -12.4)]
for x, y in m2_own:
    ax.plot(x, y, "o", color="#38bdf8", markersize=7, fillstyle="none", markeredgewidth=1.8)
for x, y in m2_comp:
    ax.plot(x, y, "o", color="#a78bfa", markersize=7, fillstyle="none", markeredgewidth=1.8)
for x, y in m14_all:
    ax.plot(x, y, "s", color="#f59e0b", markersize=6, fillstyle="none", markeredgewidth=1.6)
ax.plot([], [], "o", color="#38bdf8", fillstyle="none", markeredgewidth=1.8, label="Anti-Clog M2×2×3 Guard Ear (+Z, ×2)")
ax.plot([], [], "o", color="#a78bfa", fillstyle="none", markeredgewidth=1.8, label="Anti-Clog M2×2×3 Collar (-Z, ×2)")
ax.plot([], [], "s", color="#f59e0b", fillstyle="none", markeredgewidth=1.6, label="Anti-Jacking M1.4×6 Side-Rail (×8)")
ax.set_xlim(-100, 10)
ax.set_ylim(-20, 20)
ax.set_xlabel("X (mm)", color="#cbd5e1")
ax.set_ylabel("Y (mm)", color="#cbd5e1")
ax.legend(loc="upper right", fontsize=8, facecolor="#0f172a", labelcolor="#e2e8f0", ncol=2)

plt.tight_layout()
out_img = os.path.join(OUT_DIR, "engineering_cutaways.png")
plt.savefig(out_img, dpi=150, facecolor=fig.get_facecolor())
print(f"\n  Saved engineering cutaway verification plot -> {out_img}")

print("\n" + "=" * 72)
print("3. 3D INTERFERENCE / CLEARANCE CHECKS (trimesh.collision)")
print("=" * 72)

def check_pair(label, m1, m2, expect_collision=False):
    pts, _ = trimesh.sample.sample_surface(m1, 4000)
    inside = m2.contains(pts)
    n_in = int(np.sum(inside))
    ok = (n_in > 0) if expect_collision else (n_in == 0)
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {label:55s} | penetrating_pts={n_in:4d} (expected {'YES' if expect_collision else 'NO'})")
    return ok

checks = []
checks.append(check_pair("Clamshell Box: Handle Own Shell vs Septum (snap seated)", m_own, m_sept, expect_collision=False))
checks.append(check_pair("Clamshell Box: Handle Comp Shell vs Septum (snap seated)", m_comp, m_sept, expect_collision=False))
checks.append(check_pair("Clamshell Box: Handle Own Shell vs Comp Shell (Z=0 gap)", m_own, m_comp, expect_collision=False))
checks.append(check_pair("Closed: Blade A vs Handle A Own Shell", bA_cl, m_own, expect_collision=False))
checks.append(check_pair("Closed: Blade A vs Handle A Septum", bA_cl, m_sept, expect_collision=False))
checks.append(check_pair("Closed: Blade A vs Handle B Comp Shell (detent engaged)", bA_cl, rotate_Y_180_translate(m_comp, 0), expect_collision=False))
checks.append(check_pair("Closed: Blade B vs Handle A Comp Shell", bB_cl, m_comp, expect_collision=False))
checks.append(check_pair("Closed: Blade A vs Blade B (zero cross-channel contact)", bA_cl, bB_cl, expect_collision=False))
checks.append(check_pair("Closed: Unlocked Rocker vs Blade A (free slide)", m_rocker_unlocked, bA_cl, expect_collision=False))
checks.append(check_pair("Closed: Unlocked Rocker vs Blade B (cam tangent)", m_rocker_unlocked, bB_cl, expect_collision=False))
checks.append(check_pair("Mid-Slide (ext=33): Blade A vs Handle A Own Shell", blade_A(33.0), m_own, expect_collision=False))
checks.append(check_pair("Open (ext=66.5): Blade A vs Handle A Own Shell", bA_op, m_own, expect_collision=False))
checks.append(check_pair("Open (ext=66.5): Locked Rocker Tooth vs Blade A (window)", m_rocker_locked, bA_op, expect_collision=False))
checks.append(check_pair("Open (ext=66.5): Locked Rocker (+15°) vs Own Shell roof", m_rocker_locked, m_own, expect_collision=False))

print("\n" + "=" * 72)
print("4. FASTENER SPACING AUDIT (4x Front Anti-Clog M2 + 8x Side-Rail M1.4)")
print("=" * 72)
all_holes = [(p, 2.95) for p in m2_own + m2_comp] + [(p, 1.20) for p in m14_all]
min_wall = 999.0
for i in range(len(all_holes)):
    for j in range(i + 1, len(all_holes)):
        (x1, y1), d1 = all_holes[i]
        (x2, y2), d2 = all_holes[j]
        wall = np.hypot(x1 - x2, y1 - y2) - (d1 + d2) / 2.0
        min_wall = min(min_wall, wall)
fastener_ok = min_wall >= 2.0
print(f"  [{'PASS' if fastener_ok else 'FAIL'}] Min septum solid wall between any two fastener bores: {min_wall:.2f} mm (>= 2.0 mm)")
checks.append(fastener_ok)

print("\n" + "=" * 72)
print("5. NEVER-REGRESS AUDIT: OPEN LOCKUP (+CREEP), RETRACTION, WOBBLE")
print("=" * 72)

LOCK_ANG = 15.0
def rocker_extents_at_theta(theta_deg):
    d_ang = LOCK_ANG - theta_deg
    M = T_piv_back @ trimesh.transformations.rotation_matrix(np.radians(d_ang), [0, 1, 0]) @ T_piv_to_0
    mr = inv_tf(m_rocker_rigid_only, M)
    v = mr.vertices
    front = v[v[:, 0] > X_PIVOT + 4.0]
    rear = v[v[:, 0] < X_PIVOT - 2.0]
    return float(front[:, 2].max()), float(front[:, 2].min()), float(rear[:, 2].min()), float(rear[:, 2].max())

# 5a. Full locked (+15.0 deg) AND PLA-crept (+11.0 deg) open lockup guard!
t_max_lk, _, c_min_lk, _ = rocker_extents_at_theta(15.0)
t_max_cr, _, _, _ = rocker_extents_at_theta(11.0)
lock_pen_nom = t_max_lk - (Z_BLADE_A - B_T / 2.0)  # vs nominal Blade A bottom (+1.95)
lock_pen_creep = t_max_cr - (Z_BLADE_A - B_T / 2.0)
cam_wall_clr = c_min_lk - (-5.20)
roof_clr = 5.20 - t_max_lk
ok_lock_pen = lock_pen_nom >= 2.40
ok_creep_pen = lock_pen_creep >= 1.70
ok_cam_wall = cam_wall_clr >= 0.45
ok_roof_clr = roof_clr >= 0.20
print(f"  [{'PASS' if ok_lock_pen else 'FAIL'}] Full Locked (+15.0°): Tooth Z_max={t_max_lk:+.2f} mm -> bite into Blade A = {lock_pen_nom:.2f} mm (>= 2.40 mm)")
print(f"  [{'PASS' if ok_creep_pen else 'FAIL'}] Crept Locked (+11.0°, -4° PLA creep): Tooth Z_max={t_max_cr:+.2f} mm -> bite = {lock_pen_creep:.2f} mm (>= 1.70 mm)")
print(f"  [{'PASS' if ok_cam_wall else 'FAIL'}] Full Locked (+15.0°): Cam Z_min={c_min_lk:+.2f} mm -> clearance to -5.20 mm wall = {cam_wall_clr:.2f} mm (>= 0.45 mm)")
print(f"  [{'PASS' if ok_roof_clr else 'FAIL'}] Full Locked (+15.0°): Tooth roof clearance to +5.20 mm Own Shell = {roof_clr:.2f} mm (>= 0.20 mm)")
checks.extend([ok_lock_pen, ok_creep_pen, ok_cam_wall, ok_roof_clr])

# 5b. Worst-case channel-play unlock: Blade B pushed hard against -5.20 mm outer wall (Z_B_top = -2.20 mm)
for lbl, z_b_top, req_gap in [
    ("Worst-case rigid wall (Blade B Z_top=-2.20)", -2.20, 0.80),
    ("Ultra-worst FDM slop  (Blade B Z_top=-2.45)", -2.45, 0.55),
    ("Nominal centered      (Blade B Z_top=-1.95)", -1.95, 0.80),
]:
    best_th = LOCK_ANG
    for th in np.linspace(-6.0, LOCK_ANG, 421):
        _, _, c_min, _ = rocker_extents_at_theta(th)
        if c_min <= z_b_top:
            best_th = th
            break
    t_max, f_min, c_min, r_max = rocker_extents_at_theta(best_th)
    gap_to_A = 1.70 - t_max
    ok_gap = (gap_to_A >= req_gap) and (f_min >= -1.75) and (r_max <= 1.68)
    print(f"  [{'PASS' if ok_gap else 'FAIL'}] {lbl} -> theta={best_th:+5.2f}° | Tooth Z_max={t_max:+.2f} | Gap to BladeA(+1.70)={gap_to_A:+.2f} mm (>={req_gap:.2f})")
    checks.append(ok_gap)

# 5c. Closing timing margin
pts_b, _ = trimesh.sample.sample_surface(m_blade0, 50000)
flat_b = pts_b[(pts_b[:, 2] < -1.45) & (pts_b[:, 1] >= -2.6) & (pts_b[:, 1] <= 1.0)]
x_max_flat_local = float(flat_b[:, 0].max())
d_unlock = x_max_flat_local - 66.5
d_stop = 177.0 - 85.0 - 26.0
early_margin = d_unlock - d_stop
ok_timing = early_margin >= 8.0
print(f"  [{'PASS' if ok_timing else 'FAIL'}] Closing early-unlock margin before X_COMP_END: {early_margin:.2f} mm (>= 8.0 mm; unlocks at d={d_unlock:.1f} vs stop d={d_stop:.1f})")
checks.append(ok_timing)

# 5d. Deployed Mouth Wobble Audit
mouth_pts = pts_b[(pts_b[:, 0] >= 14.0) & (pts_b[:, 0] <= 26.0)]
blade_mouth_w = float(mouth_pts[:, 1].max() - mouth_pts[:, 1].min())
chan_mouth_w = 15.6 + 2 * 0.25
mouth_play_per_side = (chan_mouth_w - blade_mouth_w) / 2.0
ok_wobble = mouth_play_per_side <= 0.35
print(f"  [{'PASS' if ok_wobble else 'FAIL'}] Deployed blade mouth width={blade_mouth_w:.2f} mm in {chan_mouth_w:.2f} mm mouth -> play={mouth_play_per_side:.2f} mm/side (<= 0.35 mm)")
checks.append(ok_wobble)

print("\nOverall verification:", "ALL PASSED!" if (all_ok and all(checks)) else "ISSUES DETECTED — REVIEW ABOVE!")
sys.exit(0 if (all_ok and all(checks)) else 1)
