#!/usr/bin/env python3
"""
Build the standalone v4.0 Curved Katana-Arc & Coil-Spring Pin Real-STL WebGL 3D Simulator.
Embeds 100% REAL exported v4 STL meshes from v4_curved_spring/stl/*.stl with true circular-arc
sliding kinematics (R_ARC = 1050 mm) and a live compressing 3D ballpoint-pen coil spring!
"""
import os
import struct
import gzip
import base64
import numpy as np
import trimesh

BASE_DIR = "/home/antigravity/instant-double-tanto/v4_curved_spring"
STL_DIR = os.path.join(BASE_DIR, "stl")
DOCS_OUT = os.path.join(BASE_DIR, "docs", "assembly_3d_v4.html")
ARTIFACT_OUT = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5fd97811-be9e-4ed0-90a2-f545b5bd84ed/curved_tanto_v4_3d_simulator.html"

R_ARC = 1050.0
L_H = 98.0
Z_OUTER_P = 6.8
Z_SEPT_N = -1.7
Z_OUTER_N = -6.8
B_T = 3.0
LOCK_H = 5.2
S_PIVOT = -30.0


def tf(m, M):
    c = m.copy()
    c.apply_transform(M)
    return c


def pack_v4_stls():
    T_own = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, -Z_OUTER_P])
    T_sept = trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, Z_SEPT_N])
    T_comp = trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, Z_OUTER_N])
    T_blade = trimesh.transformations.translation_matrix([0, 0, -B_T / 2.0])
    # Rocker local0: centered at pivot (0,0,0), theta=0 reference!
    T_rocker0 = np.array([
        [1, 0, 0, -14.0],
        [0, 0, 1, -LOCK_H / 2.0],
        [0, 1, 0, -5.0],
        [0, 0, 0, 1.0],
    ])
    # Plunger centered at (0,0,0) with top saddle at Z=0, stem pointing down (-Z)!
    T_plunger0 = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([-5.0, -5.0, 0.0])

    parts = {
        "blade": tf(trimesh.load(os.path.join(STL_DIR, "blade_trainer.stl"), force="mesh"), T_blade),
        "own": tf(trimesh.load(os.path.join(STL_DIR, "handle_shell_own.stl"), force="mesh"), T_own),
        "sept": tf(trimesh.load(os.path.join(STL_DIR, "handle_septum.stl"), force="mesh"), T_sept),
        "comp": tf(trimesh.load(os.path.join(STL_DIR, "handle_shell_comp.stl"), force="mesh"), T_comp),
        "rocker": tf(trimesh.load(os.path.join(STL_DIR, "rocker_lock.stl"), force="mesh"), T_rocker0),
        "plunger": tf(trimesh.load(os.path.join(STL_DIR, "spring_plunger.stl"), force="mesh"), T_plunger0),
    }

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
    return base64.b64encode(gz).decode("ascii"), total_tris


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>双短太刀 v4.0 · 武士刀微弧 & 弹簧插销版 真实 STL 3D 仿真</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; padding: 0; overflow-x: hidden; }
    .canvas-stage { position: relative; width: 100%; height: 550px; touch-action: none; user-select: none; }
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
    <!-- Header -->
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3 sm:p-4 flex flex-wrap items-center justify-between gap-3">
      <div class="space-y-0.5">
        <div class="flex flex-wrap items-center gap-2">
          <h1 class="text-base sm:text-lg font-bold tracking-tight">双短太刀 v4.0 · 武士刀微弧 & 弹簧插销版（真实 STL 3D 仿真）</h1>
          <span class="text-xs px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-500 border border-emerald-500/30 font-medium">100% 真实 STL (__TOTAL_TRIS__ 三角面)</span>
          <span class="text-xs px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-500 border border-amber-500/30 font-medium">R=1050mm 恒曲率弧 · 圆珠笔压簧插销</span>
        </div>
        <p class="text-xs text-[var(--muted-foreground)]">还原 Marten 原型矩形圆角握柄与武士刀微弧（Sori）· 刚性短跷跷板 + Ø4.0mm 金属压簧 + 双销联动 · 刀孔底面 45° 防卡倒角</p>
      </div>
      <div class="flex flex-wrap items-center gap-1.5 text-xs">
        <button id="modeDualBtn" class="seg-btn seg-active px-3 py-1.5 rounded-lg border border-[var(--border)] font-medium">双刀圆弧联动（拔刀/合刀）</button>
        <button id="modeSingleBtn" class="seg-btn px-3 py-1.5 rounded-lg border border-[var(--border)] font-medium text-[var(--muted-foreground)] hover:text-[var(--foreground)]">单刀爆炸图（弹簧插销装配）</button>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
      <div class="lg:col-span-8 bg-[var(--card)] border border-[var(--border)] rounded-xl overflow-hidden flex flex-col">
        <!-- Camera Bar -->
        <div class="px-3 py-2 border-b border-[var(--border)] flex flex-wrap items-center justify-between gap-2 text-xs">
          <div class="flex flex-wrap items-center gap-1.5">
            <span class="text-[var(--muted-foreground)] font-medium">视角：</span>
            <button data-cam="iso_curve" class="cam-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)] font-medium">武士刀弧度总览</button>
            <button data-cam="spring_zoom" class="cam-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)]">弹簧插销特写</button>
            <button data-cam="side_xz" class="cam-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)]">正侧剖面 (测间隙)</button>
            <button data-cam="explode_iso" class="cam-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)]">爆炸装配视角</button>
          </div>
          <div class="flex items-center gap-1.5">
            <label class="flex items-center gap-1 cursor-pointer select-none text-[var(--muted-foreground)]">
              <input id="chkLabels" type="checkbox" checked class="accent-[var(--primary)]" />
              <span>3D标注</span>
            </label>
            <label class="flex items-center gap-1 cursor-pointer select-none text-[var(--muted-foreground)]">
              <input id="chkEdges" type="checkbox" checked class="accent-[var(--primary)]" />
              <span>线框轮廓</span>
            </label>
          </div>
        </div>

        <!-- WebGL Stage -->
        <div id="stage" class="canvas-stage">
          <canvas id="glCanvas"></canvas>
          <canvas id="hudCanvas" style="pointer-events:none;"></canvas>
          <div id="telemetryBox" class="hud-overlay absolute top-2.5 left-2.5 pointer-events-none backdrop-blur rounded-lg px-3 py-2 text-xs space-y-1 max-w-[300px] shadow-lg">
            <div class="flex items-center justify-between gap-3">
              <span class="hud-muted">机构状态</span>
              <span id="hudState" class="font-bold text-emerald-400">圆弧解锁滑行</span>
            </div>
            <div class="grid grid-cols-2 gap-x-3 gap-y-0.5 font-mono tabular-nums text-xs">
              <span class="hud-muted">刚性锁块转角 θ:</span>
              <span id="hudTheta" class="text-right font-semibold">+15.00°</span>
              <span class="hud-muted">金属压簧实时长度:</span>
              <span id="hudSpring" class="text-right font-semibold">5.00 mm</span>
              <span class="hud-muted">锁齿与主刀关系:</span>
              <span id="hudGap" class="text-right font-bold text-sky-400">咬合 2.91 mm 🔒</span>
            </div>
          </div>
          <div id="meshBadge" class="hud-overlay hud-muted absolute bottom-2.5 left-2.5 pointer-events-none backdrop-blur rounded-md px-2.5 py-1 text-xs shadow">
            正在解压 v4.0 真实 STL...
          </div>
        </div>

        <!-- Controls -->
        <div class="p-3 border-t border-[var(--border)] space-y-2.5">
          <div id="dualControls" class="space-y-2.5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex flex-wrap items-center gap-1.5 text-xs">
                <button id="btnPlayOpen" class="px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-white font-semibold">▶ 演示：圆弧拔刀（压簧弹锁）</button>
                <button id="btnPlayClose" class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-semibold">▶ 演示：圆弧合刀（零阻力收回）</button>
                <button id="btnStopAnim" class="px-2.5 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--accent)]">暂停</button>
              </div>
              <div class="flex items-center gap-1.5 text-xs">
                <span class="text-[var(--muted-foreground)]">副刀 Z 工况:</span>
                <select id="selPlayMode" class="bg-[var(--background)] border border-[var(--border)] rounded-md px-2 py-1 text-xs font-medium">
                  <option value="-1.95">居中理想 (Z = -1.95 mm)</option>
                  <option value="-2.20" selected>实测贴壁最严苛 (Z = -2.20 mm)</option>
                  <option value="-2.45">极限打印公差 (Z = -2.45 mm)</option>
                </select>
              </div>
            </div>
            <div class="flex items-center gap-3 text-xs">
              <span class="whitespace-nowrap font-medium text-[var(--muted-foreground)]">沿弧拉开 s</span>
              <input id="rngPull" type="range" min="0" max="156" step="0.5" value="150" class="w-full" />
              <span id="valPull" class="font-mono tabular-nums w-20 text-right font-semibold">150.0 mm</span>
            </div>
            <div class="grid grid-cols-3 gap-1.5 text-xs text-center">
              <button data-pull="0" class="pull-jump px-2 py-1 rounded border border-[var(--border)] hover:bg-[var(--accent)]">s=0 弧形短棒合拢</button>
              <button data-pull="82" class="pull-jump px-2 py-1 rounded border border-emerald-500/40 bg-emerald-500/10 text-emerald-500 font-medium">s=82 提前解锁区 (压簧压缩)</button>
              <button data-pull="150" class="pull-jump px-2 py-1 rounded border border-sky-500/40 bg-sky-500/10 text-sky-500 font-medium">s=150 武士刀出鞘锁定 (+15°)</button>
            </div>
          </div>

          <div id="singleControls" class="hidden space-y-2">
            <div class="flex items-center gap-3 text-xs">
              <span class="whitespace-nowrap font-medium text-[var(--muted-foreground)]">Z轴层叠爆炸</span>
              <input id="rngExplode" type="range" min="0" max="100" step="1" value="60" class="w-full" />
              <span id="valExplode" class="font-mono tabular-nums w-14 text-right font-semibold">60%</span>
            </div>
            <div class="flex items-center gap-3 text-xs">
              <span class="whitespace-nowrap font-medium text-[var(--muted-foreground)]">沿弧伸出刀片</span>
              <input id="rngBladeExt" type="range" min="0" max="68" step="0.5" value="68" class="w-full" />
              <span id="valBladeExt" class="font-mono tabular-nums w-16 text-right font-semibold">68.0 mm</span>
            </div>
            <div class="flex items-center gap-3 text-xs">
              <span class="whitespace-nowrap font-medium text-[var(--muted-foreground)]">手动压测试锁块</span>
              <input id="rngManualTheta" type="range" min="-3.6" max="15.0" step="0.1" value="15.0" class="w-full" />
              <span id="valManualTheta" class="font-mono tabular-nums w-16 text-right font-semibold">+15.0°</span>
            </div>
          </div>
        </div>
      </div>

      <div class="lg:col-span-4 space-y-3">
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3 space-y-2.5">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-bold">零件透明度 & 弹簧插销透视</h2>
            <div class="flex gap-1 text-xs">
              <button id="presetXray" class="px-2 py-0.5 rounded border border-[var(--border)] hover:bg-[var(--accent)] font-medium">透视模式</button>
              <button id="presetSolid" class="px-2 py-0.5 rounded border border-[var(--border)] hover:bg-[var(--accent)]">全实心</button>
            </div>
          </div>
          <div id="partList" class="space-y-1.5 text-xs"></div>
        </div>

        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3 space-y-2 text-xs">
          <h2 class="text-sm font-bold flex items-center gap-1.5">
            <span class="inline-block w-2 h-2 rounded-full bg-emerald-500"></span>
            v4.0 武士刀微弧 + 弹簧插销核心亮点
          </h2>
          <ul class="space-y-1.5 text-[var(--muted-foreground)] leading-relaxed">
            <li><strong class="text-[var(--foreground)]">① 恒曲率圆弧（R = 1050 mm）：</strong>刀柄与刀片同圆心弯曲，旋转 180° 后<strong>数学完全重合</strong>！闭合成优美微弯短棒，展开呈现 <strong>148 mm 武士刀弧度（Sori）</strong>且全程保持 0.30 mm 紧配零晃动。</li>
            <li><strong class="text-[var(--foreground)]">② 弹簧插销锁（彻底告别塑料弹片蠕变）：</strong>取消易断长弹片与竖柱！改用 <strong>28 mm 实心刚性锁块</strong> + <strong>14.5 mm 传动横销</strong> + 侧边槽内一颗标准<strong>圆珠笔压簧（Ø4×7~8 mm）</strong>，金属弹力清脆锁死 +15° 永不疲劳！</li>
            <li><strong class="text-[var(--foreground)]">③ 矩形圆角 Marten 外形 + 45° 无卡扣浅盒盖：</strong>还原参考图简洁矩形圆角握柄、阶梯血槽刀身；外壳用 <strong>45° 倒角浅止口</strong>一放即合（绝不断裂），搭配刀孔底面 <strong>0.65 mm 45° 引导倒角</strong>兼顾稳固锁死与顺滑回收。</li>
          </ul>
        </div>
      </div>
    </div>
  </div>

  <script id="real-stl-data" type="application/octet-stream">__REAL_STL_B64__</script>
  <script>
  (function() {
    "use strict";
    const R_ARC = 1050.0;
    const S_PIVOT = -30.0;
    const S_REAR_CL = -94.0;
    const S_TRAVEL = 68.0;
    const Z_BLADE_A = 3.45;
    const LOCK_ANG = 15.0;
    const S_CAM_0 = -40.5;
    const S_CAM_1 = -33.5;
    const SPR_PIN_DU = 3.5, SPR_PIN_DV = -0.55;
    const SPR_S = S_PIVOT + SPR_PIN_DU;
    const SPR_R_OFF = -11.4;
    const SPR_POCK_Z0 = -6.0;

    function arcAng(s) { return s / R_ARC; }
    function arcPt(s, rOff=0) {
      const a = arcAng(s), rad = R_ARC - rOff;
      return [rad * Math.sin(a), R_ARC - rad * Math.cos(a)];
    }

    const M2_OWN_ARC = [[-4.6, 14.4], [-4.6, -14.4]];
    const M2_COMP_ARC = [[-11.8, 12.8], [-11.8, -12.8]];
    const M14_OWN_ARC = [[-24.0, 11.8], [-38.0, -11.8], [-85.0, 12.4], [-91.5, -12.4]];
    const M14_COMP_ARC = [[-48.0, 11.8], [-56.0, -11.8], [-91.5, 12.4], [-85.0, -12.4]];

    const state = {
      mode: "dual",
      pullS: 150.0,
      bladeBTopZ: -2.20,
      explode: 0.60,
      singleExt: 68.0,
      manualTheta: 15.0,
      animDir: 0,
      showLabels: true,
      showEdges: true,
      yaw: -0.42,
      pitch: 0.85,
      dist: 270,
      target: [20, 4, 0],
      vis: {
        own: "trans",
        bladeA: "solid",
        sept: "trans",
        rocker: "solid",
        springPin: "xray",
        comp: "trans",
        hardware: "solid",
        knifeB: "trans",
      }
    };

    const PART_META = [
      { key: "springPin", label: "转轴 + 金属压簧插销",  swatch: "#facc15", modes: [["xray","透视常亮"],["solid","实心"],["hide","隐藏"]] },
      { key: "rocker",    label: "刚性短锁块 (v4.0 STL)", swatch: "#f97316", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "bladeA",    label: "微弧短太刀 A (STL)",   swatch: "#38bdf8", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "own",       label: "+Z 矩形圆角主壳 (STL)", swatch: "#64748b", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "sept",      label: "中隔板 + 压簧槽 (STL)", swatch: "#94a3b8", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "comp",      label: "-Z 副鞘壳 + 弹簧仓",    swatch: "#475569", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "knifeB",    label: "副刀 B 整组 (双刀模式)",swatch: "#a78bfa", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "hardware",  label: "M2×5 / M1.4×6 + 铜螺母",swatch: "#eab308", modes: [["solid","显示"],["hide","隐藏"]] },
    ];

    function mat4I() { return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]); }
    function mat4Mul(a, b) {
      const o = new Float32Array(16);
      for (let c=0;c<4;c++) for (let r=0;r<4;r++)
        o[c*4+r] = a[r]*b[c*4] + a[4+r]*b[c*4+1] + a[8+r]*b[c*4+2] + a[12+r]*b[c*4+3];
      return o;
    }
    function mat4T(x,y,z) { const m=mat4I(); m[12]=x; m[13]=y; m[14]=z; return m; }
    function mat4RX(a) { const c=Math.cos(a), s=Math.sin(a); return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]); }
    function mat4RY(a) { const c=Math.cos(a), s=Math.sin(a); return new Float32Array([c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1]); }
    function mat4RZ(a) { const c=Math.cos(a), s=Math.sin(a); return new Float32Array([c,s,0,0, -s,c,0,0, 0,0,1,0, 0,0,0,1]); }
    function mat4ArcRot(s) { return mat4Mul(mat4T(0, R_ARC, 0), mat4Mul(mat4RZ(arcAng(s)), mat4T(0, -R_ARC, 0))); }
    function mat4ScaleZ(sz) { const m=mat4I(); m[10]=sz; return m; }
    function mat4Persp(fovy, asp, n, f) {
      const t = 1/Math.tan(fovy/2), nf = 1/(n-f);
      return new Float32Array([t/asp,0,0,0, 0,t,0,0, 0,0,(f+n)*nf,-1, 0,0,2*f*n*nf,0]);
    }
    function mat4LookAt(eye, ctr, up) {
      let zx=eye[0]-ctr[0], zy=eye[1]-ctr[1], zz=eye[2]-ctr[2], zl=Math.hypot(zx,zy,zz)||1; zx/=zl; zy/=zl; zz/=zl;
      let xx=up[1]*zz-up[2]*zy, xy=up[2]*zx-up[0]*zz, xz=up[0]*zy-up[1]*zx, xl=Math.hypot(xx,xy,xz)||1; xx/=xl; xy/=xl; xz/=xl;
      let yx=zy*xz-zz*xy, yy=zz*xx-zx*xz, yz=zx*xy-zy*xx;
      return new Float32Array([
        xx,yx,zx,0, xy,yy,zy,0, xz,yz,zz,0,
        -(xx*eye[0]+xy*eye[1]+xz*eye[2]), -(yx*eye[0]+yy*eye[1]+yz*eye[2]), -(zx*eye[0]+zy*eye[1]+zz*eye[2]), 1
      ]);
    }
    function projPt(m, p) {
      const w = m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15];
      return [(m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12])/w, (m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13])/w, (m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14])/w, w];
    }

    const glCanvas = document.getElementById("glCanvas");
    const hudCanvas = document.getElementById("hudCanvas");
    const hudCtx = hudCanvas.getContext("2d");
    const gl = glCanvas.getContext("webgl", { antialias: true, alpha: true, preserveDrawingBuffer: true });
    if (!gl) return;

    const VS = `attribute vec3 aPos, aNorm; uniform mat4 uMVP, uModel; varying vec3 vN, vW;
      void main(){ vec4 w=uModel*vec4(aPos,1.0); vW=w.xyz; vN=normalize(mat3(uModel)*aNorm); gl_Position=uMVP*vec4(aPos,1.0); }`;
    const FS = `precision mediump float; varying vec3 vN, vW; uniform vec4 uCol; uniform vec3 uEye; uniform float uMet, uUnlit;
      void main(){ if(uUnlit>0.5){ gl_FragColor=uCol; return; }
      vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; vec3 V=normalize(uEye-vW);
      vec3 L1=normalize(vec3(0.5,0.7,0.85)), L2=normalize(vec3(-0.6,-0.4,0.4)), L3=normalize(vec3(0.1,-0.8,-0.6));
      float d=0.28+0.12*(N.z*0.5+0.5)+0.60*max(dot(N,L1),0.0)+0.24*max(dot(N,L2),0.0)+0.12*max(dot(N,L3),0.0);
      float sp=pow(max(dot(N,normalize(L1+V)),0.0),mix(24.0,56.0,uMet))*mix(0.22,0.55,uMet);
      float fr=pow(1.0-max(dot(N,V),0.0),2.5)*0.12;
      gl_FragColor=vec4(uCol.rgb*d+vec3(sp+fr), uCol.a); }`;

    function mkS(t,s){ const sh=gl.createShader(t); gl.shaderSource(sh,s); gl.compileShader(sh); return sh; }
    const prog = gl.createProgram();
    gl.attachShader(prog, mkS(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, mkS(gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(prog); gl.useProgram(prog);
    const loc = {
      aPos: gl.getAttribLocation(prog,"aPos"), aNorm: gl.getAttribLocation(prog,"aNorm"),
      uMVP: gl.getUniformLocation(prog,"uMVP"), uModel: gl.getUniformLocation(prog,"uModel"),
      uCol: gl.getUniformLocation(prog,"uCol"), uEye: gl.getUniformLocation(prog,"uEye"),
      uMet: gl.getUniformLocation(prog,"uMet"), uUnlit: gl.getUniformLocation(prog,"uUnlit")
    };

    function createGPUMesh(verts, faces) {
      const nF = faces.length / 3;
      const pos = new Float32Array(nF*9), norm = new Float32Array(nF*9);
      const edgeMap = new Map(), fN = new Float32Array(nF*3);
      for (let i=0;i<nF;i++){
        const i0=faces[i*3], i1=faces[i*3+1], i2=faces[i*3+2];
        const x0=verts[i0*3],y0=verts[i0*3+1],z0=verts[i0*3+2], x1=verts[i1*3],y1=verts[i1*3+1],z1=verts[i1*3+2], x2=verts[i2*3],y2=verts[i2*3+1],z2=verts[i2*3+2];
        let nx=(y1-y0)*(z2-z0)-(z1-z0)*(y2-y0), ny=(z1-z0)*(x2-x0)-(x1-x0)*(z2-z0), nz=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0);
        const l=Math.hypot(nx,ny,nz)||1; nx/=l; ny/=l; nz/=l; fN[i*3]=nx; fN[i*3+1]=ny; fN[i*3+2]=nz;
        const o=i*9; pos[o]=x0;pos[o+1]=y0;pos[o+2]=z0; pos[o+3]=x1;pos[o+4]=y1;pos[o+5]=z1; pos[o+6]=x2;pos[o+7]=y2;pos[o+8]=z2;
        norm[o]=nx;norm[o+1]=ny;norm[o+2]=nz; norm[o+3]=nx;norm[o+4]=ny;norm[o+5]=nz; norm[o+6]=nx;norm[o+7]=ny;norm[o+8]=nz;
        for (const [p,q] of [[i0,i1],[i1,i2],[i2,i0]]) {
          const a=Math.min(p,q), b=Math.max(p,q), k=a*65536+b, pv=edgeMap.get(k);
          if (pv===undefined) edgeMap.set(k, i);
          else if (pv>=0) edgeMap.set(k, (nx*fN[pv*3]+ny*fN[pv*3+1]+nz*fN[pv*3+2]) < 0.86 ? -2 : -1);
        }
      }
      const ea=[];
      for (const [k,v] of edgeMap.entries()) if (v===-2) {
        const a=Math.floor(k/65536), b=k%65536;
        ea.push(verts[a*3],verts[a*3+1],verts[a*3+2], verts[b*3],verts[b*3+1],verts[b*3+2]);
      }
      const ef=new Float32Array(ea);
      const pb=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,pb); gl.bufferData(gl.ARRAY_BUFFER,pos,gl.STATIC_DRAW);
      const nb=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,nb); gl.bufferData(gl.ARRAY_BUFFER,norm,gl.STATIC_DRAW);
      const eb=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,eb); gl.bufferData(gl.ARRAY_BUFFER,ef,gl.STATIC_DRAW);
      return { pb, nb, count: nF*3, eb, edgeCount: ef.length/3 };
    }

    function makeCyl(r1, r2, len, axis, seg=20) {
      const v=[], f=[], h=len/2;
      for (let i=0;i<seg;i++){
        const a=i/seg*Math.PI*2, c=Math.cos(a), s=Math.sin(a);
        if (axis==="y"){ v.push(r1*c,-h,r1*s, r2*c,h,r2*s); } else { v.push(r1*c,r1*s,-h, r2*c,r2*s,h); }
      }
      const cb=v.length/3; v.push(0,axis==="y"?-h:0,axis==="y"?0:-h);
      const ct=v.length/3; v.push(0,axis==="y"? h:0,axis==="y"?0: h);
      for (let i=0;i<seg;i++){ const ni=(i+1)%seg; f.push(i*2,ni*2,ni*2+1, i*2,ni*2+1,i*2+1, cb,ni*2,i*2, ct,i*2+1,ni*2+1); }
      return createGPUMesh(new Float32Array(v), new Uint16Array(f));
    }

    // 3D Helical Ballpoint-Pen Coil Spring mesh (unit Z in [0, 1], OD = 4.0 mm, wire = 0.42 mm!)
    function makeHelixSpring(turns=6.5, R=1.78, wr=0.22, nSteps=110, nTube=8) {
      const v=[], f=[];
      for (let i=0;i<=nSteps;i++){
        const t=i/nSteps, ang=t*turns*Math.PI*2;
        const cx=R*Math.cos(ang), cy=R*Math.sin(ang), cz=t;
        const tx=-Math.sin(ang), ty=Math.cos(ang);
        const rx=Math.cos(ang), ry=Math.sin(ang);
        for (let j=0;j<nTube;j++){
          const ph=j/nTube*Math.PI*2, cp=Math.cos(ph), sp=Math.sin(ph);
          v.push(cx + wr*cp*rx, cy + wr*cp*ry, cz + wr*sp*0.18);
        }
      }
      for (let i=0;i<nSteps;i++){
        for (let j=0;j<nTube;j++){
          const nj=(j+1)%nTube, a=i*nTube+j, b=i*nTube+nj, c=(i+1)*nTube+nj, d=(i+1)*nTube+j;
          f.push(a,b,c, a,c,d);
        }
      }
      return createGPUMesh(new Float32Array(v), new Uint16Array(f));
    }

    const meshes = {};
    let rockerVerts = null;

    async function loadSTLs() {
      const b64 = document.getElementById("real-stl-data").textContent.trim();
      const raw = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
      const ds = new DecompressionStream("gzip");
      const w = ds.writable.getWriter(); w.write(raw); w.close();
      const bytes = new Uint8Array(await new Response(ds.readable).arrayBuffer());
      const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
      let off = 0, totalTris = 0;
      const nP = dv.getUint16(off, true); off += 2;
      for (let p=0;p<nP;p++){
        const nl = dv.getUint8(off); off++;
        let name=""; for (let k=0;k<nl;k++) name += String.fromCharCode(dv.getUint8(off+k)); off += nl;
        const nV = dv.getUint32(off, true); off += 4;
        const nF = dv.getUint32(off, true); off += 4;
        totalTris += nF;
        const rd = (n) => { const a=new Int16Array(n); for(let i=0;i<n;i++){a[i]=dv.getInt16(off,true);off+=2;} return a; };
        const dx=rd(nV), dy=rd(nV), dz=rd(nV), df0=rd(nF), df1=rd(nF), df2=rd(nF);
        const verts = new Float32Array(nV*3); let ax=0,ay=0,az=0;
        for (let i=0;i<nV;i++){ ax+=dx[i]; ay+=dy[i]; az+=dz[i]; verts[i*3]=ax/100; verts[i*3+1]=ay/100; verts[i*3+2]=az/100; }
        const faces = new Uint16Array(nF*3); let af=0;
        for (let i=0;i<nF;i++){ af+=df0[i]; faces[i*3]=af; faces[i*3+1]=af+df1[i]; faces[i*3+2]=af+df2[i]; }
        if (name==="rocker") rockerVerts = verts;
        meshes[name] = createGPUMesh(verts, faces);
      }
      meshes.pivotPin = makeCyl(0.875, 0.875, 22.0, "y", 22);
      meshes.crossPin = makeCyl(0.875, 0.875, 14.5, "y", 22);
      meshes.coilSpring = makeHelixSpring();
      meshes.m2Ins = makeCyl(1.5, 1.5, 2.2, "z", 14);
      meshes.m2Scr = makeCyl(2.5, 1.0, 5.0, "z", 14);
      meshes.m14Scr = makeCyl(1.5, 0.7, 5.8, "z", 12);
      document.getElementById("meshBadge").textContent = `已加载 6 个 v4.0 真实打印 STL (${totalTris.toLocaleString()} 三角面) · 恒曲率圆弧 + 压簧插销`;
      requestRender();
    }

    function rockerTelemetry(thDeg) {
      if (!rockerVerts) return { toothZ: 1.05, camZ: -2.45 };
      const r = thDeg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
      let toothZ = -99, camZ = 99;
      for (let i=0;i<rockerVerts.length;i+=3){
        const u=rockerVerts[i], v=rockerVerts[i+2], zu=u*s+v*c;
        if (u > 4.0 && zu > toothZ) toothZ = zu;
        if (u < -2.0 && zu < camZ) camZ = zu;
      }
      return { toothZ, camZ };
    }
    function solveTheta(zTop) {
      for (let th=-5.5; th<=LOCK_ANG; th+=0.05) if (rockerTelemetry(th).camZ <= zTop) return th;
      return LOCK_ANG;
    }
    function computeKin(pullS, zb) {
      const ext = Math.min(pullS, S_TRAVEL);
      const sReach = pullS - (S_REAR_CL + ext) - 166.5;
      const unTh = solveTheta(zb);
      let theta;
      if (sReach <= S_CAM_0 + 1.0) theta = unTh;
      else if (sReach >= S_CAM_1) theta = LOCK_ANG;
      else { const f=(S_CAM_1-sReach)/(S_CAM_1-(S_CAM_0+1.0)); theta = LOCK_ANG + (unTh-LOCK_ANG)*f*f*(3-2*f); }
      return { ext, theta };
    }

    let dirty = true;
    function requestRender() { dirty = true; }

    function drawMesh(m, mod, vp, col, met, edges) {
      gl.uniformMatrix4fv(loc.uMVP, false, mat4Mul(vp, mod));
      gl.uniformMatrix4fv(loc.uModel, false, mod);
      gl.uniform4fv(loc.uCol, col);
      gl.uniform1f(loc.uMet, met);
      gl.uniform1f(loc.uUnlit, 0.0);
      gl.bindBuffer(gl.ARRAY_BUFFER, m.pb); gl.enableVertexAttribArray(loc.aPos); gl.vertexAttribPointer(loc.aPos,3,gl.FLOAT,false,0,0);
      gl.bindBuffer(gl.ARRAY_BUFFER, m.nb); gl.enableVertexAttribArray(loc.aNorm); gl.vertexAttribPointer(loc.aNorm,3,gl.FLOAT,false,0,0);
      gl.drawArrays(gl.TRIANGLES, 0, m.count);
      if (edges && m.eb && m.edgeCount>0 && state.showEdges) {
        gl.uniform1f(loc.uUnlit, 1.0);
        const isL = document.documentElement.classList.contains("light");
        gl.uniform4fv(loc.uCol, col[3]<0.99 ? [col[0]*0.7,col[1]*0.7,col[2]*0.7,0.3] : (isL?[0.1,0.14,0.2,0.35]:[0.05,0.08,0.14,0.45]));
        gl.bindBuffer(gl.ARRAY_BUFFER, m.eb); gl.vertexAttribPointer(loc.aPos,3,gl.FLOAT,false,0,0);
        gl.disableVertexAttribArray(loc.aNorm); gl.drawArrays(gl.LINES, 0, m.edgeCount); gl.enableVertexAttribArray(loc.aNorm);
      }
    }

    function resize() {
      const st = document.getElementById("stage"), dpr = Math.min(window.devicePixelRatio||1, 2);
      const w=Math.round(st.clientWidth*dpr), h=Math.round(st.clientHeight*dpr);
      if (glCanvas.width!==w || glCanvas.height!==h){ glCanvas.width=w; glCanvas.height=h; hudCanvas.width=w; hudCanvas.height=h; gl.viewport(0,0,w,h); dirty=true; }
    }

    function render() {
      resize();
      if (!meshes.blade) return;
      const isL = document.documentElement.classList.contains("light");
      gl.clearColor(isL?0.95:0.055, isL?0.97:0.085, isL?0.99:0.145, 1.0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);

      const cp=Math.cos(state.pitch), sp=Math.sin(state.pitch), cy=Math.cos(state.yaw), sy=Math.sin(state.yaw);
      const eye = [state.target[0]+state.dist*cp*sy, state.target[1]-state.dist*cp*cy, state.target[2]+state.dist*sp];
      const vp = mat4Mul(mat4Persp(34*Math.PI/180, glCanvas.width/Math.max(1,glCanvas.height), 1, 1000), mat4LookAt(eye, state.target, [0,0,1]));
      gl.uniform3fv(loc.uEye, eye);

      let extA, thetaA;
      if (state.mode==="dual"){ const k=computeKin(state.pullS, state.bladeBTopZ); extA=k.ext; thetaA=k.theta; }
      else { extA=state.singleExt; thetaA=state.manualTheta; }

      // Compute exact cross-pin & coil spring height
      const rad = thetaA * Math.PI / 180;
      const pinZ = SPR_PIN_DU * Math.sin(rad) + SPR_PIN_DV * Math.cos(rad);
      const plungerTopZ = pinZ - 0.875;
      const springLen = Math.max(2.6, (plungerTopZ - 1.05) - SPR_POCK_Z0);

      const tele = rockerTelemetry(thetaA);
      const gapToA = 1.70 - tele.toothZ;
      document.getElementById("hudTheta").textContent = `${thetaA>=0?"+":""}${thetaA.toFixed(2)}°`;
      document.getElementById("hudSpring").textContent = `${springLen.toFixed(2)} mm (压簧)`;
      const gapEl = document.getElementById("hudGap"), stEl = document.getElementById("hudState");
      if (gapToA >= 0.40) {
        gapEl.textContent = `净空 +${gapToA.toFixed(2)} mm ✓`; gapEl.className="text-right font-bold text-emerald-400";
        stEl.textContent = "圆弧解锁 · 零阻力滑行"; stEl.className="font-bold text-emerald-400";
      } else if (gapToA <= -1.20) {
        gapEl.textContent = `咬合 ${(-gapToA).toFixed(2)} mm 🔒`; gapEl.className="text-right font-bold text-sky-400";
        stEl.textContent = "压簧强力锁定 (+15°)"; stEl.className="font-bold text-sky-400";
      } else {
        gapEl.textContent = `${gapToA>=0?"+":""}${gapToA.toFixed(2)} mm`; gapEl.className="text-right font-bold text-amber-400";
        stEl.textContent = "解锁/锁定过渡中"; stEl.className="font-bold text-amber-400";
      }

      const opQ=[], trQ=[], xrQ=[];
      const push = (vm, mesh, mat, rgb, aT, met) => {
        if (vm==="hide") return;
        if (vm==="solid") opQ.push({mesh,mat,col:[rgb[0],rgb[1],rgb[2],1],met});
        else if (vm==="trans") trQ.push({mesh,mat,col:[rgb[0],rgb[1],rgb[2],aT],met});
        else if (vm==="xray") xrQ.push({mesh,mat,col:[rgb[0],rgb[1],rgb[2],0.96],met});
      };

      const exp = state.mode==="single" ? state.explode : 0;
      const zOwn = exp*26, zBld = exp*13, zSep = 0, zComp = -exp*22;

      const pPiv = arcPt(S_PIVOT, 0);
      const matPivFrame = mat4Mul(mat4T(pPiv[0], pPiv[1], zSep), mat4RZ(arcAng(S_PIVOT)));
      const matRockerA = mat4Mul(matPivFrame, mat4RY(-rad));
      const matBladeA = mat4Mul(mat4T(0, 0, Z_BLADE_A + zBld), mat4ArcRot(S_REAR_CL + extA));

      push(state.vis.own,    meshes.own,    mat4T(0,0,zOwn),  [0.34,0.42,0.54], 0.24, 0.16);
      push(state.vis.bladeA, meshes.blade,  matBladeA,        [0.30,0.74,0.95], 0.38, 0.75);
      push(state.vis.sept,   meshes.sept,   mat4T(0,0,zSep),  [0.54,0.62,0.72], 0.28, 0.16);
      push(state.vis.comp,   meshes.comp,   mat4T(0,0,zComp), [0.25,0.32,0.44], 0.24, 0.16);
      push(state.vis.rocker, meshes.rocker, matRockerA,       [0.98,0.48,0.08], 0.45, 0.25);

      // Pivot pin + Cross pin + Coil spring + Plunger!
      const pSpr = arcPt(SPR_S, SPR_R_OFF);
      const matPivotPinA = mat4Mul(mat4T(pPiv[0], pPiv[1], zSep + exp*5), mat4RZ(arcAng(S_PIVOT)));
      const pCrossC = arcPt(SPR_S, -5.05);
      const matCrossPinA = mat4Mul(mat4T(pCrossC[0], pCrossC[1], zSep + pinZ + exp*4), mat4RZ(arcAng(SPR_S)));
      const matPlungerA = mat4T(pSpr[0], pSpr[1], zSep + plungerTopZ - exp*8);
      const matSpringA = mat4Mul(mat4T(pSpr[0], pSpr[1], zComp + SPR_POCK_Z0 + exp*4), mat4ScaleZ(springLen));

      push(state.vis.springPin, meshes.pivotPin,   matPivotPinA, [1.0, 0.84, 0.12], 0.6, 0.5);
      push(state.vis.springPin, meshes.crossPin,   matCrossPinA, [0.15, 0.90, 0.75], 0.6, 0.6);
      push(state.vis.springPin, meshes.plunger,    matPlungerA,  [0.96, 0.72, 0.18], 0.6, 0.35);
      push(state.vis.springPin, meshes.coilSpring, matSpringA,   [0.92, 0.94, 0.98], 0.7, 0.95);

      if (state.vis.hardware==="solid") {
        for (const [s,r] of M2_OWN_ARC) { const p=arcPt(s,r); opQ.push({mesh:meshes.m2Ins,mat:mat4T(p[0],p[1],zSep+0.5),col:[0.88,0.68,0.18,1],met:0.85}); opQ.push({mesh:meshes.m2Scr,mat:mat4Mul(mat4T(p[0],p[1],4.1+zOwn+exp*11),mat4RX(Math.PI)),col:[0.8,0.84,0.9,1],met:0.9}); }
        for (const [s,r] of M2_COMP_ARC){ const p=arcPt(s,r); opQ.push({mesh:meshes.m2Ins,mat:mat4T(p[0],p[1],zSep-0.5),col:[0.88,0.68,0.18,1],met:0.85}); opQ.push({mesh:meshes.m2Scr,mat:mat4T(p[0],p[1],-4.1+zComp-exp*11),col:[0.8,0.84,0.9,1],met:0.9}); }
        for (const [s,r] of M14_OWN_ARC){ const p=arcPt(s,r); opQ.push({mesh:meshes.m14Scr,mat:mat4Mul(mat4T(p[0],p[1],4.8+zOwn+exp*11),mat4RX(Math.PI)),col:[0.66,0.72,0.8,1],met:0.85}); }
        for (const [s,r] of M14_COMP_ARC){const p=arcPt(s,r); opQ.push({mesh:meshes.m14Scr,mat:mat4T(p[0],p[1],-4.8+zComp-exp*11),col:[0.66,0.72,0.8,1],met:0.85}); }
      }

      if (state.mode==="dual" && state.vis.knifeB!=="hide") {
        const dzPlayB = state.bladeBTopZ - (-1.95);
        const matBaseB = mat4Mul(mat4ArcRot(state.pullS), mat4RY(Math.PI));
        const bVis = state.vis.knifeB;
        const matBladeB = mat4Mul(mat4T(0,0,dzPlayB), mat4Mul(matBaseB, matBladeA));
        opQ.push({mesh:meshes.blade, mat:matBladeB, col:[0.66,0.46,0.96,1], met:0.68});
        push(bVis, meshes.own,  matBaseB, [0.30,0.36,0.60], 0.16, 0.15);
        push(bVis, meshes.sept, matBaseB, [0.45,0.50,0.72], 0.20, 0.15);
        push(bVis, meshes.comp, matBaseB, [0.22,0.26,0.48], 0.16, 0.15);
        push(bVis==="solid"?"solid":"trans", meshes.rocker, mat4Mul(matBaseB, matRockerA), [0.96,0.62,0.18], 0.45, 0.25);
        push(state.vis.springPin==="hide"?"hide":(bVis==="solid"?"solid":"xray"), meshes.coilSpring, mat4Mul(matBaseB, matSpringA), [0.9,0.93,0.98], 0.7, 0.95);
      }

      gl.disable(gl.BLEND); gl.depthMask(true); gl.disable(gl.CULL_FACE);
      for (const it of opQ) drawMesh(it.mesh, it.mat, vp, it.col, it.met, true);

      if (trQ.length) {
        gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.enable(gl.CULL_FACE);
        for (const c of [gl.FRONT, gl.BACK]) { gl.cullFace(c); for (const it of trQ) drawMesh(it.mesh, it.mat, vp, it.col, it.met, c===gl.BACK); }
        gl.disable(gl.CULL_FACE); gl.depthMask(true);
      }
      if (xrQ.length) {
        gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
        for (const it of xrQ) drawMesh(it.mesh, it.mat, vp, it.col, it.met, false);
        gl.enable(gl.DEPTH_TEST);
      }

      // 2D Callout Labels
      const dpr = Math.min(window.devicePixelRatio||1, 2);
      hudCtx.clearRect(0, 0, hudCanvas.width, hudCanvas.height);
      if (state.showLabels) {
        const pT = arcPt(-17.5, 0);
        const lbs = [
          { p: [pPiv[0], pPiv[1], 0], text: "Ø1.75 主转轴", color: "#eab308", dx: -48, dy: -32 },
          { p: [pSpr[0], pSpr[1], zComp + SPR_POCK_Z0 + springLen*0.5], text: "Ø4×8 圆珠笔压簧 + 插销", color: "#14b8a6", dx: -52, dy: 42 },
          { p: [pT[0], pT[1], tele.toothZ], text: gapToA>=0.4 ? `净空 +${gapToA.toFixed(2)}mm ✓` : `垂直锁死 ${(-gapToA).toFixed(2)}mm`, color: gapToA>=0.4?"#10b981":"#38bdf8", dx: 34, dy: -28 },
        ];
        hudCtx.save(); hudCtx.scale(dpr, dpr);
        const cw=hudCanvas.width/dpr, ch=hudCanvas.height/dpr;
        hudCtx.font="600 12px system-ui, -apple-system, sans-serif";
        for (const lb of lbs) {
          const ndc=projPt(vp, lb.p); if (ndc[3]<=0||ndc[2]<-1||ndc[2]>1) continue;
          const sx=(ndc[0]*0.5+0.5)*cw, sy=(-ndc[1]*0.5+0.5)*ch;
          if (sx<8||sx>cw-8||sy<8||sy>ch-8) continue;
          const tx=Math.max(8,Math.min(cw-150,sx+lb.dx)), ty=Math.max(22,Math.min(ch-14,sy+lb.dy));
          hudCtx.strokeStyle=lb.color; hudCtx.lineWidth=1.4; hudCtx.beginPath(); hudCtx.moveTo(sx,sy); hudCtx.lineTo(tx,ty); hudCtx.stroke();
          hudCtx.fillStyle=lb.color; hudCtx.beginPath(); hudCtx.arc(sx,sy,3.2,0,Math.PI*2); hudCtx.fill();
          const tw=hudCtx.measureText(lb.text).width;
          hudCtx.fillStyle=isL?"rgba(255,255,255,0.92)":"rgba(15,23,42,0.90)";
          hudCtx.strokeStyle=lb.color; hudCtx.lineWidth=1; hudCtx.beginPath(); hudCtx.roundRect(tx-4,ty-14,tw+12,20,5); hudCtx.fill(); hudCtx.stroke();
          hudCtx.fillStyle=isL?"#0f172a":"#f8fafc"; hudCtx.fillText(lb.text, tx+2, ty);
        }
        hudCtx.restore();
      }
    }

    function buildParts() {
      const el = document.getElementById("partList"); el.innerHTML="";
      for (const p of PART_META) {
        const row = document.createElement("div"); row.className="flex items-center justify-between gap-2 py-1 border-b border-[var(--border)]/60 last:border-0";
        row.innerHTML = `<div class="flex items-center gap-1.5 min-w-0"><span class="w-2.5 h-2.5 rounded-sm shrink-0" style="background:${p.swatch}"></span><span class="truncate font-medium">${p.label}</span></div>`;
        const grp = document.createElement("div"); grp.className="flex items-center gap-1 shrink-0";
        for (const [v,l] of p.modes) {
          const b = document.createElement("button"); b.textContent=l;
          b.className="px-2 py-0.5 rounded border text-xs "+(state.vis[p.key]===v?"seg-active font-semibold":"border-[var(--border)] text-[var(--muted-foreground)]");
          b.onclick=()=>{ state.vis[p.key]=v; buildParts(); requestRender(); };
          grp.appendChild(b);
        }
        row.appendChild(grp); el.appendChild(row);
      }
    }

    function setCam(n) {
      if (n==="iso_curve") { state.yaw=-0.12; state.pitch=1.18; state.dist=295; state.target=[35, 6, 0]; }
      else if (n==="spring_zoom") { state.yaw=-0.45; state.pitch=0.35; state.dist=78; state.target=[-27, -4, -1]; }
      else if (n==="side_xz") { state.yaw=0.0; state.pitch=0.02; state.dist=96; state.target=[-28, 0, 0]; }
      else if (n==="explode_iso") { setMode("single"); state.explode=0.65; document.getElementById("rngExplode").value=65; document.getElementById("valExplode").textContent="65%"; state.yaw=-0.58; state.pitch=0.36; state.dist=195; state.target=[-38, 2, 1]; }
      requestRender();
    }
    function setMode(m) {
      state.mode=m; state.animDir=0; const d=m==="dual";
      document.getElementById("dualControls").classList.toggle("hidden", !d);
      document.getElementById("singleControls").classList.toggle("hidden", d);
      document.getElementById("modeDualBtn").className="seg-btn px-3 py-1.5 rounded-lg border border-[var(--border)] font-medium "+(d?"seg-active":"text-[var(--muted-foreground)]");
      document.getElementById("modeSingleBtn").className="seg-btn px-3 py-1.5 rounded-lg border border-[var(--border)] font-medium "+(!d?"seg-active":"text-[var(--muted-foreground)]");
      requestRender();
    }

    document.getElementById("modeDualBtn").onclick=()=>{ setMode("dual"); setCam("iso_curve"); };
    document.getElementById("modeSingleBtn").onclick=()=>{ setMode("single"); setCam("explode_iso"); };
    document.querySelectorAll(".cam-btn").forEach(b=>b.onclick=()=>setCam(b.dataset.cam));
    document.getElementById("chkLabels").onchange=e=>{ state.showLabels=e.target.checked; requestRender(); };
    document.getElementById("chkEdges").onchange=e=>{ state.showEdges=e.target.checked; requestRender(); };
    document.getElementById("presetXray").onclick=()=>{ state.vis={own:"trans",bladeA:"solid",sept:"trans",rocker:"solid",springPin:"xray",comp:"trans",hardware:"solid",knifeB:"trans"}; buildParts(); requestRender(); };
    document.getElementById("presetSolid").onclick=()=>{ state.vis={own:"solid",bladeA:"solid",sept:"solid",rocker:"solid",springPin:"solid",comp:"solid",hardware:"solid",knifeB:"solid"}; buildParts(); requestRender(); };

    const rngPull = document.getElementById("rngPull");
    rngPull.oninput=()=>{ state.animDir=0; state.pullS=parseFloat(rngPull.value); document.getElementById("valPull").textContent=`${state.pullS.toFixed(1)} mm`; requestRender(); };
    document.querySelectorAll(".pull-jump").forEach(b=>b.onclick=()=>{ state.animDir=0; state.pullS=parseFloat(b.dataset.pull); rngPull.value=state.pullS; document.getElementById("valPull").textContent=`${state.pullS.toFixed(1)} mm`; requestRender(); });
    document.getElementById("selPlayMode").onchange=e=>{ state.bladeBTopZ=parseFloat(e.target.value); requestRender(); };
    document.getElementById("btnPlayClose").onclick=()=>{ setMode("dual"); if(state.pullS<10) state.pullS=150; state.animDir=-1; };
    document.getElementById("btnPlayOpen").onclick=()=>{ setMode("dual"); if(state.pullS>140) state.pullS=0; state.animDir=+1; };
    document.getElementById("btnStopAnim").onclick=()=>{ state.animDir=0; };
    document.getElementById("rngExplode").oninput=e=>{ state.explode=parseFloat(e.target.value)/100; document.getElementById("valExplode").textContent=`${e.target.value}%`; requestRender(); };
    document.getElementById("rngBladeExt").oninput=e=>{ state.singleExt=parseFloat(e.target.value); document.getElementById("valBladeExt").textContent=`${state.singleExt.toFixed(1)} mm`; requestRender(); };
    document.getElementById("rngManualTheta").oninput=e=>{ state.manualTheta=parseFloat(e.target.value); document.getElementById("valManualTheta").textContent=`${state.manualTheta>=0?"+":""}${state.manualTheta.toFixed(1)}°`; requestRender(); };

    let db=-1, lx=0, ly=0;
    glCanvas.oncontextmenu=e=>e.preventDefault();
    glCanvas.onpointerdown=e=>{ db=e.button; lx=e.clientX; ly=e.clientY; glCanvas.setPointerCapture(e.pointerId); };
    glCanvas.onpointermove=e=>{
      if(db<0) return; const dx=e.clientX-lx, dy=e.clientY-ly; lx=e.clientX; ly=e.clientY;
      if(db===0&&!e.shiftKey){ state.yaw+=dx*0.008; state.pitch=Math.max(-1.45,Math.min(1.45,state.pitch+dy*0.008)); }
      else { const ps=state.dist*0.0018, cy=Math.cos(state.yaw), sy=Math.sin(state.yaw); state.target[0]-=dx*cy*ps; state.target[1]-=dx*sy*ps; state.target[2]+=dy*ps; }
      requestRender();
    };
    glCanvas.onpointerup=()=>{ db=-1; };
    glCanvas.addEventListener("wheel", e=>{ e.preventDefault(); state.dist=Math.max(40,Math.min(500,state.dist*(1+e.deltaY*0.001))); requestRender(); }, {passive:false});
    window.addEventListener("resize", requestRender);
    window.addEventListener("themechange", requestRender);

    let lt=performance.now();
    function tick(ts) {
      const dt=Math.min(0.05,(ts-lt)/1000); lt=ts;
      if (state.animDir!==0 && state.mode==="dual") {
        const sp = (state.pullS>62 && state.pullS<106) ? 20.0 : 48.0;
        state.pullS += state.animDir*sp*dt;
        if (state.pullS<=0){ state.pullS=0; state.animDir=0; }
        if (state.pullS>=150){ state.pullS=150; state.animDir=0; }
        rngPull.value=state.pullS; document.getElementById("valPull").textContent=`${state.pullS.toFixed(1)} mm`; dirty=true;
      }
      if (dirty){ dirty=false; render(); }
      requestAnimationFrame(tick);
    }
    buildParts(); setCam("iso_curve"); loadSTLs().catch(e=>console.error(e)); requestAnimationFrame(tick);
  })();
  </script>
</body>
</html>
"""


def main():
    b64, tris = pack_v4_stls()
    html = HTML_TEMPLATE.replace("__REAL_STL_B64__", b64).replace("__TOTAL_TRIS__", f"{tris:,}")
    os.makedirs(os.path.dirname(DOCS_OUT), exist_ok=True)
    with open(DOCS_OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote {DOCS_OUT} ({len(html):,} bytes)")
    with open(ARTIFACT_OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote {ARTIFACT_OUT} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
