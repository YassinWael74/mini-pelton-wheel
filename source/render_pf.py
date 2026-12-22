import numpy as np, trimesh
from render_vtk import render
import pf_build as B
parts = B.all_cad()
COL = dict(B.COL, pelton_cup=(0.35,0.6,0.95), wheel_disc=(0.66,0.56,0.96), spool=(0.98,0.78,0.22), steel_rod=(0.78,0.8,0.84), m3_screw=(0.15,0.15,0.17),
           filament_pin=(0.12,0.12,0.12), cup_pin=(0.12,0.12,0.12), bearing_608ZZ=(0.45,0.48,0.52))
asm = []
for inst, pn, loc in B.placements():
    m = B.cq_to_tm(parts[pn].moved(loc), tol=0.05, ang=0.25); asm.append((m, COL.get(pn, (0.7,0.7,0.7))))
render(asm, "/tmp/pf_wheelside.png", (-0.55, 0.35, -1.0), up=(0, 1, 0), zoom=1.1, text="Platform rig - wheel side")
render(asm, "/tmp/pf_bearingside.png", (0.9, 0.45, 1.0), up=(0, 1, 0), zoom=1.1, text="Platform rig - bearing side")
render(asm, "/tmp/pf_front.png", (0, 0.05, 1.0), up=(0, 1, 0), zoom=1.1, text="Front (from +z)")
render(asm, "/tmp/pf_postdetail.png", (-0.9, -0.35, 0.8), up=(0, 1, 0), zoom=2.4, text="Nozzle post from below: lug pin, clip, bottom jet", center=(-80, -45, 5))
for n, c in (("platform", (0.72,0.76,0.82)), ("nozzle_post", (0.16,0.62,0.56)), ("test_nozzle_3p0mm", (0.98,0.6,0.3))):
    render([(trimesh.load(f"stl/{n}.stl"), c)], f"/tmp/pf_{n}.png", (1, -1.3, 1.1), size=(800, 650), zoom=1.05, text=n + " (print pose)")
print("ok")
# compose pf_preview.png: two assembly views on top, three print poses below
from PIL import Image
top = [Image.open(f"/tmp/pf_{n}.png").convert("RGB") for n in ("wheelside", "bearingside")]
bot = [Image.open(f"/tmp/pf_{n}.png").convert("RGB") for n in ("platform", "nozzle_post", "test_nozzle_3p0mm")]
W = 2400; th = int(top[0].height * (W / 2) / top[0].width); bh = int(bot[0].height * (W / 3) / bot[0].width)
sheet = Image.new("RGB", (W, th + bh), "white")
for i, im in enumerate(top): sheet.paste(im.resize((W // 2, th)), (i * W // 2, 0))
for i, im in enumerate(bot): sheet.paste(im.resize((W // 3, bh)), (i * W // 3, th))
sheet.save("pf_preview.png"); print("pf_preview.png", sheet.size)
