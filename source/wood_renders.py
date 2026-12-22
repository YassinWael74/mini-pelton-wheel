#!/usr/bin/env python3
"""Assembled + exploded renders of the wooden desk stand only, with piece-number badges (for the Arabic cut sheet)."""
import json, numpy as np, trimesh, vtk
from PIL import Image, ImageDraw, ImageFont
from render_vtk import actor

meta = json.load(open("viewer_wood/model.json"))["extras"]["rig"]; EXP = meta["EXPLODE"]
sc = trimesh.load("viewer_wood/wood_stand.glb")
COL = {"wood_base": (0.79, 0.58, 0.35), "wood_cleat": (0.70, 0.50, 0.29), "wood_side": (0.87, 0.70, 0.49), "wood_plank": (0.91, 0.76, 0.55), "screw": (0.62, 0.64, 0.68)}
ANCH = {"1": ("wood_base", (-122, -175, 82)), "2": ("wood_cleat", (-160, -208, 9)), "3": ("wood_side_L", (-79, -112, 112)),
        "3 ": ("wood_side_R", (36, -112, 112)), "4": ("wood_plank", (-21, -36, 92))}

def meshes(k):
    out = []
    for name in sc.graph.nodes_geometry:
        T, g = sc.graph[name]; m = sc.geometry[g].copy(); m.apply_transform(T)
        m.apply_translation(np.array(EXP.get(name, [0, 0, 0])) * k)
        c = COL["screw"] if name.startswith("screw") else COL["wood_side"] if name.startswith("wood_side") else COL[name]
        out.append((m, c))
    return out

def render(k, out, size=(900, 900), zoom=1.0):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    ms = meshes(k)
    for m, c in ms: ren.AddActor(actor(m, c))
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(*size); win.SetMultiSamples(8)
    allv = np.vstack([m.vertices for m, _ in ms]); c = (allv.min(0) + allv.max(0)) / 2
    cam = ren.GetActiveCamera(); d = np.array([-0.66, 0.5, 0.8]); d /= np.linalg.norm(d)
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * 1500)); cam.SetViewUp(0, 1, 0); cam.SetViewAngle(25); ren.ResetCamera(); cam.Zoom(zoom)
    ren.ResetCameraClippingRange(); win.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(win); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(out); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write()
    co = vtk.vtkCoordinate(); co.SetCoordinateSystemToWorld(); pts = {}
    for lab, (name, a) in ANCH.items():
        p = np.array(a, float) + np.array(EXP[name]) * k; co.SetValue(*p); x, y = co.GetComputedDisplayValue(ren); pts[lab] = (x, size[1] - y)
    im = Image.open(out).convert("RGB"); dr = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
    for lab, (x, y) in pts.items():
        r = 22; dr.ellipse((x - r, y - r, x + r, y + r), fill=(184, 105, 42), outline="white", width=3)
        dr.text((x, y), lab.strip(), font=f, fill="white", anchor="mm")
    im.save(out)

render(0.0, "/tmp/wood_asm.png", zoom=0.92)
render(1.0, "/tmp/wood_exp.png", zoom=0.95)
print("ok")
