import numpy as np, trimesh, sys, math
from render_vtk import render
from PIL import Image, ImageDraw, ImageFont
import desk_stand as D
sc = trimesh.load("viewer/model.glb")
COL = [("cup_", (0.36, 0.55, 0.94)), ("pin_", (0.17, 0.18, 0.21)), ("wheel_disc", (0.56, 0.49, 0.76)), ("spool", (0.95, 0.76, 0.19)),
       ("steel_rod", (0.78, 0.80, 0.83)), ("m3_", (0.13, 0.13, 0.15)), ("bearing", (0.54, 0.56, 0.60)), ("platform", (0.73, 0.75, 0.79)),
       ("nozzle_post", (0.95, 0.61, 0.31)), ("post_clip", (0.91, 0.30, 0.24))]
def rig(skip=()):
    out = []
    for name in sc.graph.nodes_geometry:
        if any(name.startswith(s) for s in skip): continue
        T, g = sc.graph[name]; m = sc.geometry[g].copy(); m.apply_transform(T)
        c = next((c for p, c in COL if name.startswith(p)), (0.7, 0.7, 0.7)); out.append((m, c))
    return out
R = rig()
# rig: y up, shaft along z (bearing side +z), jet at the bottom
render(R, "/tmp/ph_rig_iso.png", (-0.9, 0.55, 1.0), up=(0, 1, 0), size=(1400, 1100), zoom=1.15)
render(R, "/tmp/ph_rig_front.png", (0.0, 0.05, -1.0), up=(0, 1, 0), size=(1400, 1100), zoom=1.15)
render(R, "/tmp/ph_rig_back.png", (0.55, -0.25, -1.0), up=(0, 1, 0), size=(1400, 1100), zoom=1.15)
jet = trimesh.creation.cylinder(radius=1.25, segment=[[-52, -67.5, 0], [-8, -67.5, 0]])
render(R + [(jet, (0.45, 0.72, 1.0))], "/tmp/ph_jet.png", (0.2, -0.15, -1.0), up=(0, 1, 0), size=(1400, 1100), zoom=2.3, center=(-45, -62, 0))
# bucket with 5 coins + a coin going in
b = trimesh.load("stl/coin_bucket.stl"); H = D.B_FLOOR + D.B_DEPTH
coins = [trimesh.creation.cylinder(radius=D.COIN_D / 2, height=D.COIN_T, sections=72) for _ in range(5)]
for k, c in enumerate(coins): c.apply_translation([0, 0, D.B_FLOOR + D.COIN_T / 2 + k * D.COIN_T])
th = math.radians(D.BAIL_TH); nx, ny = -math.sin(th), math.cos(th)
c6 = trimesh.creation.cylinder(radius=D.COIN_D / 2, height=D.COIN_T, sections=72); c6.apply_translation([nx * 17, ny * 17, H + 3])
ez = H + D.EYE_Z_ABOVE_RIM
s = trimesh.creation.cylinder(radius=0.45, segment=[[nx * 2.4, ny * 2.4, ez], [nx * 2.4, ny * 2.4, ez + 14]])
loop = trimesh.creation.cylinder(radius=0.45, segment=[[-nx * 2.4, -ny * 2.4, ez], [nx * 2.4, ny * 2.4, ez]])
B = [(b, (0.94, 0.70, 0.16)), (trimesh.util.concatenate(coins), (0.80, 0.80, 0.82)), (c6, (0.85, 0.70, 0.30)), (trimesh.util.concatenate([s, loop]), (0.12, 0.12, 0.12))]
render(B, "/tmp/ph_bucket.png", (0.35, -1.1, 0.5), up=(0, 0, 1), size=(1000, 1200), zoom=1.05)
render([(b, (0.94, 0.70, 0.16))], "/tmp/ph_bucket_empty.png", (1.0, 0.4, 0.35), up=(0, 0, 1), size=(1000, 1200), zoom=1.05)
print("ok")
