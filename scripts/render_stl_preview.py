#!/usr/bin/env python3
"""
Render studio-shaded 3D perspective previews directly from the ACTUAL exported
Marten-Reference Curved Short Tanto STL meshes.
"""
import os
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

STL_DIR = "/home/antigravity/instant-double-tanto/stl"
OUT_IMG = "/home/antigravity/instant-double-tanto/verification/tanto_3d_preview.png"

L_H = 96.0
Z_OUTER_P = 8.4
Z_SEPT_N = -1.7
Z_OUTER_N = -8.4
B_T = 3.1
LOCK_H = 5.2
X_PIVOT = -32.0
X_REAR_CL = -82.0
S_TRAVEL = 54.0
Z_BLADE_A = 3.55

def load_in_handle(name, mat):
    m = trimesh.load(os.path.join(STL_DIR, f"{name}.stl"), force="mesh")
    m.apply_transform(mat)
    return m

T_own = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([-L_H, 0, -Z_OUTER_P])
T_sept = trimesh.transformations.translation_matrix([-L_H, 0, Z_SEPT_N])
T_comp = trimesh.transformations.translation_matrix([-L_H, 0, Z_OUTER_N])
T_blade0 = trimesh.transformations.translation_matrix([0, 0, -B_T / 2.0])
T_rocker = np.array([
    [1, 0, 0, -48.0 + X_PIVOT],
    [0, 0, 1, -LOCK_H / 2.0],
    [0, 1, 0, -5.0],
    [0, 0, 0, 1.0],
])

m_own = load_in_handle("handle_shell_own", T_own)
m_sept = load_in_handle("handle_septum", T_sept)
m_comp = load_in_handle("handle_shell_comp", T_comp)
m_blade = load_in_handle("blade_trainer", T_blade0)
m_rocker = load_in_handle("rocker_lock", T_rocker)
m_plate = trimesh.load(os.path.join(STL_DIR, "print_plate_1x.stl"), force="mesh")

def tf_mesh(m, mat):
    c = m.copy()
    c.apply_transform(mat)
    return c

def add_shaded_mesh(ax, mesh, base_rgb, alpha=1.0, light_dir=(0.35, -0.55, 0.76)):
    verts = mesh.vertices[mesh.faces]
    normals = mesh.face_normals
    ld = np.array(light_dir, dtype=float)
    ld /= np.linalg.norm(ld)
    dots = np.clip(normals @ ld, -1.0, 1.0)
    shade = 0.36 + 0.64 * np.clip(dots * 0.5 + 0.5, 0.0, 1.0)
    base = np.array(base_rgb, dtype=float)
    colors = np.clip(shade[:, None] * base[None, :], 0.0, 1.0)
    rgba = np.concatenate([colors, np.full((len(colors), 1), alpha)], axis=1)
    poly = Poly3DCollection(verts, facecolors=rgba, edgecolors="none", linewidths=0)
    ax.add_collection3d(poly)

def set_equal_3d(ax, bounds_list, pad=2.0, zoom=0.66):
    mins = np.min([b[0] for b in bounds_list], axis=0) - pad
    maxs = np.max([b[1] for b in bounds_list], axis=0) + pad
    center = (mins + maxs) / 2.0
    span = (np.max(maxs - mins) / 2.0) * zoom
    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(center[2] - span, center[2] + span)

fig = plt.figure(figsize=(14, 9.5), dpi=140)
fig.patch.set_facecolor("#0f172a")

# View 1: Single Deployed Curved Short Tanto (Exact Reference Photo Orientation!)
ax1 = fig.add_subplot(2, 2, 1, projection="3d")
ax1.set_facecolor("#0f172a")
bA_op = tf_mesh(m_blade, trimesh.transformations.translation_matrix([X_REAR_CL + S_TRAVEL, 0, Z_BLADE_A]))
add_shaded_mesh(ax1, m_own,  (0.20, 0.22, 0.26))
add_shaded_mesh(ax1, m_sept, (0.38, 0.42, 0.48))
add_shaded_mesh(ax1, m_comp, (0.16, 0.18, 0.22))
add_shaded_mesh(ax1, bA_op,  (0.74, 0.80, 0.86))
set_equal_3d(ax1, [m_own.bounds, bA_op.bounds], zoom=0.62)
ax1.view_init(elev=74, azim=-88)
ax1.set_axis_off()
ax1.set_title("1. Reference-Matched Curved Short Tanto (120 mm Exposed Blade)", color="#f8fafc", fontsize=11, fontweight="bold", pad=2)

# View 2: Closed Interlocked Baton (192 mm Slim Dual-Guard Baton)
ax2 = fig.add_subplot(2, 2, 2, projection="3d")
ax2.set_facecolor("#0f172a")
T_rotB = trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0])
add_shaded_mesh(ax2, m_own,  (0.20, 0.22, 0.26))
add_shaded_mesh(ax2, m_sept, (0.40, 0.44, 0.50))
add_shaded_mesh(ax2, m_comp, (0.16, 0.18, 0.22))
add_shaded_mesh(ax2, tf_mesh(m_own, T_rotB),  (0.22, 0.34, 0.50))
add_shaded_mesh(ax2, tf_mesh(m_sept, T_rotB), (0.38, 0.52, 0.70))
add_shaded_mesh(ax2, tf_mesh(m_comp, T_rotB), (0.18, 0.28, 0.42))
set_equal_3d(ax2, [m_own.bounds, tf_mesh(m_own, T_rotB).bounds], zoom=0.64)
ax2.view_init(elev=64, azim=-88)
ax2.set_axis_off()
ax2.set_title("2. Closed Interlocked Pair (192 mm Slim Oval Dual-Guard Baton)", color="#f8fafc", fontsize=11, fontweight="bold", pad=2)

# View 3: Cutaway Hero View (Rocker Lock Engaged in Tang Window)
ax3 = fig.add_subplot(2, 2, 3, projection="3d")
ax3.set_facecolor("#0f172a")
add_shaded_mesh(ax3, m_comp,   (0.18, 0.20, 0.24))
add_shaded_mesh(ax3, m_sept,   (0.42, 0.46, 0.52))
add_shaded_mesh(ax3, m_rocker, (0.95, 0.65, 0.12))
add_shaded_mesh(ax3, bA_op,    (0.74, 0.80, 0.86))
set_equal_3d(ax3, [m_comp.bounds, bA_op.bounds], zoom=0.62)
ax3.view_init(elev=70, azim=-86)
ax3.set_axis_off()
ax3.set_title("3. Internal Cutaway (Rocker Lock + Stepped Ricasso + Bo-Hi Fuller)", color="#f8fafc", fontsize=11, fontweight="bold", pad=2)

# View 4: Ready-to-Slice Print Plate (print_plate_1x.stl)
ax4 = fig.add_subplot(2, 2, 4, projection="3d")
ax4.set_facecolor("#0f172a")
add_shaded_mesh(ax4, m_plate, (0.35, 0.65, 0.88))
set_equal_3d(ax4, [m_plate.bounds], zoom=0.72)
ax4.view_init(elev=68, azim=-89)
ax4.set_axis_off()
ax4.set_title("4. Single-Knife Print Plate (print_plate_1x.stl — Fits 180x180 Bed)", color="#f8fafc", fontsize=11, fontweight="bold", pad=2)

plt.tight_layout(pad=0.8)
plt.savefig(OUT_IMG, dpi=150, facecolor=fig.get_facecolor())
print(f"Saved 3D STL preview -> {OUT_IMG}")
