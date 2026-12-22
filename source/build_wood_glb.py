#!/usr/bin/env python3
"""Wooden desk stand only (v8.3): 5 wood pieces with their holes + the 11 wood screws (4 x 30), as a glTF for the viewer.
Same frame as everything else (mm, y up, desk front edge at z = 0, desk on the -z side, post side = -x).
Hole positions are the cut sheet's (cut_sheet.py), mapped back: base x = -160 + (from post side), z = 120 - (from overhang edge);
plank x = -88 + (from post end), z = 18 + (from front/wheel edge)."""
import json, math, os, numpy as np, trimesh
from manifold3d import Manifold
import desk_stand as D

OUT = "viewer_wood"; os.makedirs(OUT, exist_ok=True)

def mbox(x, y, z): return Manifold.cube([x[1] - x[0], y[1] - y[0], z[1] - z[0]]).translate([x[0], y[0], z[0]])
def ycyl(r, y0, y1, x, z, seg=40):           # cylinder along y
    return Manifold.cylinder(y1 - y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])
def tm(m):
    g = m.to_mesh(); return trimesh.Trimesh(vertices=np.asarray(g.vert_properties)[:, :3], faces=np.asarray(g.tri_verts), process=True)

B, P, C = D.BASE, D.PLANK, D.CLEAT
yb0, yb1 = B["y"]; yp0, yp1 = P["y"]
SIDE_X = [(sum(cx) / 2) for cx in D.CHEEKS_X]          # -79, 36 (side-board centres)
BASE_SCREWS = [(x, z) for x in SIDE_X for z in (45.0, 95.0)]           # up from under the base into the side boards
CLEAT_SCREWS = [(-160.0 + d, 9.0) for d in (40.0, 150.0, 260.0)]      # down through the base into the cleat's top edge
PLANK_SCREWS = [(x, 18.0 + f) for x in SIDE_X for f in (32.0, 52.0)]  # down through the plank into the side boards
PLATFORM_HOLES = [(-80.0, 28.0), (39.0, 28.0), (-80.0, 89.0), (39.0, 89.0)]  # the printed platform's 4 screws

# ---- wood pieces with holes (clearance 4.5 through the piece the screw passes, pilot 2.5 in the piece it bites)
base = mbox(B["x"], B["y"], B["z"]) - mbox(D.BASE_HOLE["x"], (yb0 - 1, yb1 + 1), D.BASE_HOLE["z"])
for x, z in BASE_SCREWS + CLEAT_SCREWS: base -= ycyl(2.25, yb0 - 1, yb1 + 1, x, z)
for x, z in BASE_SCREWS: base -= Manifold.cylinder(2.0, 4.2, 2.25, 40).rotate([-90, 0, 0]).translate([x, yb0 - 0.01, z])   # countersink, underside
for x, z in CLEAT_SCREWS: base -= Manifold.cylinder(2.0, 2.25, 4.2, 40).rotate([-90, 0, 0]).translate([x, yb1 - 1.99, z])  # countersink, top
cleat = mbox(C["x"], C["y"], C["z"])
for x, z in CLEAT_SCREWS: cleat -= ycyl(1.25, C["y"][1] - 14, C["y"][1] + 1, x, z)
sides = []
for cx in D.CHEEKS_X:
    s = mbox(cx, (yb1, yp0), D.CHEEK_Z); xc = sum(cx) / 2
    for x, z in BASE_SCREWS:
        if abs(x - xc) < 1: s -= ycyl(1.25, yb1 - 1, yb1 + 14, x, z)
    for x, z in PLANK_SCREWS + PLATFORM_HOLES:
        if abs(x - xc) < 10: s -= ycyl(1.25, yp0 - 14, yp0 + 1, x, z)
    sides.append(s)
plank = mbox(P["x"], P["y"], P["z"]) - mbox(D.PLANK_HOLE["x"], (yp0 - 1, yp1 + 1), D.PLANK_HOLE["z"])
for x, z in PLANK_SCREWS: plank -= ycyl(2.25, yp0 - 1, yp1 + 1, x, z) + Manifold.cylinder(2.0, 2.25, 4.2, 40).rotate([-90, 0, 0]).translate([x, yp1 - 1.99, z])
for x, z in PLATFORM_HOLES: plank -= ycyl(1.25, yp0 - 1, yp1 + 1, x, z)      # pilot for the platform screws (they go on into the side boards)

# ---- 4 x 30 countersunk wood screws (head flush with the surface it enters)
def screw(x, z, y_head, down):
    shank = trimesh.creation.cylinder(radius=1.9, height=25.0, sections=24); shank.apply_translation([0, 0, 2.0 + 12.5])
    tip = trimesh.creation.cone(radius=1.9, height=3.0, sections=24); tip.apply_translation([0, 0, 27.0])
    disk = trimesh.creation.cylinder(radius=4.0, height=0.3, sections=32); disk.apply_translation([0, 0, 0.15])
    cone = trimesh.creation.cone(radius=4.0, height=2.0, sections=32); cone.apply_translation([0, 0, 0.3])   # wide end at the face
    m =trimesh.util.concatenate([disk, cone, shank, tip])
    # local +z = into the wood; map to world -y (down) or +y (up)
    m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2 * (1 if down else -1), [1, 0, 0]))
    m.apply_translation([x, y_head, z]); return m

sc = trimesh.Scene()
def add(m, name, explode, extra=None):
    sc.add_geometry(m, node_name=name, geom_name=name)
    EXPLODE[name] = explode
EXPLODE = {}
add(tm(base), "wood_base", [0, 0, 0]); add(tm(cleat), "wood_cleat", [0, -75, 0])
add(tm(sides[0]), "wood_side_L", [0, 80, 0]); add(tm(sides[1]), "wood_side_R", [0, 80, 0])
add(tm(plank), "wood_plank", [0, 165, 0])
for i, (x, z) in enumerate(BASE_SCREWS): add(screw(x, z, yb0, down=False), f"screw_base_{i+1}", [0, -48, 0])
for i, (x, z) in enumerate(CLEAT_SCREWS): add(screw(x, z, yb1, down=True), f"screw_cleat_{i+1}", [0, 48, 0])
for i, (x, z) in enumerate(PLANK_SCREWS): add(screw(x, z, yp1, down=True), f"screw_plank_{i+1}", [0, 220, 0])

meta = dict(EXPLODE=EXPLODE, DESK_Y=D.DESK_Y, PLATFORM_HOLES=PLATFORM_HOLES, PLANK_TOP=yp1)
out = sc.export(file_type="gltf", embed_buffers=True)
data = out["model.gltf"] if isinstance(out, dict) else out
j = json.loads(data); j.setdefault("extras", {})["rig"] = meta
json.dump(j, open(f"{OUT}/model.json", "w"), separators=(",", ":"))
sc.export(f"{OUT}/wood_stand.glb")
vol = {n: round(sc.geometry[n].volume / 1000, 1) for n in ("wood_base", "wood_cleat", "wood_side_L", "wood_side_R", "wood_plank")}
print(len(sc.graph.nodes_geometry), "nodes", "volumes cm3", vol, "watertight", all(sc.geometry[n].is_watertight for n in vol))
print("sizes", {n: np.round(sc.geometry[n].extents, 1).tolist() for n in vol})
