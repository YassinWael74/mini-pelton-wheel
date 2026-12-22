#!/usr/bin/env python3
"""Proper shaded renders with VTK (offscreen): coloured assembly + parts in print orientation."""
import numpy as np, trimesh, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import nf_pelton as P

def actor(m, rgb):
    pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(m.vertices, dtype=np.float64), deep=True))
    f = np.hstack([np.full((len(m.faces), 1), 3), m.faces]).astype(np.int64).ravel()
    cells = vtk.vtkCellArray(); cells.SetCells(len(m.faces), numpy_to_vtkIdTypeArray(f, deep=True))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    nr = vtk.vtkPolyDataNormals(); nr.SetInputData(pd); nr.SetFeatureAngle(35); nr.SplittingOn()
    mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nr.GetOutputPort())
    a = vtk.vtkActor(); a.SetMapper(mp); pr = a.GetProperty(); pr.SetColor(*rgb)
    pr.SetSpecular(0.25); pr.SetSpecularPower(25); pr.SetAmbient(0.18); pr.SetDiffuse(0.85)
    return a

def render(meshes, out, cam_dir, up=(0, 0, 1), size=(1400, 1000), zoom=1.0, text=None, center=None):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for m, c in meshes: ren.AddActor(actor(m, c))
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(*size); win.SetMultiSamples(8)
    allv = np.vstack([m.vertices for m, _ in meshes]); c = (allv.min(0) + allv.max(0)) / 2 if center is None else np.array(center, float)
    cam = ren.GetActiveCamera(); d = np.array(cam_dir, float); d /= np.linalg.norm(d)
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * 1000)); cam.SetViewUp(*up); ren.ResetCamera()
    if center is not None:
        dist = cam.GetDistance(); cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * dist))
    cam.Zoom(zoom)
    ren.ResetCameraClippingRange()
    if text:
        t = vtk.vtkTextActor(); t.SetInput(text); tp = t.GetTextProperty(); tp.SetFontSize(26); tp.SetColor(0.12, 0.16, 0.22)
        t.SetPosition(20, size[1] - 50); ren.AddActor2D(t)
    win.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(win); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(out); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write()

C = dict(cups=(0.35, 0.6, 0.95), disc=(0.66, 0.56, 0.96), shaft=(0.98, 0.78, 0.22), clip=(0.9, 0.2, 0.2),
         block1=(0.72, 0.76, 0.82), block2=(0.72, 0.76, 0.82), nozzle=(0.98, 0.6, 0.3), holder=(0.4, 0.85, 0.6), pins=(0.12, 0.12, 0.12))
if __name__ == "__main__":
    parts, info = P.build_assembly()
    asm = [(P.to_tm(v), C[k]) for k, v in parts.items()]
    # assembly frame: wheel plane z=0, y up, shaft along +z
    render(asm, "render_wheel_side.png", (-0.55, 0.35, -1.0), up=(0, 1, 0), zoom=1.15, text="Assembly - wheel side")
    render(asm, "render_bearing_side.png", (0.9, 0.35, 1.0), up=(0, 1, 0), zoom=1.15, text="Assembly - bearing side (spool between two 608 blocks)")
    lay = [("wheel_disc", C["disc"]), ("pelton_cup", C["cups"]), ("shaft_spool", C["shaft"]), ("bearing_block", C["block1"]),
           ("nozzle_holder", C["holder"]), ("nozzle_6.5mm", C["nozzle"]), ("snap_clip", C["clip"]), ("aim_gauge", C["holder"])]
    for n, c in lay:
        render([(trimesh.load(f"stl/{n}.stl"), c)], f"render_{n}.png", (1, -1.3, 1.1), size=(700, 600), zoom=1.1, text=n)
    print("ok")
