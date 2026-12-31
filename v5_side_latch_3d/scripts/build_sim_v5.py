#!/usr/bin/env python3
"""
Build the standalone v5.0 Curved Katana-Arc + "+Y" Straight-Action Coil-Spring Latch
+ M4 Ball Plunger Real-STL WebGL 3D Simulator.
Embeds 100% REAL exported v5 STL meshes from v5_side_latch_3d/stl/*.stl!
"""
import os
import struct
import gzip
import base64
import numpy as np
import trimesh

BASE_DIR = "/home/antigravity/instant-double-tanto/v5_side_latch_3d"
STL_DIR = os.path.join(BASE_DIR, "stl")
DOCS_OUT = os.path.join(BASE_DIR, "docs", "assembly_3d_v5.html")
ARTIFACT_OUT = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5fd97811-be9e-4ed0-90a2-f545b5bd84ed/side_latch_tanto_v5_3d_simulator.html"

L_H = 98.0
Z_OUTER_P = 5.70
Z_SEPT_N = -0.50
Z_OUTER_N = -5.70
B_T = 3.00
LATCH_Z_HALF = 3.65


def tf(m, M):
    c = m.copy()
    c.apply_transform(M)
    return c


def pack_v5_stls():
    T_own = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]) @ trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, -Z_OUTER_P])
    T_sept = trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, Z_SEPT_N])
    T_comp = trimesh.transformations.translation_matrix([-(L_H + 1.0), 0, Z_OUTER_N])
    T_blade = trimesh.transformations.translation_matrix([0, 0, -B_T / 2.0])
    T_latch = trimesh.transformations.translation_matrix([-10.0, 0.0, -LATCH_Z_HALF])

    parts = {
        "blade": tf(trimesh.load(os.path.join(STL_DIR, "blade_trainer.stl"), force="mesh"), T_blade),
        "own": tf(trimesh.load(os.path.join(STL_DIR, "handle_shell_own.stl"), force="mesh"), T_own),
        "sept": tf(trimesh.load(os.path.join(STL_DIR, "handle_septum_thin.stl"), force="mesh"), T_sept),
        "comp": tf(trimesh.load(os.path.join(STL_DIR, "handle_shell_comp.stl"), force="mesh"), T_comp),
        "latch": tf(trimesh.load(os.path.join(STL_DIR, "side_latch.stl"), force="mesh"), T_latch),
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
  <title>双短太刀 v5.0 · +Y 直压卡簧锁 & M4 波珠微弧版（真实 STL 3D 仿真）</title>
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
          <h1 class="text-base sm:text-lg font-bold tracking-tight">双短太刀 v5.0 · +Y 直压卡簧锁 &amp; M4 波珠微弧版（真实 STL 3D 仿真）</h1>
          <span class="text-xs px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-500 border border-emerald-500/30 font-medium">100% 真实 STL (__TOTAL_TRIS__ 三角面)</span>
          <span class="text-xs px-2 py-0.5 rounded-full bg-sky-500/15 text-sky-400 border border-sky-500/30 font-medium">11.4mm 超薄 · 无转轴 · 波珠螺丝</span>
        </div>
        <p class="text-xs text-[var(--muted-foreground)]">无翘翘板/无转轴/无 M1.4 自攻！刚性一体 +Y 直动卡簧块 + Ø4×8–9mm 圆珠笔压簧 + M4 波珠螺丝 + 暗扣定位销 &amp; 6 颗贯穿 M2 热熔螺母</p>
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <button id="modeDual" class="seg-btn seg-active text-xs font-medium px-3 py-1.5 rounded-lg border border-[var(--border)] cursor-pointer">双刀圆弧联动（拔刀/合刀）</button>
        <button id="modeSingle" class="seg-btn text-xs font-medium px-3 py-1.5 rounded-lg border border-[var(--border)] cursor-pointer">单刀爆炸图（无转轴装配）</button>
      </div>
    </div>

    <!-- Main Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
      <!-- Left: 3D Stage -->
      <div class="lg:col-span-8 bg-[var(--card)] border border-[var(--border)] rounded-xl overflow-hidden flex flex-col">
        <!-- View Bar -->
        <div class="px-3 py-2 border-b border-[var(--border)] flex flex-wrap items-center justify-between gap-2 text-xs">
          <div class="flex flex-wrap items-center gap-1.5">
            <span class="text-[var(--muted-foreground)]">视角：</span>
            <button data-view="iso" class="view-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)] cursor-pointer">微弧总览</button>
            <button data-view="latch" class="view-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)] cursor-pointer">+Y 卡簧 &amp; 波珠特写</button>
            <button data-view="side" class="view-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)] cursor-pointer">正视（看圆弧咬合）</button>
            <button data-view="explode" class="view-btn px-2.5 py-1 rounded-md border border-[var(--border)] hover:bg-[var(--accent)] cursor-pointer">爆炸装配视角</button>
          </div>
          <div class="flex items-center gap-3">
            <label class="inline-flex items-center gap-1.5 cursor-pointer select-none">
              <input id="toggleLabels" type="checkbox" checked class="rounded" />
              <span>3D标注</span>
            </label>
            <label class="inline-flex items-center gap-1.5 cursor-pointer select-none">
              <input id="toggleEdges" type="checkbox" checked class="rounded" />
              <span>线框轮廓</span>
            </label>
          </div>
        </div>

        <!-- WebGL + Overlay Canvas -->
        <div class="canvas-stage" id="stageWrap">
          <canvas id="glCanvas"></canvas>
          <canvas id="hudCanvas" style="pointer-events:none;"></canvas>

          <div class="hud-overlay absolute top-3 left-3 backdrop-blur-sm rounded-lg px-3 py-2 text-[11px] font-mono space-y-1 pointer-events-none shadow-lg">
            <div class="flex items-center justify-between gap-4">
              <span class="hud-muted">机构状态</span>
              <span id="hudState" class="font-bold text-sky-400">压簧直压锁死 (2.20mm)</span>
            </div>
            <div class="flex items-center justify-between gap-4">
              <span class="hud-muted">+Y 锁块径向抬升 Δy：</span>
              <span id="hudLift" class="text-right">+0.00 mm</span>
            </div>
            <div class="flex items-center justify-between gap-4">
              <span class="hud-muted">圆珠笔压簧实时长度：</span>
              <span id="hudSpring" class="text-right text-amber-300">7.00 mm (无压并)</span>
            </div>
            <div class="flex items-center justify-between gap-4">
              <span class="hud-muted">锁齿与主刀 A 刀背关系：</span>
              <span id="hudGap" class="text-right font-bold text-sky-400">垂直咬合 2.20 mm 🔒</span>
            </div>
          </div>

          <div id="loadBadge" class="hud-overlay absolute bottom-2.5 right-3 rounded-md px-2.5 py-1 text-[10px] pointer-events-none">
            正在解压真实 v5.0 STL...
          </div>
        </div>

        <!-- Controls -->
        <div class="p-3 border-t border-[var(--border)] bg-[var(--muted)]/30 space-y-2.5">
          <div id="dualControls" class="space-y-2.5">
            <div class="flex flex-wrap items-center gap-3">
              <div class="flex-1 min-w-[220px]">
                <div class="flex justify-between text-xs mb-1">
                  <span class="font-medium">沿 R=1050mm 圆弧拔刀 / 合刀（0=闭合短棍 · 148=双刀锁定）</span>
                  <span id="pullLabel" class="font-mono font-bold text-sky-500">150.0 mm</span>
                </div>
                <input id="pullSlider" type="range" min="0" max="160" step="0.5" value="150" class="w-full" />
              </div>
              <div class="flex items-center gap-1.5">
                <button id="btnPlayOpen" class="px-2.5 py-1.5 text-xs font-medium rounded-lg bg-sky-600 text-white hover:bg-sky-500 cursor-pointer">▶ 拔刀锁定</button>
                <button id="btnPlayClose" class="px-2.5 py-1.5 text-xs font-medium rounded-lg bg-emerald-600 text-white hover:bg-emerald-500 cursor-pointer">◀ 合刀收刃</button>
              </div>
            </div>
            <div class="flex flex-wrap items-center justify-between gap-2 text-xs pt-1 border-t border-[var(--border)]/60">
              <div class="flex flex-wrap items-center gap-1.5">
                <span class="text-[var(--muted-foreground)]">副刀 B 径向旷量工况：</span>
                <button data-bs="7.75" class="bs-btn seg-active px-2 py-0.5 rounded border border-[var(--border)] cursor-pointer">标准居中 (+7.75mm)</button>
                <button data-bs="7.45" class="bs-btn px-2 py-0.5 rounded border border-[var(--border)] cursor-pointer">最严苛下沉 (+7.45mm)</button>
                <button data-bs="7.30" class="bs-btn px-2 py-0.5 rounded border border-[var(--border)] cursor-pointer">极限磨损 (+7.30mm)</button>
              </div>
              <span class="text-[11px] text-[var(--muted-foreground)]">左键旋转 · 右键平移 · 滚轮缩放</span>
            </div>
          </div>

          <div id="singleControls" class="hidden space-y-2">
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <div class="flex justify-between text-xs mb-1">
                  <span class="font-medium">Z轴层叠爆炸</span>
                  <span id="explodeLabel" class="font-mono">65%</span>
                </div>
                <input id="explodeSlider" type="range" min="0" max="100" step="1" value="65" class="w-full" />
              </div>
              <div>
                <div class="flex justify-between text-xs mb-1">
                  <span class="font-medium">沿弧伸出刀片</span>
                  <span id="singleExtLabel" class="font-mono">68.0 mm</span>
                </div>
                <input id="singleExtSlider" type="range" min="0" max="68" step="0.5" value="68" class="w-full" />
              </div>
              <div>
                <div class="flex justify-between text-xs mb-1">
                  <span class="font-medium">手动顶起 +Y 锁块 Δy</span>
                  <span id="manualLiftLabel" class="font-mono">+0.00 mm</span>
                </div>
                <input id="manualLiftSlider" type="range" min="0" max="2.95" step="0.05" value="0" class="w-full" />
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Right: Visibility & Spec -->
      <div class="lg:col-span-4 space-y-3">
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3 space-y-2.5">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-bold">零件透明度 &amp; 弹簧波珠透视</h2>
            <div class="flex gap-1 text-[11px]">
              <button id="presetXray" class="px-2 py-0.5 rounded border border-[var(--border)] hover:bg-[var(--accent)] cursor-pointer">透视模式</button>
              <button id="presetSolid" class="px-2 py-0.5 rounded border border-[var(--border)] hover:bg-[var(--accent)] cursor-pointer">全实心</button>
            </div>
          </div>
          <div id="partList" class="space-y-1.5 text-xs"></div>
        </div>

        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3 space-y-2 text-xs">
          <h2 class="text-sm font-bold flex items-center gap-1.5">
            <span class="inline-block w-2 h-2 rounded-full bg-emerald-500"></span>
            v5.0 直压卡簧 + 波珠核心亮点
          </h2>
          <ul class="space-y-1.5 text-[var(--muted-foreground)] leading-relaxed">
            <li><strong class="text-[var(--foreground)]">① +Y 直压卡簧锁（彻底无翘翘板/无转轴）：</strong> 锁块置于刀脊上方，由 <strong>Ø4×8–9mm 圆珠笔压簧</strong>垂直压入刀背方槽（<strong>2.20 mm 纯剪切锁死</strong>）；副刀插入时靠刀背直接将整块锁块顶起 2.90 mm，1:1 直线解锁永不卡死！</li>
            <li><strong class="text-[var(--foreground)]">② M4×5/6mm 不锈钢波珠螺丝：</strong> 旋入 -Y 底边 7.55 mm 实心护栏（100% 齐平不凸出），拔刀时勾住刀底凹坑同步拉出刀片，到底顺滑滚坡脱扣；用内六角拧深浅即可无级微调拔刀手感！</li>
            <li><strong class="text-[var(--foreground)]">③ 11.4 mm 极致超薄 + 仅 5 个打印件：</strong> 省去 3.4 mm 翘翘板厚隔板，换为 1.0 mm 极薄防刮片，整柄比 v4.0 暴减 2.2 mm！</li>
            <li><strong class="text-[var(--foreground)]">④ 暗扣预合 + 6 颗贯穿 M2 热熔螺母：</strong> 4 根粗壮 Ø3.2 mm 圆角定位销 + 45° 盒托一按即合不散架，6 颗 M2×5 螺丝从正反交错贯穿锁紧，彻底告别 M1.4 自攻顶起！</li>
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
    const S_REAR_CL = -94.0;
    const S_TRAVEL = 68.0;
    const Z_BLADE_A = 2.20;
    const Z_BLADE_B = -2.20;
    const S_LATCH = -16.0;
    const LATCH_TOOTH_R = 5.55;
    const LATCH_FIN_R = 4.85;
    const LATCH_TOP_R = 8.80;
    const SPR_CEIL_R = 15.80;
    const S_BALL = -52.0;

    function arcAng(s) { return s / R_ARC; }
    function arcPt(s, rOff=0) {
      const a = arcAng(s), rad = R_ARC - rOff;
      return [rad * Math.sin(a), R_ARC - rad * Math.cos(a)];
    }

    const M2_FROM_OWN  = [[-4.6, 15.2], [-4.6, -14.2], [-91.5, -12.6]];
    const M2_FROM_COMP = [[-34.0, 13.8], [-38.0, -12.6], [-91.5, 13.8]];

    const state = {
      mode: "dual",
      pullS: 150.0,
      bladeBSpine: 7.75,
      explode: 0.65,
      singleExt: 68.0,
      manualLift: 0.0,
      animDir: 0,
      showLabels: true,
      showEdges: true,
      yaw: -0.38,
      pitch: 0.88,
      dist: 265,
      target: [20, 4, 0],
      vis: {
        own: "trans",
        bladeA: "solid",
        sept: "trans",
        latch: "solid",
        springBall: "xray",
        comp: "trans",
        hardware: "solid",
        knifeB: "trans",
      }
    };

    const PART_META = [
      { key: "springBall", label: "圆珠笔压簧 + M4 波珠螺丝", swatch: "#facc15", modes: [["xray","透视常亮"],["solid","实心"],["hide","隐藏"]] },
      { key: "latch",      label: "+Y 直压刚性卡簧块 (STL)",  swatch: "#f97316", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "bladeA",     label: "微弧短太刀 A (STL)",         swatch: "#38bdf8", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "own",        label: "+Z 主外壳 & 暗扣销 (STL)",   swatch: "#64748b", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "sept",       label: "1.0mm 超薄防刮隔片 (STL)",   swatch: "#94a3b8", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "comp",       label: "-Z 副鞘壳 & 波珠孔 (STL)",   swatch: "#475569", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "knifeB",     label: "副刀 B 整组 (双刀模式)",     swatch: "#a78bfa", modes: [["solid","实心"],["trans","半透明"],["hide","隐藏"]] },
      { key: "hardware",   label: "6× M2×5 螺丝 + 铜热熔螺母",  swatch: "#eab308", modes: [["solid","显示"],["hide","隐藏"]] },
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
    function mat4ScaleY(sy) { const m=mat4I(); m[5]=sy; return m; }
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
    function proj3(p, mvp, w, h) {
      const x = mvp[0]*p[0]+mvp[4]*p[1]+mvp[8]*p[2]+mvp[12];
      const y = mvp[1]*p[0]+mvp[5]*p[1]+mvp[9]*p[2]+mvp[13];
      const z = mvp[2]*p[0]+mvp[6]*p[1]+mvp[10]*p[2]+mvp[14];
      const W = mvp[3]*p[0]+mvp[7]*p[1]+mvp[11]*p[2]+mvp[15];
      if (W <= 0.01) return null;
      return [(x/W*0.5+0.5)*w, (0.5-y/W*0.5)*h, z/W];
    }

    const glCanvas = document.getElementById("glCanvas");
    const hudCanvas = document.getElementById("hudCanvas");
    const gl = glCanvas.getContext("webgl", { antialias: true, alpha: false, preserveDrawingBuffer: true });
    const hctx = hudCanvas.getContext("2d");

    const VS = `
      attribute vec3 aPos; attribute vec3 aNorm;
      uniform mat4 uMVP; uniform mat4 uModel;
      varying vec3 vN; varying vec3 vW;
      void main() {
        vec4 wp = uModel * vec4(aPos, 1.0);
        vW = wp.xyz;
        vN = normalize(mat3(uModel) * aNorm);
        gl_Position = uMVP * vec4(aPos, 1.0);
      }`;
    const FS = `
      precision mediump float;
      varying vec3 vN; varying vec3 vW;
      uniform vec4 uColor; uniform vec3 uEye; uniform float uMetal;
      void main() {
        vec3 N = normalize(gl_FrontFacing ? vN : -vN);
        vec3 V = normalize(uEye - vW);
        vec3 L1 = normalize(vec3(0.45, -0.65, 0.85));
        vec3 L2 = normalize(vec3(-0.7, 0.45, -0.5));
        float d1 = max(dot(N, L1), 0.0);
        float d2 = max(dot(N, L2), 0.0) * 0.36;
        vec3 H = normalize(L1 + V);
        float sp = pow(max(dot(N, H), 0.0), mix(18.0, 56.0, uMetal)) * mix(0.22, 0.65, uMetal);
        float rim = pow(1.0 - max(dot(N, V), 0.0), 2.5) * 0.18;
        vec3 col = uColor.rgb * (0.30 + 0.64 * d1 + d2) + vec3(sp + rim);
        gl_FragColor = vec4(col, uColor.a);
      }`;
    const LVS = `attribute vec3 aPos; uniform mat4 uMVP; void main(){ gl_Position = uMVP * vec4(aPos,1.0); }`;
    const LFS = `precision mediump float; uniform vec4 uColor; void main(){ gl_FragColor = uColor; }`;

    function mkProg(vs, fs) {
      const s1 = gl.createShader(gl.VERTEX_SHADER); gl.shaderSource(s1, vs); gl.compileShader(s1);
      const s2 = gl.createShader(gl.FRAGMENT_SHADER); gl.shaderSource(s2, fs); gl.compileShader(s2);
      const p = gl.createProgram(); gl.attachShader(p, s1); gl.attachShader(p, s2); gl.linkProgram(p);
      return p;
    }
    const prog = mkProg(VS, FS), lineProg = mkProg(LVS, LFS);
    const loc = {
      aPos: gl.getAttribLocation(prog, "aPos"), aNorm: gl.getAttribLocation(prog, "aNorm"),
      uMVP: gl.getUniformLocation(prog, "uMVP"), uModel: gl.getUniformLocation(prog, "uModel"),
      uColor: gl.getUniformLocation(prog, "uColor"), uEye: gl.getUniformLocation(prog, "uEye"), uMetal: gl.getUniformLocation(prog, "uMetal"),
      lPos: gl.getAttribLocation(lineProg, "aPos"), lMVP: gl.getUniformLocation(lineProg, "uMVP"), lCol: gl.getUniformLocation(lineProg, "uColor")
    };

    function buildMesh(verts, faces, computeEdges) {
      const nT = faces.length / 3;
      const pos = new Float32Array(nT * 9), nrm = new Float32Array(nT * 9);
      const fNorms = computeEdges ? new Float32Array(nT * 3) : null;
      const edgeMap = computeEdges ? new Map() : null;
      for (let t = 0; t < nT; t++) {
        const i0=faces[t*3], i1=faces[t*3+1], i2=faces[t*3+2];
        const x0=verts[i0*3], y0=verts[i0*3+1], z0=verts[i0*3+2];
        const x1=verts[i1*3], y1=verts[i1*3+1], z1=verts[i1*3+2];
        const x2=verts[i2*3], y2=verts[i2*3+1], z2=verts[i2*3+2];
        let nx=(y1-y0)*(z2-z0)-(z1-z0)*(y2-y0), ny=(z1-z0)*(x2-x0)-(x1-x0)*(z2-z0), nz=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0);
        const l=Math.hypot(nx,ny,nz)||1; nx/=l; ny/=l; nz/=l;
        const b=t*9;
        pos[b]=x0; pos[b+1]=y0; pos[b+2]=z0; pos[b+3]=x1; pos[b+4]=y1; pos[b+5]=z1; pos[b+6]=x2; pos[b+7]=y2; pos[b+8]=z2;
        nrm[b]=nx; nrm[b+1]=ny; nrm[b+2]=nz; nrm[b+3]=nx; nrm[b+4]=ny; nrm[b+5]=nz; nrm[b+6]=nx; nrm[b+7]=ny; nrm[b+8]=nz;
        if (computeEdges) {
          fNorms[t*3]=nx; fNorms[t*3+1]=ny; fNorms[t*3+2]=nz;
          const es=[[i0,i1],[i1,i2],[i2,i0]];
          for (let k=0;k<3;k++){
            const a=Math.min(es[k][0],es[k][1]), c=Math.max(es[k][0],es[k][1]);
            const key=a*65536+c;
            if (!edgeMap.has(key)) edgeMap.set(key,[t,-1,a,c]); else edgeMap.get(key)[1]=t;
          }
        }
      }
      const pBuf=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,pBuf); gl.bufferData(gl.ARRAY_BUFFER,pos,gl.STATIC_DRAW);
      const nBuf=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,nBuf); gl.bufferData(gl.ARRAY_BUFFER,nrm,gl.STATIC_DRAW);
      let eBuf=null, eCnt=0;
      if (computeEdges) {
        const el=[];
        edgeMap.forEach(([t1,t2,a,c])=>{
          let sharp = (t2<0);
          if (!sharp) {
            const dot = fNorms[t1*3]*fNorms[t2*3]+fNorms[t1*3+1]*fNorms[t2*3+1]+fNorms[t1*3+2]*fNorms[t2*3+2];
            if (dot < 0.86) sharp = true;
          }
          if (sharp) el.push(verts[a*3],verts[a*3+1],verts[a*3+2], verts[c*3],verts[c*3+1],verts[c*3+2]);
        });
        if (el.length) { eBuf=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,eBuf); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(el),gl.STATIC_DRAW); eCnt=el.length/3; }
      }
      return { pBuf, nBuf, count: nT*3, eBuf, eCnt };
    }

    function mkCylinder(r, h, seg=20, axis="z") {
      const vs=[], fs=[];
      for (let i=0;i<seg;i++){
        const a=i/seg*Math.PI*2, c=Math.cos(a)*r, s=Math.sin(a)*r;
        if (axis==="z") { vs.push(c,s,-h/2, c,s,h/2); }
        else { vs.push(c,-h/2,s, c,h/2,s); }
      }
      const c0=vs.length/3; if(axis==="z") vs.push(0,0,-h/2, 0,0,h/2); else vs.push(0,-h/2,0, 0,h/2,0);
      for (let i=0;i<seg;i++){
        const j=(i+1)%seg, a=i*2, b=i*2+1, d=j*2, e=j*2+1;
        fs.push(a,d,e, a,e,b, c0,d,a, c0+1,b,e);
      }
      return buildMesh(new Float32Array(vs), new Uint16Array(fs), false);
    }

    function mkSphere(r, lat=10, lon=14) {
      const vs=[], fs=[];
      for (let i=0;i<=lat;i++){
        const th=i*Math.PI/lat, st=Math.sin(th), ct=Math.cos(th);
        for (let j=0;j<=lon;j++){
          const ph=j*2*Math.PI/lon;
          vs.push(r*st*Math.cos(ph), r*ct, r*st*Math.sin(ph));
        }
      }
      for (let i=0;i<lat;i++) for (let j=0;j<lon;j++){
        const a=i*(lon+1)+j, b=a+lon+1;
        fs.push(a,b,a+1, b,b+1,a+1);
      }
      return buildMesh(new Float32Array(vs), new Uint16Array(fs), false);
    }

    // Helical ballpoint-pen coil spring oriented along +Y (unit length 0..1 -> scaled by springLen!)
    function mkHelixY(R=1.85, rWire=0.22, turns=6.5, steps=110, seg=7) {
      const vs=[], fs=[];
      for (let i=0;i<=steps;i++){
        const t = i/steps, ang = t * turns * Math.PI * 2;
        const cx = R*Math.cos(ang), cy = t, cz = R*Math.sin(ang);
        const rx = Math.cos(ang), rz = Math.sin(ang);
        for (let j=0;j<seg;j++){
          const phi = j/seg*Math.PI*2;
          const dr = Math.cos(phi)*rWire, dy = Math.sin(phi)*rWire * 0.14;
          vs.push(cx + rx*dr, cy + dy, cz + rz*dr);
        }
      }
      for (let i=0;i<steps;i++) for (let j=0;j<seg;j++){
        const j2=(j+1)%seg, a=i*seg+j, b=i*seg+j2, c=(i+1)*seg+j, d=(i+1)*seg+j2;
        fs.push(a,c,d, a,d,b);
      }
      return buildMesh(new Float32Array(vs), new Uint16Array(fs), false);
    }

    function mkScrew(rHead, rShaft, len) {
      const seg=14, vs=[], fs=[];
      const ring=(r,z)=>{ const idx=vs.length/3; for(let i=0;i<seg;i++){ const a=i/seg*Math.PI*2; vs.push(Math.cos(a)*r,Math.sin(a)*r,z); } return idx; };
      const r0=ring(rHead,0), r1=ring(rShaft,-1.2), r2=ring(rShaft,-len);
      const ct=vs.length/3; vs.push(0,0,0, 0,0,-len);
      for(let i=0;i<seg;i++){
        const j=(i+1)%seg;
        fs.push(ct,r0+i,r0+j, r0+i,r1+i,r1+j, r0+i,r1+j,r0+j, r1+i,r2+i,r2+j, r1+i,r2+j,r1+j, ct+1,r2+j,r2+i);
      }
      return buildMesh(new Float32Array(vs), new Uint16Array(fs), false);
    }

    const meshes = {};

    async function loadRealSTLs() {
      const b64 = document.getElementById("real-stl-data").textContent.trim();
      const raw = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
      const ds = new DecompressionStream("gzip");
      const stream = new Response(new Blob([raw]).stream().pipeThrough(ds));
      const ab = await stream.arrayBuffer();
      const dv = new DataView(ab);
      let off = 0, totalT = 0;
      const nParts = dv.getUint16(off, true); off += 2;
      for (let p = 0; p < nParts; p++) {
        const nLen = dv.getUint8(off); off += 1;
        const name = new TextDecoder().decode(new Uint8Array(ab, off, nLen)); off += nLen;
        const nV = dv.getUint32(off, true), nF = dv.getUint32(off+4, true); off += 8;
        totalT += nF;
        const readI16 = n => { const a = new Int16Array(ab.slice(off, off+n*2)); off += n*2; return a; };
        const dx=readI16(nV), dy=readI16(nV), dz=readI16(nV);
        const df0=readI16(nF), df1=readI16(nF), df2=readI16(nF);
        const verts = new Float32Array(nV*3);
        let x=0, y=0, z=0;
        for (let i=0;i<nV;i++){ x+=dx[i]; y+=dy[i]; z+=dz[i]; verts[i*3]=x/100; verts[i*3+1]=y/100; verts[i*3+2]=z/100; }
        const faces = new Uint16Array(nF*3);
        let f0=0;
        for (let i=0;i<nF;i++){ f0+=df0[i]; faces[i*3]=f0; faces[i*3+1]=f0+df1[i]; faces[i*3+2]=f0+df2[i]; }
        meshes[name] = buildMesh(verts, faces, true);
      }
      meshes.coilSpring = mkHelixY(1.85, 0.22, 6.5, 110, 7);
      meshes.ballBody   = mkCylinder(2.0, 5.5, 18, "y");
      meshes.ballTip    = mkSphere(1.20, 10, 14);
      meshes.m2Ins      = mkCylinder(1.50, 2.0, 14, "z");
      meshes.m2Scr      = mkScrew(2.50, 1.00, 5.0);
      document.getElementById("loadBadge").textContent = `已加载 5 个 v5.0 真实打印 STL (${totalT.toLocaleString()} 三角面) · 无转轴直压锁 + M4 波珠`;
      requestRender();
    }

    function computeKin(pullS, bladeBSpine) {
      const ext = Math.min(pullS, S_TRAVEL);
      // Blade B tip enters Handle A at pullS = 148, hits S_LATCH (-16) ramp at pullS = 132..140
      const targetLift = Math.max(0.0, bladeBSpine - LATCH_FIN_R);
      let lift = 0.0;
      if (pullS <= 130.0) {
        lift = targetLift;
      } else if (pullS < 139.0) {
        const u = (139.0 - pullS) / 9.0;
        lift = targetLift * (u * u * (3 - 2 * u));
      } else {
        lift = 0.0;
      }
      return { ext, lift };
    }

    function drawMesh(m, modelMat, vpMat, rgba, metal, drawEdges) {
      if (!m) return;
      const mvp = mat4Mul(vpMat, modelMat);
      gl.useProgram(prog);
      gl.uniformMatrix4fv(loc.uMVP, false, mvp);
      gl.uniformMatrix4fv(loc.uModel, false, modelMat);
      gl.uniform4fv(loc.uColor, rgba);
      gl.uniform1f(loc.uMetal, metal);
      gl.bindBuffer(gl.ARRAY_BUFFER, m.pBuf);
      gl.enableVertexAttribArray(loc.aPos);
      gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, m.nBuf);
      gl.enableVertexAttribArray(loc.aNorm);
      gl.vertexAttribPointer(loc.aNorm, 3, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.TRIANGLES, 0, m.count);

      if (drawEdges && state.showEdges && m.eBuf) {
        gl.useProgram(lineProg);
        gl.uniformMatrix4fv(loc.lMVP, false, mvp);
        gl.uniform4f(loc.lCol, 0.92, 0.96, 1.0, rgba[3] < 0.9 ? 0.34 : 0.16);
        gl.bindBuffer(gl.ARRAY_BUFFER, m.eBuf);
        gl.enableVertexAttribArray(loc.lPos);
        gl.vertexAttribPointer(loc.lPos, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.LINES, 0, m.eCnt);
      }
    }

    let rafId = null;
    function requestRender() { if (!rafId) rafId = requestAnimationFrame(render); }

    function resize() {
      const wrap = document.getElementById("stageWrap");
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const w = wrap.clientWidth, h = wrap.clientHeight;
      if (glCanvas.width !== Math.round(w*dpr) || glCanvas.height !== Math.round(h*dpr)) {
        glCanvas.width = Math.round(w*dpr); glCanvas.height = Math.round(h*dpr);
        hudCanvas.width = Math.round(w*dpr); hudCanvas.height = Math.round(h*dpr);
      }
    }

    function render() {
      rafId = null;
      if (!meshes.blade) return;
      resize();
      gl.viewport(0, 0, glCanvas.width, glCanvas.height);
      const isLight = document.documentElement.classList.contains("light");
      gl.clearColor(isLight ? 0.93 : 0.055, isLight ? 0.95 : 0.082, isLight ? 0.98 : 0.145, 1.0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);

      const cp=Math.cos(state.pitch), sp=Math.sin(state.pitch), cy=Math.cos(state.yaw), sy=Math.sin(state.yaw);
      const eye = [state.target[0]+state.dist*cp*sy, state.target[1]-state.dist*cp*cy, state.target[2]+state.dist*sp];
      const vp = mat4Mul(mat4Persp(34*Math.PI/180, glCanvas.width/Math.max(1,glCanvas.height), 1, 1000), mat4LookAt(eye, state.target, [0,0,1]));
      gl.uniform3fv(loc.uEye, eye);

      let extA, liftA;
      if (state.mode==="dual"){ const k=computeKin(state.pullS, state.bladeBSpine); extA=k.ext; liftA=k.lift; }
      else { extA=state.singleExt; liftA=state.manualLift; }

      const toothR = LATCH_TOOTH_R + liftA;
      const gapToA = toothR - 7.75; // >0 = clear above Blade A (+7.75); <0 = locked bite!
      const springLen = Math.max(3.5, SPR_CEIL_R - (LATCH_TOP_R + liftA));

      document.getElementById("hudLift").textContent = `+${liftA.toFixed(2)} mm`;
      document.getElementById("hudSpring").textContent = `${springLen.toFixed(2)} mm (无压并)`;
      const gapEl = document.getElementById("hudGap"), stEl = document.getElementById("hudState");
      if (gapToA >= 0.20) {
        gapEl.textContent = `净空 +${gapToA.toFixed(2)} mm ✓`; gapEl.className="text-right font-bold text-emerald-400";
        stEl.textContent = "副刀直推解锁 · 零阻力滑行"; stEl.className="font-bold text-emerald-400";
      } else if (gapToA <= -1.60) {
        gapEl.textContent = `垂直咬合 ${(-gapToA).toFixed(2)} mm 🔒`; gapEl.className="text-right font-bold text-sky-400";
        stEl.textContent = "压簧直压锁死 (纯剪切)"; stEl.className="font-bold text-sky-400";
      } else {
        gapEl.textContent = `${gapToA>=0?"+":""}${gapToA.toFixed(2)} mm`; gapEl.className="text-right font-bold text-amber-400";
        stEl.textContent = "斜坡顶起/落锁过渡"; stEl.className="font-bold text-amber-400";
      }

      const opQ=[], trQ=[], xrQ=[];
      const push = (vm, mesh, mat, rgb, aT, met) => {
        if (vm==="hide") return;
        if (vm==="solid") opQ.push({mesh,mat,col:[rgb[0],rgb[1],rgb[2],1],met});
        else if (vm==="trans") trQ.push({mesh,mat,col:[rgb[0],rgb[1],rgb[2],aT],met});
        else if (vm==="xray") xrQ.push({mesh,mat,col:[rgb[0],rgb[1],rgb[2],0.96],met});
      };

      const exp = state.mode==="single" ? state.explode : 0;
      const zOwn = exp*24, zBld = exp*12, zSep = 0, zComp = -exp*22;

      const pLat = arcPt(S_LATCH, 0);
      const matLatFrame = mat4Mul(mat4T(pLat[0], pLat[1], zSep), mat4RZ(arcAng(S_LATCH)));
      const matLatchA = mat4Mul(matLatFrame, mat4T(0, liftA + exp*10, 0));
      const matBladeA = mat4Mul(mat4T(0, 0, Z_BLADE_A + zBld), mat4ArcRot(S_REAR_CL + extA));

      push(state.vis.own,    meshes.own,    mat4T(0,0,zOwn),  [0.34,0.42,0.54], 0.24, 0.16);
      push(state.vis.bladeA, meshes.blade,  matBladeA,        [0.30,0.74,0.95], 0.38, 0.75);
      push(state.vis.sept,   meshes.sept,   mat4T(0,0,zSep),  [0.60,0.68,0.78], 0.26, 0.16);
      push(state.vis.comp,   meshes.comp,   mat4T(0,0,zComp), [0.25,0.32,0.44], 0.24, 0.16);
      push(state.vis.latch,  meshes.latch,  matLatchA,        [0.98,0.48,0.08], 0.45, 0.25);

      // +Y Helical Ballpoint-Pen Spring seated from LATCH_TOP_R+liftA up to SPR_CEIL_R!
      const matSpringA = mat4Mul(matLatFrame, mat4Mul(mat4T(0, LATCH_TOP_R + liftA + exp*16, 0), mat4ScaleY(springLen)));
      // M4 Ball Plunger seated radially in -Y bottom rail of Comp Shell at S_BALL (-52.0)!
      const pBall = arcPt(S_BALL, 0);
      const matBallFrame = mat4Mul(mat4T(pBall[0], pBall[1], zComp + Z_BLADE_B), mat4RZ(arcAng(S_BALL)));
      const matBallBodyA = mat4Mul(matBallFrame, mat4T(0, -11.4 - exp*10, 0));
      const matBallTipA  = mat4Mul(matBallFrame, mat4T(0, -7.85 - exp*10, 0));

      push(state.vis.springBall, meshes.coilSpring, matSpringA,   [0.95, 0.96, 1.0],  0.75, 0.95);
      push(state.vis.springBall, meshes.ballBody,   matBallBodyA, [0.95, 0.78, 0.16], 0.75, 0.85);
      push(state.vis.springBall, meshes.ballTip,    matBallTipA,  [0.92, 0.96, 1.0],  0.85, 0.98);

      if (state.vis.hardware==="solid") {
        for (const [s,r] of M2_FROM_OWN) {
          const p=arcPt(s,r);
          opQ.push({mesh:meshes.m2Ins, mat:mat4T(p[0],p[1],zComp-1.5), col:[0.88,0.68,0.18,1], met:0.85});
          opQ.push({mesh:meshes.m2Scr, mat:mat4T(p[0],p[1],2.65+zOwn+exp*10), col:[0.82,0.86,0.92,1], met:0.9});
        }
        for (const [s,r] of M2_FROM_COMP) {
          const p=arcPt(s,r);
          opQ.push({mesh:meshes.m2Ins, mat:mat4T(p[0],p[1],zOwn+1.5), col:[0.88,0.68,0.18,1], met:0.85});
          opQ.push({mesh:meshes.m2Scr, mat:mat4Mul(mat4T(p[0],p[1],-2.65+zComp-exp*10), mat4RX(Math.PI)), col:[0.82,0.86,0.92,1], met:0.9});
        }
      }

      if (state.mode==="dual" && state.vis.knifeB!=="hide") {
        const dySagB = state.bladeBSpine - 7.75;
        const matBaseB = mat4Mul(mat4ArcRot(state.pullS), mat4RY(Math.PI));
        const bVis = state.vis.knifeB;
        const matBladeB = mat4Mul(mat4T(0, dySagB, 0), mat4Mul(matBaseB, matBladeA));
        opQ.push({mesh:meshes.blade, mat:matBladeB, col:[0.66,0.46,0.96,1], met:0.68});
        push(bVis, meshes.own,  matBaseB, [0.30,0.36,0.60], 0.16, 0.15);
        push(bVis, meshes.sept, matBaseB, [0.45,0.50,0.72], 0.18, 0.15);
        push(bVis, meshes.comp, matBaseB, [0.22,0.26,0.48], 0.16, 0.15);
        push(bVis==="solid"?"solid":"trans", meshes.latch, mat4Mul(matBaseB, matLatchA), [0.96,0.62,0.18], 0.45, 0.25);
        push(state.vis.springBall==="hide"?"hide":(bVis==="solid"?"solid":"xray"), meshes.coilSpring, mat4Mul(matBaseB, matSpringA), [0.95,0.96,1.0], 0.75, 0.95);
        push(state.vis.springBall==="hide"?"hide":(bVis==="solid"?"solid":"xray"), meshes.ballBody, mat4Mul(matBaseB, matBallBodyA), [0.95,0.78,0.16], 0.75, 0.85);
      }

      gl.disable(gl.BLEND); gl.depthMask(true); gl.disable(gl.CULL_FACE);
      for (const it of opQ) drawMesh(it.mesh, it.mat, vp, it.col, it.met, true);

      if (trQ.length) {
        gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
        for (const it of trQ) drawMesh(it.mesh, it.mat, vp, it.col, it.met, true);
        gl.depthMask(true); gl.disable(gl.BLEND);
      }
      if (xrQ.length) {
        gl.disable(gl.DEPTH_TEST);
        for (const it of xrQ) drawMesh(it.mesh, it.mat, vp, it.col, it.met, false);
        gl.enable(gl.DEPTH_TEST);
      }

      // 3D Labels
      hctx.clearRect(0, 0, hudCanvas.width, hudCanvas.height);
      if (state.showLabels) {
        const dpr = glCanvas.width / document.getElementById("stageWrap").clientWidth;
        hctx.font = `bold ${Math.round(11*dpr)}px system-ui, sans-serif`;
        const pSprLbl = arcPt(S_LATCH, 15.0 + exp*15);
        const pLatLbl = arcPt(S_LATCH, 6.2 + liftA + exp*10);
        const pBalLbl = arcPt(S_BALL, -14.0 - exp*10);
        const labels = [
          { p:[pSprLbl[0], pSprLbl[1], zSep], txt:"Ø4×8–9 圆珠笔压簧 (+Y)", col:"#facc15" },
          { p:[pLatLbl[0], pLatLbl[1], zSep+3.8], txt: gapToA>=0.20 ? `净空 +${gapToA.toFixed(2)}mm` : `纯剪切锁死 ${(-gapToA).toFixed(2)}mm`, col: gapToA>=0.20?"#34d399":"#38bdf8" },
          { p:[pBalLbl[0], pBalLbl[1], zComp+Z_BLADE_B], txt:"M4 波珠螺丝 (可调阻尼)", col:"#fbbf24" },
        ];
        for (const lb of labels) {
          const s = proj3(lb.p, vp, hudCanvas.width, hudCanvas.height);
          if (!s) continue;
          const tw = hctx.measureText(lb.txt).width, pad = 6*dpr;
          hctx.fillStyle = "rgba(15,23,42,0.88)"; hctx.strokeStyle = lb.col; hctx.lineWidth = 1.4*dpr;
          hctx.beginPath(); hctx.roundRect(s[0]-tw/2-pad, s[1]-11*dpr, tw+pad*2, 20*dpr, 5*dpr); hctx.fill(); hctx.stroke();
          hctx.fillStyle = "#f8fafc"; hctx.textAlign = "center"; hctx.textBaseline = "middle";
          hctx.fillText(lb.txt, s[0], s[1]-1*dpr);
        }
      }

      if (state.animDir !== 0) {
        state.pullS += state.animDir * 1.35;
        if (state.pullS >= 152) { state.pullS = 152; state.animDir = 0; }
        if (state.pullS <= 0)   { state.pullS = 0;   state.animDir = 0; }
        document.getElementById("pullSlider").value = state.pullS;
        document.getElementById("pullLabel").textContent = `${state.pullS.toFixed(1)} mm`;
        requestRender();
      }
    }

    function buildPartUI() {
      const box = document.getElementById("partList"); box.innerHTML = "";
      PART_META.forEach(pm => {
        const row = document.createElement("div");
        row.className = "flex items-center justify-between gap-2 py-1 border-b border-[var(--border)]/50 last:border-0";
        const left = document.createElement("div");
        left.className = "flex items-center gap-1.5 min-w-0";
        left.innerHTML = `<span class="w-2.5 h-2.5 rounded-sm shrink-0" style="background:${pm.swatch}"></span><span class="truncate font-medium">${pm.label}</span>`;
        const btns = document.createElement("div"); btns.className = "flex gap-1 shrink-0";
        pm.modes.forEach(([mVal, mTxt]) => {
          const b = document.createElement("button");
          b.textContent = mTxt;
          b.className = `px-2 py-0.5 rounded border border-[var(--border)] text-[11px] cursor-pointer ${state.vis[pm.key]===mVal ? "seg-active" : "hover:bg-[var(--accent)]"}`;
          b.onclick = () => { state.vis[pm.key] = mVal; buildPartUI(); requestRender(); };
          btns.appendChild(b);
        });
        row.append(left, btns); box.appendChild(row);
      });
    }

    function setMode(m) {
      state.mode = m; state.animDir = 0;
      document.getElementById("modeDual").classList.toggle("seg-active", m==="dual");
      document.getElementById("modeSingle").classList.toggle("seg-active", m==="single");
      document.getElementById("dualControls").classList.toggle("hidden", m!=="dual");
      document.getElementById("singleControls").classList.toggle("hidden", m!=="single");
      if (m==="single") { state.yaw=-0.52; state.pitch=0.62; state.dist=215; state.target=[-18,4,0]; }
      else { state.yaw=-0.38; state.pitch=0.88; state.dist=265; state.target=[20,4,0]; }
      requestRender();
    }
    document.getElementById("modeDual").onclick = () => setMode("dual");
    document.getElementById("modeSingle").onclick = () => setMode("single");

    document.querySelectorAll(".view-btn").forEach(btn => btn.onclick = () => {
      const v = btn.dataset.view;
      if (v==="iso") { state.yaw=-0.38; state.pitch=0.88; state.dist=265; state.target=[20,4,0]; }
      else if (v==="latch") { state.yaw=-0.12; state.pitch=1.22; state.dist=105; state.target=[-28,4,0]; }
      else if (v==="side") { state.yaw=0.0; state.pitch=1.52; state.dist=230; state.target=[18,6,0]; }
      else if (v==="explode") { setMode("single"); state.explode=0.72; document.getElementById("explodeSlider").value=72; document.getElementById("explodeLabel").textContent="72%"; return; }
      requestRender();
    });

    document.getElementById("presetXray").onclick = () => { state.vis.own="trans"; state.vis.sept="trans"; state.vis.comp="trans"; state.vis.springBall="xray"; state.vis.latch="solid"; buildPartUI(); requestRender(); };
    document.getElementById("presetSolid").onclick = () => { state.vis.own="solid"; state.vis.sept="solid"; state.vis.comp="solid"; state.vis.springBall="solid"; state.vis.latch="solid"; buildPartUI(); requestRender(); };
    document.getElementById("toggleLabels").onchange = e => { state.showLabels=e.target.checked; requestRender(); };
    document.getElementById("toggleEdges").onchange = e => { state.showEdges=e.target.checked; requestRender(); };

    document.getElementById("pullSlider").oninput = e => { state.animDir=0; state.pullS=+e.target.value; document.getElementById("pullLabel").textContent=`${state.pullS.toFixed(1)} mm`; requestRender(); };
    document.getElementById("btnPlayOpen").onclick = () => { if(state.pullS>=150) state.pullS=0; state.animDir=1; requestRender(); };
    document.getElementById("btnPlayClose").onclick = () => { if(state.pullS<=2) state.pullS=150; state.animDir=-1; requestRender(); };

    document.querySelectorAll(".bs-btn").forEach(b => b.onclick = () => {
      state.bladeBSpine = +b.dataset.bs;
      document.querySelectorAll(".bs-btn").forEach(x => x.classList.toggle("seg-active", x===b));
      requestRender();
    });

    document.getElementById("explodeSlider").oninput = e => { state.explode=+e.target.value/100; document.getElementById("explodeLabel").textContent=`${e.target.value}%`; requestRender(); };
    document.getElementById("singleExtSlider").oninput = e => { state.singleExt=+e.target.value; document.getElementById("singleExtLabel").textContent=`${state.singleExt.toFixed(1)} mm`; requestRender(); };
    document.getElementById("manualLiftSlider").oninput = e => { state.manualLift=+e.target.value; document.getElementById("manualLiftLabel").textContent=`+${state.manualLift.toFixed(2)} mm`; requestRender(); };

    let dragMode = 0, lx = 0, ly = 0;
    const stage = document.getElementById("stageWrap");
    stage.oncontextmenu = e => e.preventDefault();
    stage.onpointerdown = e => { stage.setPointerCapture(e.pointerId); dragMode = (e.button===2||e.shiftKey)?2:1; lx=e.clientX; ly=e.clientY; };
    stage.onpointermove = e => {
      if (!dragMode) return;
      const dx=e.clientX-lx, dy=e.clientY-ly; lx=e.clientX; ly=e.clientY;
      if (dragMode===1) { state.yaw -= dx*0.008; state.pitch = Math.max(-1.48, Math.min(1.52, state.pitch + dy*0.008)); }
      else { const sc=state.dist*0.0018; state.target[0]-=dx*sc*Math.cos(state.yaw); state.target[1]-=dx*sc*Math.sin(state.yaw); state.target[2]+=dy*sc; }
      requestRender();
    };
    stage.onpointerup = stage.onpointercancel = () => { dragMode = 0; };
    stage.onwheel = e => { e.preventDefault(); state.dist = Math.max(55, Math.min(520, state.dist * (1 + e.deltaY*0.001))); requestRender(); };
    window.addEventListener("resize", requestRender);

    buildPartUI();
    loadRealSTLs();
  })();
  </script>
</body>
</html>
"""


def main():
    b64, total_tris = pack_v5_stls()
    html = HTML_TEMPLATE.replace("__REAL_STL_B64__", b64).replace("__TOTAL_TRIS__", f"{total_tris:,}")
    os.makedirs(os.path.dirname(DOCS_OUT), exist_ok=True)
    with open(DOCS_OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote {DOCS_OUT} ({len(html):,} bytes)")
    if os.path.isdir(os.path.dirname(ARTIFACT_OUT)):
        with open(ARTIFACT_OUT, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"Wrote {ARTIFACT_OUT} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
