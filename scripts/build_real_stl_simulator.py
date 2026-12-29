#!/usr/bin/env python3
"""
Generate a self-contained, zero-CDN (except allowlisted Tailwind) WebGL 3D Assembly &
Mechanism Simulator embedding the 100% REAL exported STL meshes from stl/*.stl.

Outputs:
  - /home/antigravity/instant-double-tanto/docs/assembly_3d.html
  - /home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5fd97811-be9e-4ed0-90a2-f545b5bd84ed/tanto_3d_assembly_guide.html
"""
import os
import struct
import gzip
import base64
import numpy as np
import trimesh

REPO_DIR = "/home/antigravity/instant-double-tanto"
STL_DIR = os.path.join(REPO_DIR, "stl")
DOCS_OUT = os.path.join(REPO_DIR, "docs", "assembly_3d.html")
ARTIFACT_OUT = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5fd97811-be9e-4ed0-90a2-f545b5bd84ed/tanto_3d_assembly_guide.html"

L_H = 96.0
Z_OUTER_P = 6.8
Z_SEPT_N = -1.7
Z_OUTER_N = -6.8
B_T = 3.0
LOCK_H = 5.2
X_PIVOT = -32.0


def tf(mesh, mat):
    m = mesh.copy()
    m.apply_transform(mat)
    return m


def pack_real_stls():
    T_own = (
        trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])
        @ trimesh.transformations.translation_matrix([-L_H, 0, -Z_OUTER_P])
    )
    T_sept = trimesh.transformations.translation_matrix([-L_H, 0, Z_SEPT_N])
    T_comp = trimesh.transformations.translation_matrix([-L_H, 0, Z_OUTER_N])
    T_blade = trimesh.transformations.translation_matrix([0, 0, -B_T / 2.0])
    T_rocker = np.array([
        [1, 0, 0, -48.0 + X_PIVOT],
        [0, 0, 1, -LOCK_H / 2.0],
        [0, 1, 0, -5.0],
        [0, 0, 0, 1.0],
    ])

    m_rocker_full = tf(trimesh.load(os.path.join(STL_DIR, "rocker_lock.stl"), force="mesh"), T_rocker)
    m_rocker_rigid = m_rocker_full.slice_plane(plane_origin=[-42.6, 0, 0], plane_normal=[1, 0, 0], cap=True)
    # Transform rigid rocker to pivot-local frame at theta = 0 deg reference
    T_to_theta0 = (
        trimesh.transformations.rotation_matrix(np.radians(12.5), [0, 1, 0])
        @ trimesh.transformations.translation_matrix([-X_PIVOT, 0, 0])
    )
    m_rocker_rigid0 = tf(m_rocker_rigid, T_to_theta0)
    m_rocker_tail = m_rocker_full.slice_plane(plane_origin=[-73.2, 0, 0], plane_normal=[-1, 0, 0], cap=True)

    parts = {
        "blade": tf(trimesh.load(os.path.join(STL_DIR, "blade_trainer.stl"), force="mesh"), T_blade),
        "own": tf(trimesh.load(os.path.join(STL_DIR, "handle_shell_own.stl"), force="mesh"), T_own),
        "sept": tf(trimesh.load(os.path.join(STL_DIR, "handle_septum.stl"), force="mesh"), T_sept),
        "comp": tf(trimesh.load(os.path.join(STL_DIR, "handle_shell_comp.stl"), force="mesh"), T_comp),
        "rocker_rigid": m_rocker_rigid0,
        "rocker_tail": m_rocker_tail,
    }

    # Verify exact rocker extents directly from real STL to embed as ground truth
    v_rr = m_rocker_rigid0.vertices
    print(f"Real STL rocker_rigid (theta=0): X=[{v_rr[:,0].min():.2f},{v_rr[:,0].max():.2f}] Z=[{v_rr[:,2].min():.2f},{v_rr[:,2].max():.2f}]")

    buf = bytearray()
    buf += struct.pack("<H", len(parts))
    total_tris = 0
    for name, m in parts.items():
        nb = name.encode("ascii")
        V = np.round(m.vertices * 100.0).astype("<i2")
        F = m.faces.astype("<u2")
        total_tris += len(F)
        order = np.lexsort((V[:, 1], V[:, 0], V[:, 2]))
        inv = np.empty_like(order)
        inv[order] = np.arange(len(order))
        Vs = V[order]
        Fs = inv[F].astype("<u2")
        f_ord = np.argsort(Fs[:, 0])
        Fs = Fs[f_ord]
        dx = np.diff(Vs[:, 0], prepend=0).astype("<i2")
        dy = np.diff(Vs[:, 1], prepend=0).astype("<i2")
        dz = np.diff(Vs[:, 2], prepend=0).astype("<i2")
        df0 = np.diff(Fs[:, 0].astype("<i4"), prepend=0).astype("<i2")
        df1 = (Fs[:, 1].astype("<i4") - Fs[:, 0].astype("<i4")).astype("<i2")
        df2 = (Fs[:, 2].astype("<i4") - Fs[:, 0].astype("<i4")).astype("<i2")
        buf += struct.pack("<B", len(nb)) + nb
        buf += struct.pack("<II", len(Vs), len(Fs))
        buf += dx.tobytes() + dy.tobytes() + dz.tobytes() + df0.tobytes() + df1.tobytes() + df2.tobytes()

    gz = gzip.compress(bytes(buf), compresslevel=9)
    b64 = base64.b64encode(gz).decode("ascii")
    return b64, total_tris


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>双短太刀 · 真实打印 STL 3D 拼装与防卡死机制仿真</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; padding: 0; overflow-x: hidden; }
    .canvas-stage { position: relative; width: 100%; height: 540px; touch-action: none; user-select: none; }
    @media (max-width: 768px) { .canvas-stage { height: 420px; } }
    .canvas-stage canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
    .seg-btn { transition: all 0.14s ease; }
    .seg-active { background: var(--primary, #0284c7); color: var(--primary-foreground, #ffffff); border-color: var(--primary, #0284c7); }
    input[type="range"] { accent-color: var(--primary, #0284c7); }
    .hud-overlay { background: rgba(15, 23, 42, 0.88); color: #f1f5f9; border: 1px solid rgba(148, 163, 184, 0.35); }
    .hud-muted { color: #94a3b8; }
    html.light .hud-overlay { background: rgba(255, 255, 255, 0.92); color: #0f172a; border: 1px solid rgba(148, 163, 184, 0.5); }
    html.light .hud-muted { color: #475569; }
  </style>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased">
  <div class="max-w-7xl mx-auto p-3 sm:p-4 space-y-3">
    <!-- Top Header -->
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3 sm:p-4 flex flex-wrap items-center justify-between gap-3">
      <div class="space-y-0.5">
        <div class="flex flex-wrap items-center gap-2">
          <h1 class="text-base sm:text-lg font-bold tracking-tight">双短太刀 · 真实打印 STL 3D 装配与防卡死仿真</h1>
          <span class="text-xs px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-500 border border-emerald-500/30 font-medium">100% 真实 STL 网格 (__TOTAL_TRIS__ 三角面)</span>
          <span class="text-xs px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-500 border border-amber-500/30 font-medium">v2.2 全宽防晃刀身 · 13.6mm 超薄刀壳</span>
        </div>
        <p class="text-xs text-[var(--muted-foreground)]">直接加载 <code>stl/*.stl</code> 实测打印几何（全宽 15.5mm 零晃短太刀 / 1.6mm 超薄外壳 / 3.4mm 不变中板 / 新版防卡死跷跷板）· 左键旋转 · 右键平移 · 滚轮缩放</p>
      </div>
      <div class="flex flex-wrap items-center gap-1.5 text-xs">
        <button id="modeDualBtn" class="seg-btn seg-active px-3 py-1.5 rounded-lg border border-[var(--border)] font-medium">双刀联动（合刀/拔刀仿真）</button>
        <button id="modeSingleBtn" class="seg-btn px-3 py-1.5 rounded-lg border border-[var(--border)] font-medium text-[var(--muted-foreground)] hover:text-[var(--foreground)]">单刀爆炸图（拼装指南）</button>
      </div>
    </div>

    <!-- Main Split Layout -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
      <!-- Left: 3D WebGL Viewport (8 cols) -->
      <div class="lg:col-span-8 bg-[var(--card)] border border-[var(--border)] rounded-xl overflow-hidden flex flex-col">
        <!-- Camera & Playback Bar -->
        <div class="px-3 py-2 border-b border-[var(--border)] flex flex-wrap items-center justify-between gap-2 text-xs">
          <div class="flex flex-wrap items-center gap-1.5">
            <span class="text-[var(--muted-foreground)] font-medium">视角：</span>
            <button data-cam="lock_zoom" class="cam-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)] font-medium">锁尺特写 (X-Z)</button>
            <button data-cam="side_xz" class="cam-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)]">正侧剖面 (测间隙)</button>
            <button data-cam="iso" class="cam-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)]">3D 等轴总览</button>
            <button data-cam="explode_iso" class="cam-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)]">层叠爆炸视角</button>
          </div>
          <div class="flex items-center gap-1.5">
            <label class="flex items-center gap-1 cursor-pointer select-none text-[var(--muted-foreground)]">
              <input id="chkLabels" type="checkbox" checked class="accent-[var(--primary)]" />
              <span>3D标注</span>
            </label>
            <label class="flex items-center gap-1 cursor-pointer select-none text-[var(--muted-foreground)]">
              <input id="chkEdges" type="checkbox" checked class="accent-[var(--primary)]" />
              <span>剖面线框</span>
            </label>
          </div>
        </div>

        <!-- WebGL + 2D Callout Overlay Stage -->
        <div id="stage" class="canvas-stage">
          <canvas id="glCanvas"></canvas>
          <canvas id="hudCanvas" style="pointer-events:none;"></canvas>
          <!-- Top-Left Live Telemetry HUD -->
          <div id="telemetryBox" class="hud-overlay absolute top-2.5 left-2.5 pointer-events-none backdrop-blur rounded-lg px-3 py-2 text-xs space-y-1 max-w-[295px] shadow-lg">
            <div class="flex items-center justify-between gap-3">
              <span class="hud-muted">机构状态</span>
              <span id="hudState" class="font-bold text-emerald-400">解锁自由滑动</span>
            </div>
            <div class="grid grid-cols-2 gap-x-3 gap-y-0.5 font-mono tabular-nums text-xs">
              <span class="hud-muted">跷跷板转角 θ:</span>
              <span id="hudTheta" class="text-right font-semibold">-3.45°</span>
              <span class="hud-muted">锁齿顶点 Z:</span>
              <span id="hudToothZ" class="text-right font-semibold">+0.35 mm</span>
              <span class="hud-muted">与主刀底面净空:</span>
              <span id="hudGap" class="text-right font-bold text-emerald-400">+1.35 mm ✓</span>
            </div>
          </div>
          <!-- Bottom-Left Loading / Info badge -->
          <div id="meshBadge" class="hud-overlay hud-muted absolute bottom-2.5 left-2.5 pointer-events-none backdrop-blur rounded-md px-2.5 py-1 text-xs shadow">
            正在解压真实 STL 网格...
          </div>
        </div>

        <!-- Bottom Action & Slider Deck -->
        <div class="p-3 border-t border-[var(--border)] space-y-2.5">
          <!-- Dual-Knife Kinematics Controls -->
          <div id="dualControls" class="space-y-2.5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex flex-wrap items-center gap-1.5 text-xs">
                <button id="btnPlayClose" class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-semibold">▶ 演示：合刀收回（验证不卡死）</button>
                <button id="btnPlayOpen" class="px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-white font-semibold">▶ 演示：拔刀出鞘（自动上锁）</button>
                <button id="btnStopAnim" class="px-2.5 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--accent)]">暂停</button>
              </div>
              <div class="flex items-center gap-1.5 text-xs">
                <span class="text-[var(--muted-foreground)]">副刀 Z 工况:</span>
                <select id="selPlayMode" class="bg-[var(--background)] border border-[var(--border)] rounded-md px-2 py-1 text-xs font-medium">
                  <option value="-1.95">居中理想 (Z = -1.95 mm)</option>
                  <option value="-2.20" selected>实测贴壁最严苛 (Z = -2.20 mm)</option>
                  <option value="-2.45">极限打印公差/磨损 (Z = -2.45 mm)</option>
                </select>
              </div>
            </div>
            <div class="flex items-center gap-3 text-xs">
              <span class="whitespace-nowrap font-medium text-[var(--muted-foreground)]">双柄间距 d</span>
              <input id="rngPull" type="range" min="0" max="130" step="0.5" value="62" class="w-full" />
              <span id="valPull" class="font-mono tabular-nums w-20 text-right font-semibold">62.0 mm</span>
            </div>
            <!-- Timeline Legend -->
            <div class="grid grid-cols-3 gap-1.5 text-xs text-center">
              <button data-pull="0" class="pull-jump px-2 py-1 rounded border border-[var(--border)] hover:bg-[var(--accent)]">d=0 完全合拢</button>
              <button data-pull="60" class="pull-jump px-2 py-1 rounded border border-emerald-500/40 bg-emerald-500/10 text-emerald-500 font-medium">d=60 提前解锁区 (+15.9mm余量)</button>
              <button data-pull="125" class="pull-jump px-2 py-1 rounded border border-sky-500/40 bg-sky-500/10 text-sky-500 font-medium">d=125 拔出锁定 (+12.5°)</button>
            </div>
          </div>

          <!-- Single-Knife Explode Controls -->
          <div id="singleControls" class="hidden space-y-2">
            <div class="flex items-center gap-3 text-xs">
              <span class="whitespace-nowrap font-medium text-[var(--muted-foreground)]">Z轴层叠爆炸</span>
              <input id="rngExplode" type="range" min="0" max="100" step="1" value="55" class="w-full" />
              <span id="valExplode" class="font-mono tabular-nums w-14 text-right font-semibold">55%</span>
            </div>
            <div class="flex items-center gap-3 text-xs">
              <span class="whitespace-nowrap font-medium text-[var(--muted-foreground)]">单刀刀片伸出</span>
              <input id="rngBladeExt" type="range" min="0" max="54" step="0.5" value="54" class="w-full" />
              <span id="valBladeExt" class="font-mono tabular-nums w-16 text-right font-semibold">54.0 mm</span>
            </div>
            <div class="flex items-center gap-3 text-xs">
              <span class="whitespace-nowrap font-medium text-[var(--muted-foreground)]">手动测试跷跷板</span>
              <input id="rngManualTheta" type="range" min="-3.5" max="12.5" step="0.1" value="12.5" class="w-full" />
              <span id="valManualTheta" class="font-mono tabular-nums w-16 text-right font-semibold">+12.5°</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Right: Visibility / Transparency Controls & Engineering Notes (4 cols) -->
      <div class="lg:col-span-4 space-y-3">
        <!-- Part Transparency Panel -->
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3 space-y-2.5">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-bold">零件透明度与转轴透视</h2>
            <div class="flex gap-1 text-xs">
              <button id="presetXray" class="px-2 py-0.5 rounded border border-[var(--border)] hover:bg-[var(--accent)] font-medium">透视模式</button>
              <button id="presetSolid" class="px-2 py-0.5 rounded border border-[var(--border)] hover:bg-[var(--accent)]">全实心</button>
            </div>
          </div>
          <div id="partList" class="space-y-1.5 text-xs"></div>
        </div>

        <!-- Root Cause & Fix Summary Card -->
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3 space-y-2 text-xs">
          <h2 class="text-sm font-bold flex items-center gap-1.5">
            <span class="inline-block w-2 h-2 rounded-full bg-emerald-500"></span>
            v2.2 升级要点（全宽防晃 + 超薄壳 + 防卡死）
          </h2>
          <ul class="space-y-1.5 text-[var(--muted-foreground)] leading-relaxed">
            <li><strong class="text-[var(--foreground)]">① 全宽直脊短太刀（消除拔出晃动）：</strong>取消旧版刀根收窄，刀身从刀柄口到切先保持全宽 <code class="text-[var(--foreground)]">15.50 mm</code>，配合 <code class="text-[var(--foreground)]">16.10 mm</code> 刀口单边仅 <strong class="text-emerald-500">0.30 mm 间隙</strong>（旷量减小 9 倍，稳固不摇晃）。</li>
            <li><strong class="text-[var(--foreground)]">② 超薄 13.6 mm 刀柄（中板 3.4 mm 不变）：</strong>外壳壁厚从 3.0 mm 压薄至 <strong class="text-emerald-500">1.60 mm</strong>（刚好 4+4=8 层 0.2mm 全实心无空隙），刀槽 3.5 mm / 刀厚 3.0 mm，总厚减薄 <strong class="text-emerald-500">-3.2 mm</strong>；中隔板 3.4 mm 与所有 M2/M1.4 螺母丝毫不缩水。</li>
            <li><strong class="text-[var(--foreground)]">③ 跷跷板彻底防卡死：</strong>加深凸轮至 <code class="text-[var(--foreground)]">-2.50mm</code>、0° 锁齿降至 <code class="text-[var(--foreground)]">+0.95mm</code>；贴壁最严苛工况（<code class="text-[var(--foreground)]">Z=-2.20mm</code>）仍有 <strong class="text-emerald-500">+1.11 mm 净空</strong>，提前 <strong class="text-emerald-500">15+ mm</strong> 解锁零卡阻！</li>
          </ul>
          <div class="p-2 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-500 font-medium">
            中隔板 <code>handle_septum.stl</code> 与新版 <code>rocker_lock.stl</code> 无需重打！重打刀片与两片超薄外壳即可直接组装。
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Embedded 100% Real Exported STL Meshes (SoA Delta-Encoded + Gzip + Base64) -->
  <script id="real-stl-data" type="application/octet-stream">__REAL_STL_B64__</script>

  <script>
  (function() {
    "use strict";

    // =========================================================================
    // 1. Constants (exact match to cad/params.scad)
    // =========================================================================
    const X_PIVOT = -32.0;
    const X_REAR_CL = -82.0;
    const S_TRAVEL = 54.0;
    const Z_BLADE_A = 3.45;
    const LOCK_H = 5.2;
    const LOCK_ANG = 12.5;
    const X_SPR_ANCH = -76.0;
    const X_CAM_0 = -42.5;
    const X_CAM_1 = -35.5;

    const M2_OWN_POS  = [[-4.6, 13.8], [-4.6, -13.8], [-91.2, 0.0]];
    const M2_COMP_POS = [[-11.8, 12.4], [-11.8, -12.4], [-85.6, 0.0]];
    const M14_OWN_POS = [[-24.5, 12.1], [-24.5, -12.1]];
    const M14_COMP_POS = [[-75.5, 12.1], [-52.0, -12.1]];

    // =========================================================================
    // 2. State
    // =========================================================================
    const state = {
      mode: "dual", // "dual" | "single"
      pullD: 62.0,
      bladeBTopZ: -2.20, // worst-case wall contact default (-5.20 + 3.00)
      explode: 0.55,
      singleExt: 54.0,
      manualTheta: 12.5,
      animDir: 0, // -1 closing, +1 opening, 0 idle
      showLabels: true,
      showEdges: true,
      // Camera (orbit around target in mm)
      yaw: -0.35,
      pitch: 0.22,
      dist: 155,
      target: [-32, 0, 0],
      // Per-part visibility: "solid" | "trans" | "hide"
      vis: {
        own: "trans",
        bladeA: "solid",
        sept: "trans",
        rocker: "solid",
        pivot: "xray", // "xray" | "solid" | "hide"
        comp: "trans",
        hardware: "solid", // "solid" | "hide"
        knifeB: "trans",
      }
    };

    const PART_META = [
      { key: "pivot",    label: "Ø1.75 转轴 (耗材丝)",      swatch: "#facc15", modes: [["xray","透视常亮"],["solid","实心"],["hide","隐藏"]] },
      { key: "rocker",   label: "跷跷板卡簧 (v2.1新)",     swatch: "#f97316", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "bladeA",   label: "主短太刀片 A (STL)",      swatch: "#38bdf8", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "own",      label: "+Z 主刀外壳 (STL)",       swatch: "#64748b", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "sept",     label: "中隔板 + U型槽 (STL)",    swatch: "#94a3b8", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "comp",     label: "-Z 副刀鞘壳 (STL)",       swatch: "#475569", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "knifeB",   label: "副刀 B 整组 (双刀模式)",   swatch: "#a78bfa", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "hardware", label: "M2×5 / M1.4×6 + 铜螺母",  swatch: "#eab308", modes: [["solid","显示"],["hide","隐藏"]] },
    ];

    // =========================================================================
    // 3. Matrix Math (Column-Major Float32Array for WebGL)
    // =========================================================================
    function mat4Identity() {
      return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]);
    }
    function mat4Mul(a, b) {
      const out = new Float32Array(16);
      for (let c = 0; c < 4; c++) {
        for (let r = 0; r < 4; r++) {
          out[c*4+r] = a[0*4+r]*b[c*4+0] + a[1*4+r]*b[c*4+1] + a[2*4+r]*b[c*4+2] + a[3*4+r]*b[c*4+3];
        }
      }
      return out;
    }
    function mat4Translate(x, y, z) {
      const m = mat4Identity(); m[12]=x; m[13]=y; m[14]=z; return m;
    }
    function mat4RotY(rad) {
      const c = Math.cos(rad), s = Math.sin(rad);
      return new Float32Array([c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1]);
    }
    function mat4RotX(rad) {
      const c = Math.cos(rad), s = Math.sin(rad);
      return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]);
    }
    function mat4Perspective(fovy, aspect, near, far) {
      const f = 1.0 / Math.tan(fovy / 2), nf = 1 / (near - far);
      return new Float32Array([
        f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,2*far*near*nf,0
      ]);
    }
    function mat4LookAt(eye, center, up) {
      let zx = eye[0]-center[0], zy = eye[1]-center[1], zz = eye[2]-center[2];
      let zl = Math.hypot(zx, zy, zz) || 1; zx/=zl; zy/=zl; zz/=zl;
      let xx = up[1]*zz - up[2]*zy, xy = up[2]*zx - up[0]*zz, xz = up[0]*zy - up[1]*zx;
      let xl = Math.hypot(xx, xy, xz) || 1; xx/=xl; xy/=xl; xz/=xl;
      let yx = zy*xz - zz*xy, yy = zz*xx - zx*xz, yz = zx*xy - zy*xx;
      return new Float32Array([
        xx, yx, zx, 0,
        xy, yy, zy, 0,
        xz, yz, zz, 0,
        -(xx*eye[0]+xy*eye[1]+xz*eye[2]),
        -(yx*eye[0]+yy*eye[1]+yz*eye[2]),
        -(zx*eye[0]+zy*eye[1]+zz*eye[2]),
        1
      ]);
    }
    function transformPt(m, p) {
      const x = p[0], y = p[1], z = p[2];
      const w = m[3]*x + m[7]*y + m[11]*z + m[15];
      return [
        (m[0]*x + m[4]*y + m[8]*z + m[12]) / w,
        (m[1]*x + m[5]*y + m[9]*z + m[13]) / w,
        (m[2]*x + m[6]*y + m[10]*z + m[14]) / w,
        w
      ];
    }

    // =========================================================================
    // 4. WebGL Init & Shaders
    // =========================================================================
    const glCanvas = document.getElementById("glCanvas");
    const hudCanvas = document.getElementById("hudCanvas");
    const hudCtx = hudCanvas.getContext("2d");
    const gl = glCanvas.getContext("webgl", { antialias: true, alpha: true, preserveDrawingBuffer: true })
            || glCanvas.getContext("experimental-webgl", { antialias: true, alpha: true });

    if (!gl) {
      document.getElementById("meshBadge").textContent = "错误：当前浏览器不支持 WebGL";
      return;
    }

    const VS_SRC = `
      attribute vec3 aPos;
      attribute vec3 aNorm;
      uniform mat4 uMVP;
      uniform mat4 uModel;
      varying vec3 vNorm;
      varying vec3 vWorldPos;
      void main() {
        vec4 wp = uModel * vec4(aPos, 1.0);
        vWorldPos = wp.xyz;
        vNorm = normalize(mat3(uModel) * aNorm);
        gl_Position = uMVP * vec4(aPos, 1.0);
      }
    `;
    const FS_SRC = `
      precision mediump float;
      varying vec3 vNorm;
      varying vec3 vWorldPos;
      uniform vec4 uColor;
      uniform vec3 uEye;
      uniform float uMetallic;
      uniform float uUnlit;
      void main() {
        if (uUnlit > 0.5) {
          gl_FragColor = uColor;
          return;
        }
        vec3 N = normalize(vNorm);
        if (!gl_FrontFacing) N = -N;
        vec3 V = normalize(uEye - vWorldPos);
        vec3 L1 = normalize(vec3(0.55, 0.72, 0.85));
        vec3 L2 = normalize(vec3(-0.65, -0.45, 0.40));
        vec3 L3 = normalize(vec3(0.10, -0.80, -0.60));
        float d1 = max(dot(N, L1), 0.0);
        float d2 = max(dot(N, L2), 0.0);
        float d3 = max(dot(N, L3), 0.0);
        vec3 H1 = normalize(L1 + V);
        float spec = pow(max(dot(N, H1), 0.0), mix(24.0, 56.0, uMetallic)) * mix(0.22, 0.55, uMetallic);
        float fres = pow(1.0 - max(dot(N, V), 0.0), 2.5) * 0.14;
        float hemi = 0.28 + 0.12 * (N.z * 0.5 + 0.5);
        vec3 lit = uColor.rgb * (hemi + 0.62 * d1 + 0.24 * d2 + 0.12 * d3) + vec3(spec + fres);
        gl_FragColor = vec4(lit, uColor.a);
      }
    `;

    function compileShader(type, src) {
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
        throw new Error(gl.getShaderInfoLog(s));
      }
      return s;
    }
    const prog = gl.createProgram();
    gl.attachShader(prog, compileShader(gl.VERTEX_SHADER, VS_SRC));
    gl.attachShader(prog, compileShader(gl.FRAGMENT_SHADER, FS_SRC));
    gl.linkProgram(prog);
    gl.useProgram(prog);

    const loc = {
      aPos: gl.getAttribLocation(prog, "aPos"),
      aNorm: gl.getAttribLocation(prog, "aNorm"),
      uMVP: gl.getUniformLocation(prog, "uMVP"),
      uModel: gl.getUniformLocation(prog, "uModel"),
      uColor: gl.getUniformLocation(prog, "uColor"),
      uEye: gl.getUniformLocation(prog, "uEye"),
      uMetallic: gl.getUniformLocation(prog, "uMetallic"),
      uUnlit: gl.getUniformLocation(prog, "uUnlit"),
    };

    // Build flat-shaded GPU mesh buffer from indexed (verts, faces)
    function createGPUMesh(verts, faces) {
      const nF = faces.length / 3;
      const pos = new Float32Array(nF * 9);
      const norm = new Float32Array(nF * 9);
      // Feature edge lines (dihedral angle > 28 deg) for crisp CAD readability
      const edgeMap = new Map();
      const faceNorms = new Float32Array(nF * 3);

      for (let i = 0; i < nF; i++) {
        const i0 = faces[i*3], i1 = faces[i*3+1], i2 = faces[i*3+2];
        const x0 = verts[i0*3], y0 = verts[i0*3+1], z0 = verts[i0*3+2];
        const x1 = verts[i1*3], y1 = verts[i1*3+1], z1 = verts[i1*3+2];
        const x2 = verts[i2*3], y2 = verts[i2*3+1], z2 = verts[i2*3+2];
        const ux = x1-x0, uy = y1-y0, uz = z1-z0;
        const vx = x2-x0, vy = y2-y0, vz = z2-z0;
        let nx = uy*vz - uz*vy, ny = uz*vx - ux*vz, nz = ux*vy - uy*vx;
        const nl = Math.hypot(nx, ny, nz) || 1;
        nx /= nl; ny /= nl; nz /= nl;
        faceNorms[i*3]=nx; faceNorms[i*3+1]=ny; faceNorms[i*3+2]=nz;

        const base = i * 9;
        pos[base]=x0; pos[base+1]=y0; pos[base+2]=z0;
        pos[base+3]=x1; pos[base+4]=y1; pos[base+5]=z1;
        pos[base+6]=x2; pos[base+7]=y2; pos[base+8]=z2;
        norm[base]=nx; norm[base+1]=ny; norm[base+2]=nz;
        norm[base+3]=nx; norm[base+4]=ny; norm[base+5]=nz;
        norm[base+6]=nx; norm[base+7]=ny; norm[base+8]=nz;

        const pairs = [[i0,i1],[i1,i2],[i2,i0]];
        for (let k = 0; k < 3; k++) {
          const a = Math.min(pairs[k][0], pairs[k][1]);
          const b = Math.max(pairs[k][0], pairs[k][1]);
          const key = a * 65536 + b;
          const prev = edgeMap.get(key);
          if (prev === undefined) {
            edgeMap.set(key, i);
          } else if (prev >= 0) {
            const dot = nx*faceNorms[prev*3] + ny*faceNorms[prev*3+1] + nz*faceNorms[prev*3+2];
            edgeMap.set(key, dot < 0.86 ? -2 : -1); // -2 = sharp feature edge
          }
        }
      }

      const edgeArr = [];
      for (const [key, val] of edgeMap.entries()) {
        if (val === -2) {
          const a = Math.floor(key / 65536), b = key % 65536;
          edgeArr.push(
            verts[a*3], verts[a*3+1], verts[a*3+2],
            verts[b*3], verts[b*3+1], verts[b*3+2]
          );
        }
      }
      const edgeF32 = new Float32Array(edgeArr);

      const posBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
      gl.bufferData(gl.ARRAY_BUFFER, pos, gl.STATIC_DRAW);

      const normBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, normBuf);
      gl.bufferData(gl.ARRAY_BUFFER, norm, gl.STATIC_DRAW);

      const edgeBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, edgeBuf);
      gl.bufferData(gl.ARRAY_BUFFER, edgeF32, gl.STATIC_DRAW);

      return { posBuf, normBuf, count: nF * 3, edgeBuf, edgeCount: edgeF32.length / 3 };
    }

    // Procedural cylinder helper (for pivot shaft & M2/M1.4 fasteners)
    function makeCylinderMesh(r1, r2, len, axis, segs = 24) {
      const verts = [];
      const faces = [];
      const half = len / 2;
      for (let i = 0; i < segs; i++) {
        const a = (i / segs) * Math.PI * 2;
        const c = Math.cos(a), s = Math.sin(a);
        if (axis === "y") {
          verts.push(r1*c, -half, r1*s);
          verts.push(r2*c,  half, r2*s);
        } else {
          verts.push(r1*c, r1*s, -half);
          verts.push(r2*c, r2*s,  half);
        }
      }
      const cBot = verts.length / 3;
      verts.push(0, axis==="y"?-half:0, axis==="y"?0:-half);
      const cTop = verts.length / 3;
      verts.push(0, axis==="y"? half:0, axis==="y"?0: half);
      for (let i = 0; i < segs; i++) {
        const ni = (i + 1) % segs;
        const b0 = i*2, t0 = i*2+1, b1 = ni*2, t1 = ni*2+1;
        faces.push(b0, b1, t1, b0, t1, t0);
        faces.push(cBot, b1, b0);
        faces.push(cTop, t0, t1);
      }
      return createGPUMesh(new Float32Array(verts), new Uint16Array(faces));
    }

    // Dynamic S-curve compliant leaf spring buffer (updates with theta!)
    const springPosBuf = gl.createBuffer();
    const springNormBuf = gl.createBuffer();
    let springVertCount = 0;
    function updateSpringMesh(thetaDeg) {
      const rad = thetaDeg * Math.PI / 180;
      const dxRoot = X_CAM_0 - X_PIVOT; // -10.5
      const dzRoot = -0.15;
      const rx = X_PIVOT + dxRoot * Math.cos(rad) - dzRoot * Math.sin(rad);
      const rz = dxRoot * Math.sin(rad) + dzRoot * Math.cos(rad);
      const xEnd = X_SPR_ANCH + 2.2;
      const nSeg = 14, halfT = 0.55, halfY = LOCK_H / 2;
      const pts = [];
      for (let i = 0; i <= nSeg; i++) {
        const t = i / nSeg;
        const s = 3*t*t - 2*t*t*t;
        pts.push([rx + (xEnd - rx)*t, rz * (1 - s)]);
      }
      const verts = [];
      const faces = [];
      for (let i = 0; i <= nSeg; i++) {
        const p = pts[i];
        const prev = pts[Math.max(0, i-1)], next = pts[Math.min(nSeg, i+1)];
        let tx = next[0]-prev[0], tz = next[1]-prev[1];
        const tl = Math.hypot(tx, tz) || 1; tx/=tl; tz/=tl;
        const nx = -tz, nz = tx;
        verts.push(p[0] + nx*halfT, -halfY, p[1] + nz*halfT);
        verts.push(p[0] - nx*halfT, -halfY, p[1] - nz*halfT);
        verts.push(p[0] + nx*halfT,  halfY, p[1] + nz*halfT);
        verts.push(p[0] - nx*halfT,  halfY, p[1] - nz*halfT);
      }
      for (let i = 0; i < nSeg; i++) {
        const a = i*4, b = (i+1)*4;
        // Top, bottom, -Y, +Y faces
        faces.push(a+0, b+0, b+2, a+0, b+2, a+2);
        faces.push(a+1, a+3, b+3, a+1, b+3, b+1);
        faces.push(a+0, a+1, b+1, a+0, b+1, b+0);
        faces.push(a+2, b+2, b+3, a+2, b+3, a+3);
      }
      const nF = faces.length / 3;
      const pos = new Float32Array(nF * 9);
      const norm = new Float32Array(nF * 9);
      for (let i = 0; i < nF; i++) {
        const i0=faces[i*3], i1=faces[i*3+1], i2=faces[i*3+2];
        const x0=verts[i0*3], y0=verts[i0*3+1], z0=verts[i0*3+2];
        const x1=verts[i1*3], y1=verts[i1*3+1], z1=verts[i1*3+2];
        const x2=verts[i2*3], y2=verts[i2*3+1], z2=verts[i2*3+2];
        let nx=(y1-y0)*(z2-z0)-(z1-z0)*(y2-y0);
        let ny=(z1-z0)*(x2-x0)-(x1-x0)*(z2-z0);
        let nz=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0);
        const nl = Math.hypot(nx, ny, nz) || 1; nx/=nl; ny/=nl; nz/=nl;
        const o = i*9;
        pos[o]=x0; pos[o+1]=y0; pos[o+2]=z0;
        pos[o+3]=x1; pos[o+4]=y1; pos[o+5]=z1;
        pos[o+6]=x2; pos[o+7]=y2; pos[o+8]=z2;
        norm[o]=nx; norm[o+1]=ny; norm[o+2]=nz;
        norm[o+3]=nx; norm[o+4]=ny; norm[o+5]=nz;
        norm[o+6]=nx; norm[o+7]=ny; norm[o+8]=nz;
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, springPosBuf);
      gl.bufferData(gl.ARRAY_BUFFER, pos, gl.DYNAMIC_DRAW);
      gl.bindBuffer(gl.ARRAY_BUFFER, springNormBuf);
      gl.bufferData(gl.ARRAY_BUFFER, norm, gl.DYNAMIC_DRAW);
      springVertCount = nF * 3;
    }

    // =========================================================================
    // 5. Decode Embedded Gzipped Real STL Binary Payload
    // =========================================================================
    const meshes = {};
    let rockerRigidVerts = null; // Real STL vertices for exact live Z telemetry!

    async function loadRealSTLs() {
      const b64 = document.getElementById("real-stl-data").textContent.trim();
      const rawBin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
      let bytes;
      if (typeof DecompressionStream !== "undefined") {
        const ds = new DecompressionStream("gzip");
        const writer = ds.writable.getWriter();
        writer.write(rawBin);
        writer.close();
        const ab = await new Response(ds.readable).arrayBuffer();
        bytes = new Uint8Array(ab);
      } else {
        throw new Error("Browser lacks DecompressionStream('gzip')");
      }

      const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
      let off = 0;
      const numParts = dv.getUint16(off, true); off += 2;
      let totalTris = 0;

      for (let p = 0; p < numParts; p++) {
        const nLen = dv.getUint8(off); off += 1;
        let name = "";
        for (let k = 0; k < nLen; k++) name += String.fromCharCode(dv.getUint8(off + k));
        off += nLen;
        const nV = dv.getUint32(off, true); off += 4;
        const nF = dv.getUint32(off, true); off += 4;
        totalTris += nF;

        const readI16 = (count) => {
          const arr = new Int16Array(count);
          for (let i = 0; i < count; i++) { arr[i] = dv.getInt16(off, true); off += 2; }
          return arr;
        };
        const dx = readI16(nV), dy = readI16(nV), dz = readI16(nV);
        const df0 = readI16(nF), df1 = readI16(nF), df2 = readI16(nF);

        const verts = new Float32Array(nV * 3);
        let ax = 0, ay = 0, az = 0;
        for (let i = 0; i < nV; i++) {
          ax += dx[i]; ay += dy[i]; az += dz[i];
          verts[i*3] = ax / 100.0;
          verts[i*3+1] = ay / 100.0;
          verts[i*3+2] = az / 100.0;
        }
        const faces = new Uint16Array(nF * 3);
        let af0 = 0;
        for (let i = 0; i < nF; i++) {
          af0 += df0[i];
          faces[i*3] = af0;
          faces[i*3+1] = af0 + df1[i];
          faces[i*3+2] = af0 + df2[i];
        }
        if (name === "rocker_rigid") rockerRigidVerts = verts;
        meshes[name] = createGPUMesh(verts, faces);
      }

      // Procedural hardware
      meshes.pivotPin   = makeCylinderMesh(0.875, 0.875, 22.0, "y", 24);
      meshes.m2Insert   = makeCylinderMesh(1.50, 1.50, 2.2, "z", 16);
      meshes.m2Screw    = makeCylinderMesh(2.50, 1.00, 5.0, "z", 16);
      meshes.m14Screw   = makeCylinderMesh(1.50, 0.70, 5.8, "z", 14);

      document.getElementById("meshBadge").textContent =
        `已加载 5 个真实打印 STL (${totalTris.toLocaleString()} 三角面) · WebGL 硬件深度缓冲`;
      requestRender();
    }

    // =========================================================================
    // 6. Real-STL Physics & Kinematics Solver
    // =========================================================================
    function computeRockerTelemetry(thetaDeg) {
      if (!rockerRigidVerts) return { toothZ: 0.95, camZ: -2.50 };
      const rad = thetaDeg * Math.PI / 180;
      const c = Math.cos(rad), s = Math.sin(rad);
      let toothZ = -99, camZ = 99;
      for (let i = 0; i < rockerRigidVerts.length; i += 3) {
        const u = rockerRigidVerts[i], v = rockerRigidVerts[i+2];
        const zu = u * s + v * c;
        if (u > 4.0 && zu > toothZ) toothZ = zu;
        if (u < -2.0 && zu < camZ) camZ = zu;
      }
      return { toothZ, camZ };
    }

    function solveTargetThetaForBladeB(zTop) {
      // Find minimum theta in [-5.5, 12.5] where Cam Z_min <= zTop
      for (let th = -5.5; th <= 12.5; th += 0.05) {
        const { camZ } = computeRockerTelemetry(th);
        if (camZ <= zTop) return th;
      }
      return 12.5;
    }

    function computeDualKinematics(d, bladeBTopZ) {
      // Blade extension: 0 at d=0, linear up to S_TRAVEL=54 at d=54, stays 54 for d>=54
      const ext = Math.min(d, S_TRAVEL);
      // Blade B full-thickness flat surface (Y in [-2.6, +1.0]) max x_local = 140.21
      // Reach inside Handle A = d - (X_REAR_CL + ext) - 140.21 = d + 82 - ext - 140.21
      const xReach = d - (X_REAR_CL + ext) - 140.21;
      // Smooth ramp over Unlock Cam from X_CAM_1 (-35.5) to X_CAM_0 (-42.5)
      const unlockedTheta = solveTargetThetaForBladeB(bladeBTopZ);
      let theta;
      if (xReach <= X_CAM_0 + 1.0) {
        theta = unlockedTheta;
      } else if (xReach >= X_CAM_1) {
        theta = LOCK_ANG;
      } else {
        const frac = (X_CAM_1 - xReach) / (X_CAM_1 - (X_CAM_0 + 1.0));
        const smooth = frac * frac * (3 - 2 * frac);
        theta = LOCK_ANG + (unlockedTheta - LOCK_ANG) * smooth;
      }
      return { ext, theta, xReach };
    }

    // =========================================================================
    // 7. Rendering Pipeline (Opaque + Dual-Pass Translucent + X-Ray Pivot)
    // =========================================================================
    let dirty = true;
    function requestRender() { dirty = true; }

    function drawMeshObj(mesh, modelMat, vpMat, color, metallic, unlit, drawEdges) {
      const mvp = mat4Mul(vpMat, modelMat);
      gl.uniformMatrix4fv(loc.uMVP, false, mvp);
      gl.uniformMatrix4fv(loc.uModel, false, modelMat);
      gl.uniform4fv(loc.uColor, color);
      gl.uniform1f(loc.uMetallic, metallic);
      gl.uniform1f(loc.uUnlit, unlit ? 1.0 : 0.0);

      gl.bindBuffer(gl.ARRAY_BUFFER, mesh.posBuf);
      gl.enableVertexAttribArray(loc.aPos);
      gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 0, 0);

      gl.bindBuffer(gl.ARRAY_BUFFER, mesh.normBuf);
      gl.enableVertexAttribArray(loc.aNorm);
      gl.vertexAttribPointer(loc.aNorm, 3, gl.FLOAT, false, 0, 0);

      gl.drawArrays(gl.TRIANGLES, 0, mesh.count);

      if (drawEdges && mesh.edgeBuf && mesh.edgeCount > 0 && state.showEdges) {
        gl.uniform1f(loc.uUnlit, 1.0);
        const isLight = document.documentElement.classList.contains("light");
        const ec = color[3] < 0.99
          ? [color[0]*0.7, color[1]*0.7, color[2]*0.7, 0.32]
          : (isLight ? [0.1, 0.14, 0.2, 0.35] : [0.05, 0.08, 0.14, 0.45]);
        gl.uniform4fv(loc.uColor, ec);
        gl.bindBuffer(gl.ARRAY_BUFFER, mesh.edgeBuf);
        gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 0, 0);
        gl.disableVertexAttribArray(loc.aNorm);
        gl.drawArrays(gl.LINES, 0, mesh.edgeCount);
        gl.enableVertexAttribArray(loc.aNorm);
      }
    }

    function drawDynamicSpring(modelMat, vpMat, color) {
      if (springVertCount === 0) return;
      const mvp = mat4Mul(vpMat, modelMat);
      gl.uniformMatrix4fv(loc.uMVP, false, mvp);
      gl.uniformMatrix4fv(loc.uModel, false, modelMat);
      gl.uniform4fv(loc.uColor, color);
      gl.uniform1f(loc.uMetallic, 0.15);
      gl.uniform1f(loc.uUnlit, 0.0);

      gl.bindBuffer(gl.ARRAY_BUFFER, springPosBuf);
      gl.enableVertexAttribArray(loc.aPos);
      gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, springNormBuf);
      gl.enableVertexAttribArray(loc.aNorm);
      gl.vertexAttribPointer(loc.aNorm, 3, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.TRIANGLES, 0, springVertCount);
    }

    function resize() {
      const stage = document.getElementById("stage");
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const w = stage.clientWidth, h = stage.clientHeight;
      if (glCanvas.width !== Math.round(w*dpr) || glCanvas.height !== Math.round(h*dpr)) {
        glCanvas.width = Math.round(w*dpr);
        glCanvas.height = Math.round(h*dpr);
        hudCanvas.width = Math.round(w*dpr);
        hudCanvas.height = Math.round(h*dpr);
        gl.viewport(0, 0, glCanvas.width, glCanvas.height);
        requestRender();
      }
    }

    function render() {
      resize();
      if (!meshes.blade) return;

      const isLight = document.documentElement.classList.contains("light");
      if (isLight) {
        gl.clearColor(0.95, 0.97, 0.99, 1.0);
      } else {
        gl.clearColor(0.055, 0.085, 0.145, 1.0);
      }
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);

      // Camera vectors (Y-up? No, let's make Y vertical-up in screen so X is horizontal, Z is depth/side!)
      // Actually in Handle coords: X = blade axis, Y = blade height (edge-to-spine), Z = thickness!
      // For side cutaway viewing of rocker seesaw, Z should be UP on screen and X horizontal!
      // Let's use Z-up world camera (up = [0, 0, 1])!
      // Then yaw=0 looks from -Y toward +Y -> X goes right, Z goes UP! Perfect for X-Z seesaw cutaway!!
      const cp = Math.cos(state.pitch), sp = Math.sin(state.pitch);
      const cy = Math.cos(state.yaw), sy = Math.sin(state.yaw);
      const eye = [
        state.target[0] + state.dist * cp * sy,
        state.target[1] - state.dist * cp * cy,
        state.target[2] + state.dist * sp
      ];
      const aspect = glCanvas.width / Math.max(1, glCanvas.height);
      const proj = mat4Perspective(34 * Math.PI / 180, aspect, 1.0, 900.0);
      const view = mat4LookAt(eye, state.target, [0, 0, 1]);
      const vp = mat4Mul(proj, view);
      gl.uniform3fv(loc.uEye, eye);

      // Compute current kinematics
      let extA, thetaA;
      if (state.mode === "dual") {
        const kin = computeDualKinematics(state.pullD, state.bladeBTopZ);
        extA = kin.ext;
        thetaA = kin.theta;
      } else {
        extA = state.singleExt;
        thetaA = state.manualTheta;
      }
      updateSpringMesh(thetaA);

      // Update live telemetry HUD
      const tele = computeRockerTelemetry(thetaA);
      const gapToA = 1.70 - tele.toothZ; // worst-case Blade A bottom sits at +1.70 mm
      document.getElementById("hudTheta").textContent = `${thetaA >= 0 ? "+" : ""}${thetaA.toFixed(2)}°`;
      document.getElementById("hudToothZ").textContent = `${tele.toothZ >= 0 ? "+" : ""}${tele.toothZ.toFixed(2)} mm`;
      const gapEl = document.getElementById("hudGap");
      const stEl = document.getElementById("hudState");
      if (gapToA >= 0.40) {
        gapEl.textContent = `+${gapToA.toFixed(2)} mm ✓`;
        gapEl.className = "text-right font-bold text-emerald-500";
        stEl.textContent = state.mode === "dual" && state.pullD > 53.5 && state.pullD < 69.5
          ? "已提前解锁 · 可无阻力收回"
          : "解锁自由滑动（零卡阻）";
        stEl.className = "font-bold text-emerald-500";
      } else if (gapToA <= -1.20) {
        gapEl.textContent = `咬合 ${(-gapToA).toFixed(2)} mm 🔒`;
        gapEl.className = "text-right font-bold text-sky-500";
        stEl.textContent = "已完全锁定（稳固不可退）";
        stEl.className = "font-bold text-sky-500";
      } else {
        gapEl.textContent = `${gapToA >= 0 ? "+" : ""}${gapToA.toFixed(2)} mm`;
        gapEl.className = "text-right font-bold text-amber-500";
        stEl.textContent = "解锁/上锁过渡中";
        stEl.className = "font-bold text-amber-500";
      }

      // Collect draw items into opaqueQueue, transQueue, xrayQueue
      const opaqueQ = [], transQ = [], xrayQ = [];
      const pushPart = (visMode, mesh, mat, rgb, alphaTrans, metallic, isSpring=false) => {
        if (visMode === "hide") return;
        if (visMode === "solid") {
          opaqueQ.push({ mesh, mat, color: [rgb[0], rgb[1], rgb[2], 1.0], metallic, isSpring });
        } else if (visMode === "trans") {
          transQ.push({ mesh, mat, color: [rgb[0], rgb[1], rgb[2], alphaTrans], metallic, isSpring });
        } else if (visMode === "xray") {
          xrayQ.push({ mesh, mat, color: [rgb[0], rgb[1], rgb[2], 0.95], metallic, isSpring });
        }
      };

      const exp = state.mode === "single" ? state.explode : 0.0;
      const zExpOwn  = exp * 28.0;
      const zExpBld  = exp * 14.0;
      const zExpSep  = 0.0;
      const zExpComp = -exp * 22.0;

      // Knife A Base Transform (Identity)
      const I = mat4Identity();
      // Rocker Rigid transform: rotate by -thetaA around +Y?
      // Check sign: in X-Z plane, u = X - X_PIVOT, v = Z.
      // OpenSCAD rotate(+theta): u' = u*cos - v*sin, v' = u*sin + v*cos.
      // Right-hand mat4RotY(rad): x' = x*cos + z*sin, z' = -x*sin + z*cos -> matches OpenSCAD rotate(-rad)!
      // So OpenSCAD +thetaDeg = mat4RotY(-thetaDeg * PI / 180)!
      const matRockerA = mat4Mul(
        mat4Translate(X_PIVOT, 0, zExpSep),
        mat4RotY(-thetaA * Math.PI / 180)
      );
      const matBladeA = mat4Translate(X_REAR_CL + extA, 0, Z_BLADE_A + zExpBld);

      pushPart(state.vis.own,    meshes.own,          mat4Translate(0, 0, zExpOwn),  [0.36, 0.44, 0.56], 0.24, 0.15);
      pushPart(state.vis.bladeA, meshes.blade,        matBladeA,                     [0.28, 0.72, 0.94], 0.38, 0.72);
      pushPart(state.vis.sept,   meshes.sept,         mat4Translate(0, 0, zExpSep),  [0.54, 0.62, 0.72], 0.28, 0.15);
      pushPart(state.vis.comp,   meshes.comp,         mat4Translate(0, 0, zExpComp), [0.26, 0.33, 0.45], 0.24, 0.15);
      pushPart(state.vis.rocker, meshes.rocker_rigid, matRockerA,                    [0.98, 0.48, 0.08], 0.45, 0.25);
      pushPart(state.vis.rocker, meshes.rocker_tail,  mat4Translate(0, 0, zExpSep),  [0.95, 0.42, 0.05], 0.45, 0.25);
      pushPart(state.vis.rocker, null,                mat4Translate(0, 0, zExpSep),  [0.98, 0.58, 0.12], 0.45, 0.20, true);

      // Pivot shaft (Ø1.75 mm filament at X_PIVOT, Z=0)
      const matPivotA = mat4Translate(X_PIVOT, 0, zExpSep + exp * 6.0);
      pushPart(state.vis.pivot, meshes.pivotPin, matPivotA, [1.0, 0.84, 0.12], 0.5, 0.4);

      // Hardware for Knife A (tuned for 13.6 mm ultra-slim shell: Z_OUTER = ±6.8)
      if (state.vis.hardware === "solid") {
        const zIns = zExpSep;
        const zScrOwn = zExpOwn + exp * 12.0;
        const zScrComp = zExpComp - exp * 12.0;
        for (const [x, y] of M2_OWN_POS) {
          opaqueQ.push({ mesh: meshes.m2Insert, mat: mat4Translate(x, y, zIns + 0.5), color: [0.88, 0.68, 0.18, 1], metallic: 0.85 });
          opaqueQ.push({ mesh: meshes.m2Screw,  mat: mat4Mul(mat4Translate(x, y, 4.1 + zScrOwn), mat4RotX(Math.PI)), color: [0.78, 0.82, 0.88, 1], metallic: 0.9 });
        }
        for (const [x, y] of M2_COMP_POS) {
          opaqueQ.push({ mesh: meshes.m2Insert, mat: mat4Translate(x, y, zIns - 0.5), color: [0.88, 0.68, 0.18, 1], metallic: 0.85 });
          opaqueQ.push({ mesh: meshes.m2Screw,  mat: mat4Translate(x, y, -4.1 + zScrComp), color: [0.78, 0.82, 0.88, 1], metallic: 0.9 });
        }
        for (const [x, y] of M14_OWN_POS) {
          opaqueQ.push({ mesh: meshes.m14Screw, mat: mat4Mul(mat4Translate(x, y, 4.8 + zScrOwn), mat4RotX(Math.PI)), color: [0.65, 0.70, 0.78, 1], metallic: 0.85 });
        }
        for (const [x, y] of M14_COMP_POS) {
          opaqueQ.push({ mesh: meshes.m14Screw, mat: mat4Translate(x, y, -4.8 + zScrComp), color: [0.65, 0.70, 0.78, 1], metallic: 0.85 });
        }
      }

      // Knife B (in Dual mode!)
      if (state.mode === "dual" && state.vis.knifeB !== "hide") {
        // Apply channel-play shift to Blade B in Handle A coords!
        // Nominal Blade B top is at -1.95; requested bladeBTopZ shifts Blade B by (bladeBTopZ - (-1.95)) in Handle A Z
        const dzPlayB = state.bladeBTopZ - (-1.95);
        const matBaseB = mat4Mul(mat4Translate(state.pullD, 0, 0), mat4RotY(Math.PI));
        const bVis = state.vis.knifeB;
        // Blade B is always crisp & easy to inspect (solid if knifeB is solid, or 0.75 translucent if knifeB is trans!)
        const bladeBMat = mat4Mul(mat4Translate(0, 0, dzPlayB), mat4Mul(matBaseB, mat4Translate(X_REAR_CL + extA, 0, Z_BLADE_A)));
        if (bVis === "solid") {
          opaqueQ.push({ mesh: meshes.blade, mat: bladeBMat, color: [0.68, 0.48, 0.98, 1.0], metallic: 0.68 });
        } else {
          // Render Blade B with high visibility so contact with Unlock Cam is crystal clear!
          opaqueQ.push({ mesh: meshes.blade, mat: bladeBMat, color: [0.66, 0.45, 0.96, 1.0], metallic: 0.62 });
        }
        // Handle B shells & septum & rocker B
        const hAlpha = 0.16;
        pushPart(bVis, meshes.own,  matBaseB, [0.32, 0.38, 0.62], hAlpha, 0.15);
        pushPart(bVis, meshes.sept, matBaseB, [0.46, 0.52, 0.74], hAlpha + 0.04, 0.15);
        pushPart(bVis, meshes.comp, matBaseB, [0.24, 0.28, 0.50], hAlpha, 0.15);
        const matRockerB = mat4Mul(matBaseB, matRockerA);
        pushPart(bVis === "solid" ? "solid" : "trans", meshes.rocker_rigid, matRockerB, [0.96, 0.62, 0.18], 0.45, 0.25);
        pushPart(state.vis.pivot === "hide" ? "hide" : (bVis === "solid" ? "solid" : "xray"),
                 meshes.pivotPin, mat4Mul(matBaseB, mat4Translate(X_PIVOT, 0, 0)), [1.0, 0.84, 0.12], 0.5, 0.4);
      }

      // Pass 1: Opaque meshes (full depth write)
      gl.disable(gl.BLEND);
      gl.depthMask(true);
      gl.disable(gl.CULL_FACE);
      for (const item of opaqueQ) {
        if (item.isSpring) drawDynamicSpring(item.mat, vp, item.color);
        else drawMeshObj(item.mesh, item.mat, vp, item.color, item.metallic, false, true);
      }

      // Pass 2: Translucent meshes (depth test ON, depth write OFF, dual-pass cull back -> front)
      if (transQ.length > 0) {
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
        gl.depthMask(false);
        gl.enable(gl.CULL_FACE);
        for (const cull of [gl.FRONT, gl.BACK]) {
          gl.cullFace(cull);
          for (const item of transQ) {
            if (item.isSpring) drawDynamicSpring(item.mat, vp, item.color);
            else drawMeshObj(item.mesh, item.mat, vp, item.color, item.metallic, false, cull === gl.BACK);
          }
        }
        gl.disable(gl.CULL_FACE);
        gl.depthMask(true);
      }

      // Pass 3: X-Ray Always-On-Top Pivot Shaft
      if (xrayQ.length > 0) {
        gl.disable(gl.DEPTH_TEST);
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
        for (const item of xrayQ) {
          drawMeshObj(item.mesh, item.mat, vp, item.color, item.metallic, false, false);
        }
        gl.enable(gl.DEPTH_TEST);
      }

      // Pass 4: 2D Crisp Chinese Callout Labels
      drawCallouts(vp, extA, thetaA, tele, gapToA, zExpOwn, zExpBld, zExpComp);
    }

    function drawCallouts(vp, extA, thetaA, tele, gapToA, zExpOwn, zExpBld, zExpComp) {
      const w = hudCanvas.width, h = hudCanvas.height;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      hudCtx.clearRect(0, 0, w, h);
      if (!state.showLabels) return;

      const isLight = document.documentElement.classList.contains("light");
      const labels = [
        { p: [X_PIVOT, 0, 0], text: "Ø1.75 转轴 (X=-32)", color: "#eab308", dy: -32, dx: -36 },
        { p: [-19.5, 0, tele.toothZ], text: gapToA >= 0.4 ? `锁齿净空 +${gapToA.toFixed(2)}mm ✓` : `锁齿咬合 ${(-gapToA).toFixed(2)}mm`, color: gapToA >= 0.4 ? "#10b981" : "#38bdf8", dy: -16, dx: 48 },
        { p: [-40.5, 0, tele.camZ], text: "新版深凸轮 (-2.50mm)", color: "#f97316", dy: 38, dx: -34 },
      ];
      if (state.mode === "single" && state.explode > 0.15) {
        labels.push(
          { p: [-4.6, 13.8, 5.5 + zExpOwn], text: "M2×5 护手沉孔 (Ø5.5)", color: "#94a3b8", dy: -26, dx: 20 },
          { p: [X_REAR_CL + extA + 8.0, 0, Z_BLADE_A + zExpBld], text: "刀柄锁孔", color: "#38bdf8", dy: -42, dx: 36 },
          { p: [-50.0, 8.5, -5.0 + zExpComp], text: "副刀拉出卡扣槽", color: "#94a3b8", dy: 28, dx: -24 }
        );
      } else if (state.mode === "dual") {
        labels.push(
          { p: [X_REAR_CL + extA + 8.0, 0, Z_BLADE_A + 1.5], text: "主刀 A 锁孔", color: "#38bdf8", dy: -44, dx: 42 }
        );
      }

      hudCtx.save();
      hudCtx.scale(dpr, dpr);
      const cw = w / dpr, ch = h / dpr;
      hudCtx.font = "600 12px system-ui, -apple-system, sans-serif";

      for (const lb of labels) {
        const ndc = transformPt(vp, lb.p);
        if (ndc[3] <= 0 || ndc[2] < -1 || ndc[2] > 1) continue;
        const sx = (ndc[0] * 0.5 + 0.5) * cw;
        const sy = (-ndc[1] * 0.5 + 0.5) * ch;
        if (sx < 10 || sx > cw - 10 || sy < 10 || sy > ch - 10) continue;
        const tx = Math.max(8, Math.min(cw - 140, sx + lb.dx));
        const ty = Math.max(22, Math.min(ch - 14, sy + lb.dy));

        // Anchor dot & leader
        hudCtx.strokeStyle = lb.color;
        hudCtx.lineWidth = 1.4;
        hudCtx.beginPath();
        hudCtx.moveTo(sx, sy);
        hudCtx.lineTo(tx, ty);
        hudCtx.stroke();

        hudCtx.fillStyle = lb.color;
        hudCtx.beginPath();
        hudCtx.arc(sx, sy, 3.2, 0, Math.PI * 2);
        hudCtx.fill();

        const tw = hudCtx.measureText(lb.text).width;
        const bx = tx - 4, by = ty - 14, bw = tw + 12, bh = 20;
        hudCtx.fillStyle = isLight ? "rgba(255,255,255,0.90)" : "rgba(15,23,42,0.88)";
        hudCtx.strokeStyle = lb.color;
        hudCtx.lineWidth = 1;
        hudCtx.beginPath();
        hudCtx.roundRect(bx, by, bw, bh, 5);
        hudCtx.fill();
        hudCtx.stroke();

        hudCtx.fillStyle = isLight ? "#0f172a" : "#f8fafc";
        hudCtx.fillText(lb.text, bx + 6, by + 14);
      }
      hudCtx.restore();
    }

    // =========================================================================
    // 8. UI Wiring, Camera Orbit & Animation Loop
    // =========================================================================
    function buildPartListUI() {
      const container = document.getElementById("partList");
      container.innerHTML = "";
      for (const p of PART_META) {
        const row = document.createElement("div");
        row.className = "flex items-center justify-between gap-2 py-1 border-b border-[var(--border)]/60 last:border-0";
        const left = document.createElement("div");
        left.className = "flex items-center gap-1.5 min-w-0";
        left.innerHTML = `<span class="w-2.5 h-2.5 rounded-sm shrink-0" style="background:${p.swatch}"></span><span class="truncate font-medium">${p.label}</span>`;
        const grp = document.createElement("div");
        grp.className = "flex items-center gap-1 shrink-0";
        for (const [mVal, mLbl] of p.modes) {
          const btn = document.createElement("button");
          btn.textContent = mLbl;
          btn.dataset.part = p.key;
          btn.dataset.val = mVal;
          btn.className = "part-vis-btn px-2 py-0.5 rounded border text-xs " +
            (state.vis[p.key] === mVal
              ? "seg-active font-semibold"
              : "border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)]");
          btn.addEventListener("click", () => {
            state.vis[p.key] = mVal;
            buildPartListUI();
            requestRender();
          });
          grp.appendChild(btn);
        }
        row.appendChild(left);
        row.appendChild(grp);
        container.appendChild(row);
      }
    }

    function setCamPreset(name) {
      if (name === "lock_zoom") {
        state.yaw = -0.22; state.pitch = 0.14; state.dist = 82; state.target = [-30, 0, 0];
      } else if (name === "side_xz") {
        state.yaw = 0.0; state.pitch = 0.0; state.dist = 96; state.target = [-30, 0, 0];
      } else if (name === "iso") {
        state.yaw = -0.58; state.pitch = 0.36; state.dist = 245; state.target = [0, 0, 0];
      } else if (name === "explode_iso") {
        setMode("single");
        state.explode = 0.65;
        document.getElementById("rngExplode").value = 65;
        document.getElementById("valExplode").textContent = "65%";
        state.yaw = -0.62; state.pitch = 0.32; state.dist = 195; state.target = [-42, 0, 2];
      }
      requestRender();
    }

    function setMode(mode) {
      state.mode = mode;
      state.animDir = 0;
      const isDual = mode === "dual";
      document.getElementById("dualControls").classList.toggle("hidden", !isDual);
      document.getElementById("singleControls").classList.toggle("hidden", isDual);
      document.getElementById("modeDualBtn").className = "seg-btn px-3 py-1.5 rounded-lg border border-[var(--border)] font-medium " + (isDual ? "seg-active" : "text-[var(--muted-foreground)]");
      document.getElementById("modeSingleBtn").className = "seg-btn px-3 py-1.5 rounded-lg border border-[var(--border)] font-medium " + (!isDual ? "seg-active" : "text-[var(--muted-foreground)]");
      requestRender();
    }

    document.getElementById("modeDualBtn").addEventListener("click", () => { setMode("dual"); setCamPreset("lock_zoom"); });
    document.getElementById("modeSingleBtn").addEventListener("click", () => { setMode("single"); setCamPreset("explode_iso"); });

    document.querySelectorAll(".cam-btn").forEach(b => b.addEventListener("click", () => setCamPreset(b.dataset.cam)));
    document.getElementById("chkLabels").addEventListener("change", e => { state.showLabels = e.target.checked; requestRender(); });
    document.getElementById("chkEdges").addEventListener("change", e => { state.showEdges = e.target.checked; requestRender(); });

    document.getElementById("presetXray").addEventListener("click", () => {
      state.vis.own = "trans"; state.vis.sept = "trans"; state.vis.comp = "trans";
      state.vis.bladeA = "solid"; state.vis.rocker = "solid"; state.vis.pivot = "xray"; state.vis.knifeB = "trans";
      buildPartListUI(); requestRender();
    });
    document.getElementById("presetSolid").addEventListener("click", () => {
      state.vis.own = "solid"; state.vis.sept = "solid"; state.vis.comp = "solid";
      state.vis.bladeA = "solid"; state.vis.rocker = "solid"; state.vis.pivot = "solid"; state.vis.knifeB = "solid";
      buildPartListUI(); requestRender();
    });

    const rngPull = document.getElementById("rngPull");
    rngPull.addEventListener("input", () => {
      state.animDir = 0;
      state.pullD = parseFloat(rngPull.value);
      document.getElementById("valPull").textContent = `${state.pullD.toFixed(1)} mm`;
      requestRender();
    });
    document.querySelectorAll(".pull-jump").forEach(b => b.addEventListener("click", () => {
      state.animDir = 0;
      state.pullD = parseFloat(b.dataset.pull);
      rngPull.value = state.pullD;
      document.getElementById("valPull").textContent = `${state.pullD.toFixed(1)} mm`;
      requestRender();
    }));
    document.getElementById("selPlayMode").addEventListener("change", e => {
      state.bladeBTopZ = parseFloat(e.target.value);
      requestRender();
    });

    document.getElementById("btnPlayClose").addEventListener("click", () => {
      setMode("dual");
      if (state.pullD < 10) state.pullD = 125;
      state.animDir = -1;
    });
    document.getElementById("btnPlayOpen").addEventListener("click", () => {
      setMode("dual");
      if (state.pullD > 115) state.pullD = 0;
      state.animDir = +1;
    });
    document.getElementById("btnStopAnim").addEventListener("click", () => { state.animDir = 0; });

    document.getElementById("rngExplode").addEventListener("input", e => {
      state.explode = parseFloat(e.target.value) / 100;
      document.getElementById("valExplode").textContent = `${e.target.value}%`;
      requestRender();
    });
    document.getElementById("rngBladeExt").addEventListener("input", e => {
      state.singleExt = parseFloat(e.target.value);
      document.getElementById("valBladeExt").textContent = `${state.singleExt.toFixed(1)} mm`;
      requestRender();
    });
    document.getElementById("rngManualTheta").addEventListener("input", e => {
      state.manualTheta = parseFloat(e.target.value);
      document.getElementById("valManualTheta").textContent = `${state.manualTheta >= 0 ? "+" : ""}${state.manualTheta.toFixed(1)}°`;
      requestRender();
    });

    // Pointer Orbit / Pan / Zoom
    let dragBtn = -1, lastX = 0, lastY = 0;
    glCanvas.addEventListener("contextmenu", e => e.preventDefault());
    glCanvas.addEventListener("pointerdown", e => {
      dragBtn = e.button; lastX = e.clientX; lastY = e.clientY;
      glCanvas.setPointerCapture(e.pointerId);
    });
    glCanvas.addEventListener("pointermove", e => {
      if (dragBtn < 0) return;
      const dx = e.clientX - lastX, dy = e.clientY - lastY;
      lastX = e.clientX; lastY = e.clientY;
      if (dragBtn === 0 && !e.shiftKey) {
        state.yaw += dx * 0.008;
        state.pitch = Math.max(-1.45, Math.min(1.45, state.pitch + dy * 0.008));
      } else {
        const panScale = state.dist * 0.0018;
        const cy = Math.cos(state.yaw), sy = Math.sin(state.yaw);
        state.target[0] -= dx * cy * panScale;
        state.target[1] -= dx * sy * panScale;
        state.target[2] += dy * panScale;
      }
      requestRender();
    });
    glCanvas.addEventListener("pointerup", () => { dragBtn = -1; });
    glCanvas.addEventListener("wheel", e => {
      e.preventDefault();
      state.dist = Math.max(38, Math.min(480, state.dist * (1 + e.deltaY * 0.001)));
      requestRender();
    }, { passive: false });

    window.addEventListener("resize", requestRender);
    window.addEventListener("themechange", requestRender);

    // Animation loop
    let lastTs = performance.now();
    function tick(ts) {
      const dt = Math.min(0.05, (ts - lastTs) / 1000);
      lastTs = ts;
      if (state.animDir !== 0 && state.mode === "dual") {
        // Slow down smoothly in the critical unlock zone d in [48, 76] so user sees every mm!
        const speed = (state.pullD > 48 && state.pullD < 76) ? 16.0 : 38.0;
        state.pullD += state.animDir * speed * dt;
        if (state.pullD <= 0) { state.pullD = 0; state.animDir = 0; }
        if (state.pullD >= 125) { state.pullD = 125; state.animDir = 0; }
        rngPull.value = state.pullD;
        document.getElementById("valPull").textContent = `${state.pullD.toFixed(1)} mm`;
        dirty = true;
      }
      if (dirty) {
        dirty = false;
        render();
      }
      requestAnimationFrame(tick);
    }

    buildPartListUI();
    setCamPreset("lock_zoom");
    loadRealSTLs().catch(err => {
      document.getElementById("meshBadge").textContent = "加载 STL 失败: " + err.message;
      console.error(err);
    });
    requestAnimationFrame(tick);
  })();
  </script>
</body>
</html>
"""


def main():
    b64, total_tris = pack_real_stls()
    html = HTML_TEMPLATE.replace("__REAL_STL_B64__", b64).replace("__TOTAL_TRIS__", f"{total_tris:,}")

    os.makedirs(os.path.dirname(DOCS_OUT), exist_ok=True)
    with open(DOCS_OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote {DOCS_OUT} ({len(html):,} bytes)")

    with open(ARTIFACT_OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote {ARTIFACT_OUT} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
