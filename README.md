# DoubleTantosRemake

3D-printable mechanical recreation of the interlocking **Instant Double Tanto** (curved short tanto trainer prototype), designed parametrically in OpenSCAD with **zero-support printing**, **XY-printed compliant springs**, and **M2×2×3 heat-set inserts + M2×5 flat-head screws + M1.4×6 self-tapping screws**.

> **Safety Note:** The blades are blunt, rounded-tip plastic trainer blades (`R1.4 mm` rounded tip, `≥1.6 mm` blunt edge flat) designed strictly for safe mechanical prototyping and fidget demonstration.

![3D STL Preview](verification/tanto_3d_preview.png)

## Key Features
- **Identical Twin Symmetry:** Knife A and Knife B share the exact same 5 parts — print 2 copies of `stl/print_plate_1x.stl`, assemble two identical units, and rotate Knife B 180° around the Y axis to interlock.
- **Hidden-Length Curved Short Tanto:** `148 mm` curved-silhouette blade (stepped ricasso, long spine-side Bo-Hi guide fuller, diagonal Tanto Kissaki) inside a slim `96 × 28 × 16.8 mm` oval handle with twin front guard ears — exposes **`120 mm`** of blade (`1.25×` handle length) when deployed, and collapses completely hidden into a `192 mm` baton when closed.
- **Zero-Support Printability:** Every part sits flat at `Z = 0` with self-supporting 45° screw counterbores. Single-knife plate footprint is `165.3 × 139.0 mm` (fits 180×180 mini printers, ~`50 g` total filament for the pair).
- **Automated 3D Verification:** Verified watertight single-body STLs (`6/6 PASS`) and `0` penetrating points across closed, mid-slide, and locked-open states (`9/9 PASS`).

![Engineering Cutaways](verification/engineering_cutaways.png)

## Repository Structure
- `cad/params.scad` — Parametric dimensions, clearances, and M2/M1.4 fastener coordinates
- `cad/instant_double_tanto.scad` — Complete OpenSCAD source for all 5 parts and full print plate
- `stl/` — Ready-to-slice watertight STLs (`print_plate_1x.stl` + all 5 individual parts)
- `ASSEMBLY_GUIDE.md` — Complete BOM, slicer settings (including Fuzzy Skin matte grip tip), and step-by-step assembly instructions
- `docs/simulator.html` — Standalone interactive 3D cutaway & kinematic simulator (open directly in any browser)
- `scripts/verify_prototype.py` & `scripts/render_stl_preview.py` — Automated `trimesh` clearance audit & 3D STL preview generator
- `verification/` — Rendered engineering cutaways and 3D STL previews

## Quick Hardware BOM (Pair of 2 Knives)
- **12×** `M2 × 2 × 3` brass heat-set inserts (compatible with L2 or L3, OD 3.0 mm)
- **12×** `M2 × 5 mm` flat-head screws (countersunk or wafer-head)
- **8×** `M1.4 × 6 mm` self-tapping screws
- **2×** `22 mm` straight pieces of `1.75 mm` 3D-printer filament (or `Ø2.0 × 22 mm` dowel pins) for the rocker pivot

See [`ASSEMBLY_GUIDE.md`](ASSEMBLY_GUIDE.md) for full print and assembly steps.
